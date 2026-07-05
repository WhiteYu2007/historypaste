# 技术规范 — 历史粘贴板

## 技术选型

| 层面 | 技术 | 版本 | 原因 |
|------|------|------|------|
| 语言 | Python | 3.11+ | 简单易维护，生态丰富 |
| GUI框架 | PySide6 | >=6.5.0 | Qt 官方 Python 绑定，原生 Windows 体验 |
| 数据库 | SQLite | 内置于 Python | 零配置，单文件，轻量 |
| 剪贴板 | pywin32 | >=306 | Windows 原生 API 访问 |
| 图片处理 | Pillow | >=10.0.0 | 图片读写、剪贴板图片获取 |
| 打包 | PyInstaller | latest | 单文件 .exe 打包 |

## 项目结构

```
historypaste/
├── main.py                  # 入口：系统托盘 + 窗口 + 监控
├── clipboard_monitor.py     # 剪贴板轮询监控 + 复制函数
├── storage.py               # SQLite 数据访问层
├── ui/
│   ├── __init__.py
│   ├── main_window.py       # 主窗口（搜索 + 卡片列表）
│   ├── card_widget.py       # 单条记录卡片
│   ├── settings_dialog.py   # 设置对话框
│   └── styles.py            # 主题样式 + 颜色常量
├── assets/
│   ├── icon.png             # 应用图标（运行时生成）
│   ├── icon.ico             # Windows 图标（.exe 用）
│   └── images/              # 图片存储目录
├── devlog/                  # 开发日志
├── docs/                    # 项目文档
├── requirements.txt         # Python 依赖
├── build.spec               # PyInstaller 打包配置
└── CLAUDE.md                # AI 工作指引
```

## 数据库设计

### 表：clipboard_history

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 主键 |
| content_type | TEXT | NOT NULL | 'text' 或 'image' |
| text_content | TEXT | | 文字内容 |
| image_path | TEXT | | 图片文件相对路径 |
| created_at | TIMESTAMP | NOT NULL | 创建时间（本地时间） |
| pinned | INTEGER | DEFAULT 0 | 置顶标志 |
| size_bytes | INTEGER | DEFAULT 0 | 内容大小 |

### 表：settings

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| key | TEXT | PRIMARY KEY | 设置键 |
| value | TEXT | NOT NULL | 设置值 |

### 预设设置项
| key | 默认值 | 说明 |
|-----|--------|------|
| storage_policy | 'count' | 清理策略：'days' 或 'count' |
| storage_days | '3' | 天数：1/3/5 |
| storage_count | '100' | 条数：50/100/200 |
| auto_start | '0' | 开机自启：'0'/'1' |

## 核心模块说明

### 剪贴板监控（clipboard_monitor.py）
- **轮询间隔**：300ms
- **去重方式**：MD5 哈希比较（忽略相同内容的重复复制）
- **文字获取**：`win32clipboard.GetClipboardData(CF_UNICODETEXT)`
- **图片获取**：`PIL.ImageGrab.grabclipboard()`
- **图片存储**：PNG 格式，保存到 `assets/images/`
- **自我复制抑制**：`mark_self_copy()` 全局标志，防止应用内部复制触发重复记录

### 清理策略（storage.py）
- 按天数：`DELETE WHERE pinned=0 AND created_at < datetime('now', '-N days', 'localtime')`
- 按条数：保留最新 N 条非置顶记录，删除其余
- 执行时机：每次新增记录时、应用启动时
- 注意：置顶记录不受清理影响

### 搜索
- 实时过滤，250ms 防抖
- 搜索文字内容的子串匹配（LIKE %keyword%）
- 搜索结果保持置顶优先 → 时间倒序

## 打包配置

使用 PyInstaller，配置见 `build.spec`：
- 单文件模式
- 图标嵌入
- 隐藏控制台窗口（Windows）
- 包含 `assets/images/` 目录为数据文件
