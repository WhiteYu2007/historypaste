"""
剪贴板监控模块 - 轮询 Windows 剪贴板，检测文字和图片变化
"""

import hashlib
import os
import sys
import time
import uuid

from PySide6.QtCore import QTimer, QObject, Signal

import storage


# 图片存储目录（打包后存到 AppData，开发中存到项目目录）
def _get_images_dir() -> str:
    if getattr(sys, 'frozen', False):
        images_dir = os.path.join(os.environ['APPDATA'], 'HistoryPaste', 'images')
    else:
        images_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "images")
    os.makedirs(images_dir, exist_ok=True)
    return images_dir


IMAGES_DIR = _get_images_dir()

# 自我复制抑制标志：应用自己写入剪贴板时设为 True，
# 监控器下一轮检测到后更新基线哈希并跳过记录
_suppress_next = False


def mark_self_copy():
    """标记下一次剪贴板变化是由应用自身触发的，监控器应忽略。"""
    global _suppress_next
    _suppress_next = True


class ClipboardMonitor(QObject):
    """剪贴板监控器，定时轮询剪贴板内容"""

    # 信号：新内容被添加到历史中
    new_entry_added = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._last_text_hash = ""
        self._last_image_hash = ""
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._check_clipboard)
        self._running = False

    def start(self, interval_ms: int = 300):
        """开始监控剪贴板"""
        if not self._running:
            # 记录当前剪贴板内容，避免启动时重复
            self._snapshot_current()
            self._timer.start(interval_ms)
            self._running = True

    def stop(self):
        """停止监控"""
        self._timer.stop()
        self._running = False

    def _snapshot_current(self):
        """记录当前剪贴板的哈希，避免首次轮询就重复记录"""
        try:
            import win32clipboard
            win32clipboard.OpenClipboard()
            try:
                if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
                    data = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
                    self._last_text_hash = hashlib.md5(data.encode("utf-16-le")).hexdigest()
            except Exception:
                pass
            win32clipboard.CloseClipboard()
        except Exception:
            pass

        try:
            from PIL import ImageGrab
            img = ImageGrab.grabclipboard()
            if img is not None:
                self._last_image_hash = hashlib.md5(img.tobytes()).hexdigest()
        except Exception:
            pass

    def _check_clipboard(self):
        """检查剪贴板是否有新内容"""
        global _suppress_next

        # 如果应用自身触发了剪贴板变更，更新基线哈希并跳过记录
        if _suppress_next:
            _suppress_next = False
            self._snapshot_current()
            return

        try:
            self._check_text()
        except Exception:
            pass

        try:
            self._check_image()
        except Exception:
            pass

    def _check_text(self):
        """检查文字剪贴板"""
        import win32clipboard

        try:
            win32clipboard.OpenClipboard()
        except Exception:
            return

        try:
            if not win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
                return

            data = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
            if not data:
                return

            current_hash = hashlib.md5(data.encode("utf-16-le")).hexdigest()
            if current_hash == self._last_text_hash:
                return

            self._last_text_hash = current_hash

            text = str(data).strip()
            if not text:
                return

            size_bytes = len(text.encode("utf-8"))
            entry_id = storage.add_entry(
                content_type="text",
                text_content=text,
                size_bytes=size_bytes,
            )
            storage.run_cleanup()

            entry = storage.get_entry_by_id(entry_id)
            if entry:
                self.new_entry_added.emit(entry)

        finally:
            try:
                win32clipboard.CloseClipboard()
            except Exception:
                pass

    def _check_image(self):
        """检查图片剪贴板"""
        from PIL import ImageGrab

        img = ImageGrab.grabclipboard()
        if img is None:
            return

        current_hash = hashlib.md5(img.tobytes()).hexdigest()
        if current_hash == self._last_image_hash:
            return

        self._last_image_hash = current_hash

        # 保存图片
        filename = f"{int(time.time() * 1000)}_{uuid.uuid4().hex[:8]}.png"
        filepath = os.path.join(IMAGES_DIR, filename)
        img.save(filepath, "PNG")
        size_bytes = os.path.getsize(filepath)

        entry_id = storage.add_entry(
            content_type="image",
            image_path=filepath,
            size_bytes=size_bytes,
        )
        storage.run_cleanup()

        entry = storage.get_entry_by_id(entry_id)
        if entry:
            self.new_entry_added.emit(entry)


def copy_text_to_clipboard(text: str):
    """将文字复制到 Windows 剪贴板"""
    import win32clipboard

    try:
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardText(text, win32clipboard.CF_UNICODETEXT)
    finally:
        try:
            win32clipboard.CloseClipboard()
        except Exception:
            pass
    mark_self_copy()


def copy_image_to_clipboard(image_path: str):
    """将图片文件复制到 Windows 剪贴板"""
    import win32clipboard
    from PIL import Image
    from io import BytesIO

    img = Image.open(image_path)
    output = BytesIO()
    img.convert("RGB").save(output, format="BMP")
    data = output.getvalue()[14:]  # 去掉 BMP 文件头，只保留 DIB 数据

    try:
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
    finally:
        try:
            win32clipboard.CloseClipboard()
        except Exception:
            pass
    mark_self_copy()
