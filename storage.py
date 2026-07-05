"""
存储管理模块 - SQLite 数据库操作
"""

import sqlite3
import os
import sys
from datetime import datetime, timedelta
from typing import Optional


def _get_data_dir() -> str:
    """获取数据存储目录。
    打包后使用 %APPDATA%/HistoryPaste，开发中使用项目目录。
    """
    if getattr(sys, 'frozen', False):
        # PyInstaller 打包后：存到用户 AppData，避免临时目录被清理
        data_dir = os.path.join(os.environ['APPDATA'], 'HistoryPaste')
    else:
        data_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(data_dir, exist_ok=True)
    return data_dir


DB_PATH = os.path.join(_get_data_dir(), "history.db")


def get_connection() -> sqlite3.Connection:
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """初始化数据库表"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clipboard_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content_type TEXT NOT NULL,
            text_content TEXT,
            image_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            pinned INTEGER DEFAULT 0,
            size_bytes INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    # 插入默认设置（如果不存在）
    defaults = {
        "storage_policy": "count",
        "storage_days": "3",
        "storage_count": "100",
        "auto_start": "0",
    }
    for key, value in defaults.items():
        cursor.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            (key, value),
        )

    conn.commit()
    conn.close()


# ==================== 剪贴板历史 CRUD ====================


def add_entry(content_type: str, text_content: Optional[str] = None,
              image_path: Optional[str] = None, size_bytes: int = 0) -> int:
    """添加一条剪贴板记录，返回新记录的 ID。使用本地时间戳。"""
    conn = get_connection()
    cursor = conn.cursor()
    local_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO clipboard_history (content_type, text_content, image_path, size_bytes, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (content_type, text_content, image_path, size_bytes, local_now),
    )
    conn.commit()
    entry_id = cursor.lastrowid
    conn.close()
    return entry_id


def get_entries(search: str = "", limit: int = 200, offset: int = 0) -> list[dict]:
    """查询剪贴板历史，支持关键词搜索。置顶优先，时间倒序。"""
    conn = get_connection()
    cursor = conn.cursor()

    if search:
        cursor.execute(
            "SELECT * FROM clipboard_history "
            "WHERE (content_type = 'text' AND text_content LIKE ?) "
            "   OR (content_type = 'image' AND image_path LIKE ?) "
            "ORDER BY pinned DESC, created_at DESC "
            "LIMIT ? OFFSET ?",
            (f"%{search}%", f"%{search}%", limit, offset),
        )
    else:
        cursor.execute(
            "SELECT * FROM clipboard_history "
            "ORDER BY pinned DESC, created_at DESC "
            "LIMIT ? OFFSET ?",
            (limit, offset),
        )

    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_entry_count(search: str = "") -> int:
    """获取记录总数"""
    conn = get_connection()
    cursor = conn.cursor()
    if search:
        cursor.execute(
            "SELECT COUNT(*) FROM clipboard_history "
            "WHERE (content_type = 'text' AND text_content LIKE ?) "
            "   OR (content_type = 'image' AND image_path LIKE ?)",
            (f"%{search}%", f"%{search}%"),
        )
    else:
        cursor.execute("SELECT COUNT(*) FROM clipboard_history")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def get_entry_by_id(entry_id: int) -> Optional[dict]:
    """根据 ID 获取单条记录"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clipboard_history WHERE id = ?", (entry_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def pin_entry(entry_id: int):
    """置顶一条记录"""
    conn = get_connection()
    conn.execute("UPDATE clipboard_history SET pinned = 1 WHERE id = ?", (entry_id,))
    conn.commit()
    conn.close()


def unpin_entry(entry_id: int):
    """取消置顶"""
    conn = get_connection()
    conn.execute("UPDATE clipboard_history SET pinned = 0 WHERE id = ?", (entry_id,))
    conn.commit()
    conn.close()


def toggle_pin(entry_id: int) -> int:
    """切换置顶状态，返回新状态（0 或 1）"""
    entry = get_entry_by_id(entry_id)
    if entry is None:
        return 0
    new_state = 0 if entry["pinned"] else 1
    conn = get_connection()
    conn.execute("UPDATE clipboard_history SET pinned = ? WHERE id = ?",
                 (new_state, entry_id))
    conn.commit()
    conn.close()
    return new_state


def delete_entry(entry_id: int):
    """删除一条记录（如果是图片，同时删除图片文件）"""
    entry = get_entry_by_id(entry_id)
    if entry and entry["content_type"] == "image" and entry["image_path"]:
        image_path = entry["image_path"]
        if os.path.exists(image_path):
            try:
                os.remove(image_path)
            except OSError:
                pass
    conn = get_connection()
    conn.execute("DELETE FROM clipboard_history WHERE id = ?", (entry_id,))
    conn.commit()
    conn.close()


def delete_all():
    """删除所有记录（包括图片文件）"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT image_path FROM clipboard_history WHERE content_type = 'image'")
    for row in cursor.fetchall():
        if row["image_path"] and os.path.exists(row["image_path"]):
            try:
                os.remove(row["image_path"])
            except OSError:
                pass
    cursor.execute("DELETE FROM clipboard_history")
    conn.commit()
    conn.close()


# ==================== 清理策略 ====================


def cleanup_by_age(days: int):
    """删除超过指定天数的非置顶记录"""
    conn = get_connection()
    cursor = conn.cursor()
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    # 先删图片文件
    cursor.execute(
        "SELECT image_path FROM clipboard_history "
        "WHERE pinned = 0 AND content_type = 'image' AND created_at < ?",
        (cutoff,),
    )
    for row in cursor.fetchall():
        if row["image_path"] and os.path.exists(row["image_path"]):
            try:
                os.remove(row["image_path"])
            except OSError:
                pass
    cursor.execute(
        "DELETE FROM clipboard_history WHERE pinned = 0 AND created_at < ?",
        (cutoff,),
    )
    conn.commit()
    conn.close()


def cleanup_by_count(max_count: int):
    """保留最新 max_count 条非置顶记录，删除多余的"""
    conn = get_connection()
    cursor = conn.cursor()

    # 统计非置顶记录数
    cursor.execute("SELECT COUNT(*) FROM clipboard_history WHERE pinned = 0")
    count = cursor.fetchone()[0]

    if count <= max_count:
        conn.close()
        return

    # 找到需要删除的记录的 ID（最旧的那些）
    cursor.execute(
        "SELECT id FROM clipboard_history WHERE pinned = 0 "
        "ORDER BY created_at DESC LIMIT -1 OFFSET ?",
        (max_count,),
    )
    ids_to_delete = [row["id"] for row in cursor.fetchall()]

    # 删除图片文件
    for entry_id in ids_to_delete:
        cursor.execute(
            "SELECT image_path FROM clipboard_history WHERE id = ?", (entry_id,)
        )
        row = cursor.fetchone()
        if row and row["image_path"] and os.path.exists(row["image_path"]):
            try:
                os.remove(row["image_path"])
            except OSError:
                pass

    cursor.executemany(
        "DELETE FROM clipboard_history WHERE id = ?",
        [(eid,) for eid in ids_to_delete],
    )
    conn.commit()
    conn.close()


def run_cleanup():
    """根据当前设置执行清理策略"""
    settings = get_settings()
    policy = settings.get("storage_policy", "count")

    if policy == "days":
        days = int(settings.get("storage_days", "3"))
        cleanup_by_age(days)
    else:
        max_count = int(settings.get("storage_count", "100"))
        cleanup_by_count(max_count)


# ==================== 设置操作 ====================


def get_settings() -> dict[str, str]:
    """获取所有设置，返回字典"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT key, value FROM settings")
    rows = cursor.fetchall()
    conn.close()
    return {row["key"]: row["value"] for row in rows}


def update_setting(key: str, value: str):
    """更新单个设置"""
    conn = get_connection()
    conn.execute(
        "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
        (key, value),
    )
    conn.commit()
    conn.close()
