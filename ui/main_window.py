"""
主窗口 - 搜索框 + 卡片列表 + 状态栏
"""

import os

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QScrollArea, QLabel, QPushButton,
    QStatusBar, QMessageBox, QSizePolicy, QSpacerItem,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon, QAction

import storage
from clipboard_monitor import copy_text_to_clipboard, copy_image_to_clipboard
from .card_widget import ClipboardCard
from .settings_dialog import SettingsDialog
from .styles import (
    GLOBAL_STYLESHEET, COLOR_BG, COLOR_TEXT_SECONDARY,
    SETTINGS_BUTTON_STYLE, COLOR_PRIMARY, COLOR_SEARCH_BG,
)

SEARCH_DEBOUNCE_MS = 250  # 搜索防抖延迟


class MainWindow(QMainWindow):
    """历史粘贴板主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("历史粘贴板")
        self.setMinimumSize(420, 520)
        self.resize(460, 680)

        # 设置图标
        self._setup_icon()

        # 应用全局样式
        self.setStyleSheet(GLOBAL_STYLESHEET)

        # 中央部件
        central = QWidget()
        self.setCentralWidget(central)
        self._root_layout = QVBoxLayout(central)
        self._root_layout.setContentsMargins(16, 12, 16, 0)
        self._root_layout.setSpacing(10)

        # --- 顶部栏：搜索框 + 设置按钮 ---
        top_bar = QHBoxLayout()
        top_bar.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  搜索历史记录…")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setFixedHeight(40)

        # 搜索防抖
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._do_search)
        self.search_input.textChanged.connect(self._on_search_text_changed)

        settings_btn = QPushButton("⚙")
        settings_btn.setToolTip("设置")
        settings_btn.setFixedSize(40, 40)
        settings_btn.setStyleSheet(SETTINGS_BUTTON_STYLE)
        settings_btn.clicked.connect(self._open_settings)

        top_bar.addWidget(self.search_input)
        top_bar.addWidget(settings_btn)
        self._root_layout.addLayout(top_bar)

        # --- 中部：卡片列表滚动区域 ---
        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._scroll_area.setFrameShape(QScrollArea.NoFrame)

        self._card_container = QWidget()
        self._card_container.setStyleSheet(f"background-color: transparent;")
        self._card_layout = QVBoxLayout(self._card_container)
        self._card_layout.setContentsMargins(0, 0, 0, 0)
        self._card_layout.setSpacing(8)
        self._card_layout.addStretch()

        self._scroll_area.setWidget(self._card_container)
        self._root_layout.addWidget(self._scroll_area, stretch=1)

        # --- 底部：状态栏 ---
        self._status_bar = QStatusBar()
        self._status_bar.setFixedHeight(32)
        self._status_bar.showMessage("就绪")
        self.setStatusBar(self._status_bar)

        # --- 清空全部按钮 ---
        clear_layout = QHBoxLayout()
        clear_layout.addStretch()
        clear_all_btn = QPushButton("清空全部历史")
        clear_all_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: 1px solid #E0D0D0;
                border-radius: 6px;
                padding: 4px 12px;
                font-size: 11px;
                color: {COLOR_TEXT_SECONDARY};
            }}
            QPushButton:hover {{
                background-color: #FDECEC;
                border: 1px solid #E5676B;
                color: #E5676B;
            }}
        """)
        clear_all_btn.clicked.connect(self._clear_all)
        clear_layout.addWidget(clear_all_btn)
        self._root_layout.addLayout(clear_layout)

        # 初始加载数据
        self._refresh_list()
        self._update_status()

    def _setup_icon(self):
        """设置窗口图标"""
        icon_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "assets", "icon.png"
        )
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

    # ==================== 列表刷新 ====================

    def _refresh_list(self, search: str = ""):
        """刷新卡片列表"""
        # 清除现有卡片（保留 stretch）
        while self._card_layout.count() > 1:
            item = self._card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # 查询并重建卡片
        entries = storage.get_entries(search=search)

        if not entries:
            # 空状态提示
            empty_label = QLabel("📋  暂无剪贴板历史\n复制一些文字或图片试试吧～")
            empty_label.setAlignment(Qt.AlignCenter)
            empty_label.setStyleSheet(
                f"color: {COLOR_TEXT_SECONDARY}; font-size: 14px; "
                f"padding: 60px 20px;"
            )
            self._card_layout.insertWidget(0, empty_label)
        else:
            for entry in entries:
                card = ClipboardCard(entry)
                card.clicked.connect(self._on_entry_clicked)
                card.pin_toggled.connect(self._on_pin_toggled)
                card.delete_requested.connect(self._on_delete_requested)
                self._card_layout.insertWidget(
                    self._card_layout.count() - 1, card
                )

        self._update_status(search)

    def _update_status(self, search: str = ""):
        """更新状态栏"""
        total = storage.get_entry_count()
        filtered = storage.get_entry_count(search) if search else total
        if search and filtered != total:
            self._status_bar.showMessage(f"共 {total} 条记录，筛选出 {filtered} 条")
        else:
            self._status_bar.showMessage(f"共 {total} 条记录")

    # ==================== 搜索 ====================

    def _on_search_text_changed(self, _text: str):
        """搜索文本变化（防抖）"""
        self._search_timer.stop()
        self._search_timer.start(SEARCH_DEBOUNCE_MS)

    def _do_search(self):
        """执行搜索"""
        keyword = self.search_input.text().strip()
        self._refresh_list(search=keyword)

    # ==================== 事件处理 ====================

    def _on_entry_clicked(self, entry: dict):
        """点击卡片 → 复制到剪贴板"""
        content_type = entry.get("content_type", "text")

        if content_type == "image":
            image_path = entry.get("image_path", "")
            if image_path and os.path.exists(image_path):
                copy_image_to_clipboard(image_path)
            else:
                QMessageBox.warning(self, "错误", "图片文件已丢失，无法复制。")
                return
        else:
            text = entry.get("text_content", "")
            copy_text_to_clipboard(text)

        self._status_bar.showMessage("✅ 已复制到剪贴板，请 Ctrl+V 粘贴")
        # 3 秒后恢复状态栏
        QTimer.singleShot(3000, lambda: self._update_status(
            self.search_input.text().strip()
        ))

    def _on_pin_toggled(self, entry_id: int):
        """置顶切换"""
        new_state = storage.toggle_pin(entry_id)
        action = "已置顶" if new_state else "已取消置顶"
        self._status_bar.showMessage(f"📌 {action}")
        # 刷新列表以重新排序
        keyword = self.search_input.text().strip()
        self._refresh_list(search=keyword)

    def _on_delete_requested(self, entry_id: int):
        """删除记录"""
        reply = QMessageBox.question(
            self, "确认删除",
            "确定要删除这条记录吗？此操作不可撤销。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            storage.delete_entry(entry_id)
            self._status_bar.showMessage("🗑 已删除")
            keyword = self.search_input.text().strip()
            self._refresh_list(search=keyword)

    def _clear_all(self):
        """清空全部历史"""
        reply = QMessageBox.warning(
            self, "确认清空",
            "确定要清空所有剪贴板历史吗？\n此操作不可撤销！",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            storage.delete_all()
            self._status_bar.showMessage("🗑 已清空全部历史")
            self._refresh_list()

    def _open_settings(self):
        """打开设置对话框"""
        dialog = SettingsDialog(self)
        if dialog.exec():
            # 设置已保存，运行清理
            storage.run_cleanup()
            self._refresh_list()
            self._status_bar.showMessage("⚙ 设置已更新")

    # ==================== 公开方法 ====================

    def add_new_entry(self, entry: dict):
        """外部调用：添加新记录（来自剪贴板监控）"""
        # 仅在无搜索过滤时增量添加卡片，避免破坏搜索结果
        keyword = self.search_input.text().strip()
        if keyword:
            return  # 正在搜索中，不自动插入
        self._refresh_list()

    def reload_all(self):
        """完全刷新"""
        self._refresh_list()
