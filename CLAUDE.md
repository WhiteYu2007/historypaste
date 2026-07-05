# CLAUDE.md — 历史粘贴板项目指引

## 项目简介

一款 Windows 桌面历史剪贴板管理工具。Python + PySide6，SQLite 存储，系统托盘运行。

## 标准文档路径

修改代码前，先阅读对应的标准文档：

| 文档 | 路径 | 说明 |
|------|------|------|
| 需求文档 | [docs/requirements.md](docs/requirements.md) | 功能需求、用户确认记录 |
| 技术规范 | [docs/technical-spec.md](docs/technical-spec.md) | 技术选型、数据库设计、模块说明 |
| 设计规范 | [docs/design-spec.md](docs/design-spec.md) | 色板、布局、交互规范 |
| 构建指南 | [docs/build-guide.md](docs/build-guide.md) | 环境搭建、运行、打包步骤 |
| 开发日志 | [devlog/](devlog/) | 按日期记录完成事项和待办 |

## 工作流程

1. **理解需求** → 阅读 [docs/requirements.md](docs/requirements.md)
2. **设计方案** → 参考 [docs/technical-spec.md](docs/technical-spec.md) 了解现有架构
3. **UI 修改** → 遵循 [docs/design-spec.md](docs/design-spec.md) 的色彩和布局规范
4. **实现代码** → 保持与现有代码风格一致
5. **验证** → 运行 `python main.py` 测试
6. **记录** → 在 [devlog/](devlog/) 中新增或更新日志
7. **打包** → 参考 [docs/build-guide.md](docs/build-guide.md)

## 项目结构速查

```
historypaste/
├── main.py                  # 入口：系统托盘 + 窗口 + 监控启动
├── clipboard_monitor.py     # 剪贴板轮询（300ms）+ 复制函数 + 自我抑制
├── storage.py               # SQLite CRUD + 清理策略 + 设置读写
├── ui/
│   ├── main_window.py       # 主窗口（搜索 + 卡片列表 + 状态栏）
│   ├── card_widget.py       # 卡片组件（文字/图片 + 置顶/删除）
│   ├── settings_dialog.py   # 设置对话框（策略 + 开机自启）
│   └── styles.py            # 颜色常量 + 全局 QSS + 组件样式
├── assets/
│   ├── icon.png / icon.ico  # 应用图标（运行时自动生成）
│   └── images/              # 图片记录存储
├── docs/                    # 项目文档
├── devlog/                  # 开发日志
├── requirements.txt         # Python 依赖
└── build.spec               # PyInstaller 配置
```

## 关键设计决策

- **时间存储**：使用本地时间 `datetime.now()`，不用 SQLite `CURRENT_TIMESTAMP`（UTC）
- **去重机制**：MD5 哈希比对剪贴板内容
- **自我复制抑制**：`clipboard_monitor.mark_self_copy()` 防止应用内部复制产生重复记录
- **置顶不受清理影响**：清理策略跳过 `pinned=1` 的记录
- **图片格式**：统一保存为 PNG

## 注意事项

- 修改 `storage.py` 数据库结构后，可能需要删除 `history.db` 让数据库重建
- 修改 `clipboard_monitor.py` 的哈希逻辑时，确保 `mark_self_copy()` 机制不受影响
- UI 修改遵循设计规范的色板，不要引入新颜色
- PySide6 的信号连接使用 `Signal.connect()`，不要用 `@Slot` 装饰器
