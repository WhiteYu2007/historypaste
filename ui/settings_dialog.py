"""
设置对话框 - 存储策略 + 开机自启
"""

import os
import sys
import winreg

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QRadioButton, QComboBox, QCheckBox, QGroupBox, QButtonGroup,
    QSpacerItem, QSizePolicy, QMessageBox,
)
from PySide6.QtCore import Qt

import storage
from .styles import (
    COLOR_BG, COLOR_TEXT, COLOR_TEXT_SECONDARY, COLOR_PRIMARY,
    SETTINGS_BUTTON_STYLE,
)

RUN_REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "HistoryPaste"


class SettingsDialog(QDialog):
    """设置对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setMinimumSize(420, 380)
        self.resize(460, 420)
        self.setStyleSheet(f"background-color: {COLOR_BG};")

        self._settings = storage.get_settings()
        self._setup_ui()
        self._load_settings()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(18)

        # 标题
        title = QLabel("⚙  设置")
        title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLOR_TEXT};")
        layout.addWidget(title)

        # === 存储策略 ===
        policy_group = QGroupBox("存储策略")
        policy_group.setStyleSheet(f"""
            QGroupBox {{
                font-weight: bold;
                color: {COLOR_TEXT};
                border: 1px solid #DDE8F2;
                border-radius: 10px;
                margin-top: 18px;
                padding: 24px 14px 14px 14px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 6px;
                background-color: {COLOR_BG};
            }}
        """)
        policy_layout = QVBoxLayout(policy_group)
        policy_layout.setSpacing(10)

        # 策略选择
        self._btn_group = QButtonGroup(self)
        self._radio_days = QRadioButton("按时间（超过指定天数自动删除）")
        self._radio_count = QRadioButton("按条数（超过指定条数自动删除）")
        self._btn_group.addButton(self._radio_days, 0)
        self._btn_group.addButton(self._radio_count, 1)

        policy_layout.addWidget(self._radio_days)
        policy_layout.addWidget(self._radio_count)

        # 天数选择
        days_layout = QHBoxLayout()
        days_layout.setContentsMargins(24, 0, 0, 0)
        days_label = QLabel("保留天数：")
        days_label.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY};")
        self._days_combo = QComboBox()
        self._days_combo.addItems(["1 天", "3 天", "5 天"])
        days_layout.addWidget(days_label)
        days_layout.addWidget(self._days_combo)
        days_layout.addStretch()
        policy_layout.addLayout(days_layout)

        # 条数选择
        count_layout = QHBoxLayout()
        count_layout.setContentsMargins(24, 0, 0, 0)
        count_label = QLabel("最多保留：")
        count_label.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY};")
        self._count_combo = QComboBox()
        self._count_combo.addItems(["50 条", "100 条", "200 条"])
        count_layout.addWidget(count_label)
        count_layout.addWidget(self._count_combo)
        count_layout.addStretch()
        policy_layout.addLayout(count_layout)

        layout.addWidget(policy_group)

        # 关联：选择策略时启用/禁用对应选项
        self._radio_days.toggled.connect(self._on_policy_changed)
        self._radio_count.toggled.connect(self._on_policy_changed)

        # === 开机启动 ===
        auto_group = QGroupBox("启动选项")
        auto_group.setStyleSheet(policy_group.styleSheet())
        auto_layout = QVBoxLayout(auto_group)

        self._auto_start_check = QCheckBox("开机时自动启动历史粘贴板")
        auto_layout.addWidget(self._auto_start_check)

        layout.addWidget(auto_group)

        # === 存储位置 ===
        db_dir = os.path.dirname(storage.DB_PATH)
        storage_label = QLabel(f"📁 数据存储位置：{db_dir}")
        storage_label.setStyleSheet(
            f"color: {COLOR_TEXT_SECONDARY}; font-size: 11px; padding: 4px 0;"
        )
        storage_label.setWordWrap(True)
        layout.addWidget(storage_label)

        # === 关于 ===
        about_label = QLabel("历史粘贴板 v2.0  |  记录你的每一次灵感 ✨")
        about_label.setAlignment(Qt.AlignCenter)
        about_label.setStyleSheet(
            f"color: {COLOR_TEXT_SECONDARY}; font-size: 11px; padding: 8px;"
        )
        layout.addWidget(about_label)

        # === 底部按钮 ===
        layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: white;
                color: {COLOR_TEXT};
                border: 1px solid #DDE8F2;
                border-radius: 8px;
                padding: 8px 24px;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: #E8EEF5;
            }}
        """)
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("保存")
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_PRIMARY};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 28px;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #3A8AE0;
            }}
        """)
        save_btn.clicked.connect(self._save_and_accept)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)

    def _load_settings(self):
        """加载当前设置到 UI"""
        s = self._settings
        policy = s.get("storage_policy", "count")

        if policy == "days":
            self._radio_days.setChecked(True)
        else:
            self._radio_count.setChecked(True)

        days_value = int(s.get("storage_days", "3"))
        days_map = {1: 0, 3: 1, 5: 2}
        self._days_combo.setCurrentIndex(days_map.get(days_value, 1))

        count_value = int(s.get("storage_count", "100"))
        count_map = {50: 0, 100: 1, 200: 2}
        self._count_combo.setCurrentIndex(count_map.get(count_value, 1))

        self._auto_start_check.setChecked(
            self._check_auto_start_registry()
        )

    def _on_policy_changed(self):
        """策略切换时启用/禁用对应控件"""
        is_days = self._radio_days.isChecked()
        self._days_combo.setEnabled(is_days)
        self._count_combo.setEnabled(not is_days)

    def _save_and_accept(self):
        """保存设置"""
        if self._radio_days.isChecked():
            policy = "days"
            days_text = self._days_combo.currentText()
            days = int(days_text.split()[0])
            storage.update_setting("storage_policy", policy)
            storage.update_setting("storage_days", str(days))
        else:
            policy = "count"
            count_text = self._count_combo.currentText()
            count = int(count_text.split()[0])
            storage.update_setting("storage_policy", policy)
            storage.update_setting("storage_count", str(count))

        # 开机自启
        auto_start = self._auto_start_check.isChecked()
        storage.update_setting("auto_start", "1" if auto_start else "0")
        self._set_auto_start_registry(auto_start)

        self.accept()

    # ==================== 注册表操作 ====================

    def _check_auto_start_registry(self) -> bool:
        """检查注册表中是否设置了开机自启"""
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, RUN_REG_KEY,
                0, winreg.KEY_READ,
            )
            try:
                winreg.QueryValueEx(key, APP_NAME)
                winreg.CloseKey(key)
                return True
            except FileNotFoundError:
                winreg.CloseKey(key)
                return False
        except Exception:
            return False

    def _set_auto_start_registry(self, enable: bool):
        """通过注册表设置/取消开机自启"""
        try:
            if enable:
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER, RUN_REG_KEY,
                    0, winreg.KEY_SET_VALUE,
                )
                # 获取当前 exe 路径（打包后）或 python 路径（开发中）
                if getattr(sys, 'frozen', False):
                    exe_path = sys.executable
                else:
                    exe_path = sys.executable
                    script_path = os.path.abspath(sys.argv[0])
                    winreg.SetValueEx(
                        key, APP_NAME, 0, winreg.REG_SZ,
                        f'"{exe_path}" "{script_path}"'
                    )
                    winreg.CloseKey(key)
                    return
                winreg.SetValueEx(
                    key, APP_NAME, 0, winreg.REG_SZ,
                    f'"{exe_path}"'
                )
                winreg.CloseKey(key)
            else:
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER, RUN_REG_KEY,
                    0, winreg.KEY_SET_VALUE,
                )
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
                winreg.CloseKey(key)
        except Exception as e:
            QMessageBox.warning(
                self, "开机启动设置失败",
                f"无法修改开机启动设置：{e}\n\n"
                "请尝试以管理员身份运行此程序。"
            )
