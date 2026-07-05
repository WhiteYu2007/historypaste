# 构建与打包指南 — 历史粘贴板

## 环境准备

### 前提条件
- Windows 10/11
- Python 3.11+
- pip（随 Python 安装）

### 安装依赖

```powershell
cd historypaste
pip install -r requirements.txt
```

依赖清单：
- PySide6 >= 6.5.0
- pywin32 >= 306
- Pillow >= 10.0.0

## 开发运行

```powershell
python main.py
```

应用将在系统托盘启动，同时显示主窗口。

## 打包为 .exe

### 1. 安装 PyInstaller

```powershell
pip install pyinstaller
```

### 2. 确保图标文件存在

运行一次 `python main.py`，会自动生成 `assets/icon.png` 和 `assets/icon.ico`。

### 3. 执行打包

```powershell
pyinstaller build.spec
```

或使用命令行直接打包：

```powershell
pyinstaller --onefile --windowed --icon=assets/icon.ico --name HistoryPaste --add-data "assets/images;assets/images" main.py
```

### 4. 获取 .exe

打包完成后，在 `dist/` 目录下找到 `HistoryPaste.exe`。

## 打包参数说明

| 参数 | 说明 |
|------|------|
| `--onefile` | 打包为单个 .exe 文件 |
| `--windowed` | 不显示控制台窗口 |
| `--icon` | 指定 .exe 图标 |
| `--name` | 输出文件名 |
| `--add-data` | 打包额外数据文件夹 |

## 安装程序（可选）

使用 NSIS（Nullsoft Scriptable Install System）创建安装程序：
1. 安装 NSIS
2. 编辑 `installer.nsi`
3. 编译：`makensis installer.nsi`

安装程序功能：
- 桌面快捷方式
- 开始菜单快捷方式
- 可选开机自启

## 目录清理

打包过程中生成的临时文件（可安全删除）：
- `build/` — 构建临时文件
- `__pycache__/` — Python 缓存
- `*.spec` — 保留 `build.spec`，其他可删
