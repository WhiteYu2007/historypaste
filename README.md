# 📋 历史粘贴板 (HistoryPaste)

一款 Windows 桌面历史剪贴板管理工具。自动记录文字和图片复制内容，支持搜索、置顶、删除，系统托盘常驻运行。

## ✨ 功能

- 🔍 **自动记录** — 文字和图片复制内容自动存入历史，300ms 轮询检测
- 🔎 **快速搜索** — 支持关键词搜索历史记录
- 📌 **置顶收藏** — 重要内容一键置顶，不受清理策略影响
- 🗑️ **智能清理** — 按时间（1/3/5 天）或条数（50/100/200 条）自动清理旧记录
- 🖼️ **图片支持** — 截图、复制的图片统一保存为 PNG
- 📋 **一键复用** — 点击卡片复制到剪贴板，手动 Ctrl+V 粘贴
- 🚀 **开机自启** — 可选开机自动启动（注册表 Run 键）
- 🎨 **简洁界面** — 淡蓝色主题，圆角卡片设计

## 🖥️ 界面截图

> 运行 `python main.py` 即可看到主界面

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| 语言 | Python 3.13 |
| GUI | PySide6 (Qt) |
| 数据库 | SQLite |
| 剪贴板 | pywin32 / Pillow |
| 打包 | PyInstaller |

## 📁 项目结构

```
historypaste/
├── main.py                  # 入口：系统托盘 + 窗口 + 监控启动
├── clipboard_monitor.py     # 剪贴板轮询（300ms）+ 复制函数
├── storage.py               # SQLite CRUD + 清理策略 + 设置
├── ui/
│   ├── main_window.py       # 主窗口（搜索 + 卡片列表）
│   ├── card_widget.py       # 卡片组件（文字/图片）
│   ├── settings_dialog.py   # 设置对话框
│   └── styles.py            # 颜色常量 + 全局 QSS
├── assets/
│   └── images/              # 图片记录存储
├── docs/                    # 项目文档
├── devlog/                  # 开发日志
├── requirements.txt         # Python 依赖
├── build.spec               # PyInstaller 配置
└── CLAUDE.md                # AI 开发指引
```

## 🚀 快速开始

### 环境要求

- Windows 10/11
- Python 3.10+

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行

```bash
python main.py
```

### 打包为 .exe

```bash
pyinstaller --clean build.spec
# 输出文件：dist/HistoryPaste.exe
```

## 💾 数据存储

| 运行方式 | 数据库位置 |
|----------|-----------|
| `python main.py` | 项目目录下 `history.db` |
| `HistoryPaste.exe` | `%APPDATA%\HistoryPaste\history.db` |

图片保存在同目录下的 `images/` 文件夹中。删除 `history.db` 和 `images/` 即可清除所有历史记录。

## 📄 开源协议

MIT License
