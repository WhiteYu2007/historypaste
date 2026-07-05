"""
历史粘贴板 — 主入口
系统托盘 + 主窗口 + 剪贴板监控
"""

import sys
import os

from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QMessageBox
from PySide6.QtGui import QIcon, QAction

import storage
from clipboard_monitor import ClipboardMonitor
from ui.main_window import MainWindow
from ui.styles import COLOR_PRIMARY


def create_app_icon() -> QIcon:
    """创建应用图标（运行时生成 PNG 和 ICO 文件）"""
    from PIL import Image, ImageDraw

    # 确定图标存储目录（打包后存到 AppData）
    if getattr(sys, 'frozen', False):
        assets_dir = os.path.join(os.environ['APPDATA'], 'HistoryPaste')
    else:
        assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    os.makedirs(assets_dir, exist_ok=True)

    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 绘制一个圆角矩形剪贴板图标
    # 背景：淡蓝色圆角矩形
    margin = size // 16
    draw.rounded_rectangle(
        [margin, margin * 2, size - margin, size - margin],
        radius=size // 6,
        fill=(74, 158, 247, 255),  # COLOR_PRIMARY
    )
    # 白色内矩形（代表纸张）
    inner_margin = size // 5
    draw.rounded_rectangle(
        [inner_margin, inner_margin + margin, size - inner_margin, size - inner_margin],
        radius=size // 16,
        fill=(255, 255, 255, 255),
    )
    # 几条横线（代表文字）
    line_color = (200, 220, 240, 255)
    line_y_start = size // 2 - size // 10
    for i in range(3):
        y = line_y_start + i * size // 8
        draw.rectangle(
            [inner_margin + size // 16, y, size - inner_margin - size // 16, y + size // 32],
            fill=line_color,
        )

    png_path = os.path.join(assets_dir, "icon.png")
    img.save(png_path, "PNG")
    ico_path = os.path.join(assets_dir, "icon.ico")
    ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (256, 256)]
    img.save(ico_path, "ICO", sizes=ico_sizes)

    return QIcon(png_path)


class HistoryPasteApp:
    """应用程序主类"""

    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("历史粘贴板")
        self.app.setQuitOnLastWindowClosed(False)  # 关闭窗口不退出程序

        # 初始化数据库
        storage.init_db()

        # 应用图标
        self.icon = create_app_icon()
        self.app.setWindowIcon(self.icon)

        # 主窗口
        self.main_window = MainWindow()

        # 剪贴板监控
        self.monitor = ClipboardMonitor()
        self.monitor.new_entry_added.connect(self.main_window.add_new_entry)
        self.monitor.start(interval_ms=300)

        # 系统托盘
        self._setup_tray()

        # 启动时运行清理
        storage.run_cleanup()

    def _setup_tray(self):
        """设置系统托盘"""
        self.tray = QSystemTrayIcon(self.icon, self.app)

        # 托盘菜单
        menu = QMenu()

        show_action = QAction("📋 打开面板", menu)
        show_action.triggered.connect(self._toggle_window)
        menu.addAction(show_action)

        menu.addSeparator()

        settings_action = QAction("⚙ 设置", menu)
        settings_action.triggered.connect(self.main_window._open_settings)
        menu.addAction(settings_action)

        menu.addSeparator()

        quit_action = QAction("❌ 退出", menu)
        quit_action.triggered.connect(self._quit_app)
        menu.addAction(quit_action)

        self.tray.setContextMenu(menu)
        self.tray.setToolTip("历史粘贴板 — 我会记得你的故事")

        # 托盘图标单击 → 切换窗口
        self.tray.activated.connect(self._on_tray_activated)

        self.tray.show()

        # 启动时显示主窗口
        self.main_window.show()

    def _toggle_window(self):
        """切换主窗口显示/隐藏"""
        if self.main_window.isVisible():
            self.main_window.hide()
        else:
            self.main_window.show()
            self.main_window.raise_()
            self.main_window.activateWindow()

    def _on_tray_activated(self, reason):
        """托盘图标被点击"""
        if reason == QSystemTrayIcon.DoubleClick:
            self._toggle_window()
        elif reason == QSystemTrayIcon.Trigger:
            self._toggle_window()

    def _quit_app(self):
        """退出应用"""
        reply = QMessageBox.question(
            self.main_window, "确认退出",
            "退出后剪贴板监控将停止。\n确定要退出历史粘贴板吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            self.monitor.stop()
            self.tray.hide()
            self.app.quit()

    def run(self):
        """启动应用"""
        return self.app.exec()


def main():
    app = HistoryPasteApp()
    sys.exit(app.run())


if __name__ == "__main__":
    main()
