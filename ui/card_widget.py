"""
卡片组件 - 单条历史记录的展示卡片（文字 / 图片）
"""

import os

from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QSizePolicy,
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QPixmap, QFont, QIcon

from .styles import (
    COLOR_TEXT, COLOR_TEXT_SECONDARY, COLOR_PIN, COLOR_CARD_BG,
    CARD_STYLE_BASE, CARD_STYLE_PINNED,
    BUTTON_ICON_STYLE, BUTTON_DELETE_STYLE,
)

MAX_TEXT_PREVIEW = 280  # 文字卡片最大预览字符数
IMAGE_THUMB_WIDTH = 200
IMAGE_THUMB_HEIGHT = 120


class ClipboardCard(QFrame):
    """剪贴板历史卡片"""

    clicked = Signal(dict)    # 点击卡片主体 → 复制到剪贴板
    pin_toggled = Signal(int)  # 置顶状态切换
    delete_requested = Signal(int)  # 删除请求

    def __init__(self, entry: dict, parent=None):
        super().__init__(parent)
        self.entry = entry
        self._pinned = bool(entry.get("pinned", 0))
        self._setup_ui()
        self._update_style()

    def _setup_ui(self):
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(60)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(14, 10, 10, 10)
        main_layout.setSpacing(12)

        # --- 左侧：内容预览 ---
        content_layout = QVBoxLayout()
        content_layout.setSpacing(6)

        content_type = self.entry.get("content_type", "text")

        if content_type == "image":
            # 图片卡片：缩略图 + 图片标签
            image_label = QLabel()
            image_path = self.entry.get("image_path", "")
            if image_path and os.path.exists(image_path):
                pixmap = QPixmap(image_path)
                scaled = pixmap.scaled(
                    IMAGE_THUMB_WIDTH, IMAGE_THUMB_HEIGHT,
                    Qt.KeepAspectRatio, Qt.SmoothTransformation,
                )
                image_label.setPixmap(scaled)
            else:
                image_label.setText("[图片已丢失]")
                image_label.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY};")
            image_label.setMaximumWidth(IMAGE_THUMB_WIDTH)
            image_label.setStyleSheet("border-radius: 6px;")
            content_layout.addWidget(image_label)
        else:
            # 文字卡片：文本预览
            text = self.entry.get("text_content", "")
            preview = text[:MAX_TEXT_PREVIEW].replace("\n", " ").replace("\r", " ")
            if len(text) > MAX_TEXT_PREVIEW:
                preview += "…"

            text_label = QLabel(preview)
            text_label.setWordWrap(True)
            text_label.setMaximumHeight(72)
            text_label.setStyleSheet(f"font-size: 13px; line-height: 1.4;")
            content_layout.addWidget(text_label)

        # 时间戳
        created_at = self.entry.get("created_at", "")
        # 格式化时间显示
        time_display = self._format_time(created_at)
        time_label = QLabel(time_display)
        time_label.setStyleSheet(
            f"font-size: 11px; color: {COLOR_TEXT_SECONDARY};"
        )
        content_layout.addWidget(time_label)

        main_layout.addLayout(content_layout, stretch=1)

        # --- 右侧：操作按钮 ---
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(4)
        btn_layout.setAlignment(Qt.AlignTop)

        # 置顶按钮
        self.pin_btn = QPushButton("📌" if self._pinned else "📍")
        self.pin_btn.setToolTip("置顶 / 取消置顶")
        self.pin_btn.setStyleSheet(BUTTON_ICON_STYLE)
        self.pin_btn.setFixedSize(32, 32)
        self.pin_btn.clicked.connect(self._on_pin_clicked)
        btn_layout.addWidget(self.pin_btn)

        # 删除按钮
        self.delete_btn = QPushButton("✕")
        self.delete_btn.setToolTip("删除此记录")
        self.delete_btn.setStyleSheet(BUTTON_DELETE_STYLE)
        self.delete_btn.setFixedSize(32, 32)
        self.delete_btn.clicked.connect(self._on_delete_clicked)
        btn_layout.addWidget(self.delete_btn)

        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)

        # 主体点击事件
        self.mousePressEvent = self._on_card_click

    def _update_style(self):
        """根据置顶状态更新样式"""
        if self._pinned:
            self.setStyleSheet(CARD_STYLE_PINNED)
            self.pin_btn.setText("📌")
        else:
            self.setStyleSheet(CARD_STYLE_BASE)
            self.pin_btn.setText("📍")

    def _on_card_click(self, event):
        """点击卡片主体 → 复制到剪贴板，并显示反馈"""
        self.clicked.emit(self.entry)
        # 视觉反馈：短暂闪烁
        self.setStyleSheet(
            self.styleSheet() + "border: 2px solid #4A9EF7;"
        )
        QTimer.singleShot(200, self._update_style)

    def _on_pin_clicked(self):
        """置顶按钮点击"""
        self._pinned = not self._pinned
        self._update_style()
        self.pin_toggled.emit(self.entry["id"])

    def _on_delete_clicked(self):
        """删除按钮点击"""
        self.delete_requested.emit(self.entry["id"])

    def _format_time(self, time_str: str) -> str:
        """格式化时间戳为友好显示"""
        if not time_str:
            return ""
        try:
            from datetime import datetime
            dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
            now = datetime.now()
            diff = now - dt

            if diff.days == 0:
                if diff.seconds < 60:
                    return "刚刚"
                elif diff.seconds < 3600:
                    return f"{diff.seconds // 60} 分钟前"
                else:
                    return f"{diff.seconds // 3600} 小时前"
            elif diff.days == 1:
                return f"昨天 {dt.strftime('%H:%M')}"
            elif diff.days < 7:
                return f"{diff.days} 天前 {dt.strftime('%H:%M')}"
            else:
                return dt.strftime("%Y-%m-%d %H:%M")
        except Exception:
            return time_str
