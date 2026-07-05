"""
淡蓝色主题样式表
"""

# ==================== 颜色常量 ====================
COLOR_BG = "#F0F6FC"            # 窗口背景：极淡蓝白
COLOR_CARD_BG = "#FFFFFF"       # 卡片背景：纯白
COLOR_CARD_HOVER = "#E3F0FA"    # 卡片悬停：淡蓝
COLOR_PRIMARY = "#4A9EF7"       # 主色调/强调色：中蓝
COLOR_PRIMARY_DARK = "#3A8AE0"  # 主色调深色版
COLOR_PIN = "#FFB84D"           # 置顶色：金色
COLOR_PIN_BG = "#FFF8EC"        # 置顶卡片背景
COLOR_TEXT = "#2C3E50"          # 主文字：深蓝灰
COLOR_TEXT_SECONDARY = "#7F8C9B"  # 次要文字：灰蓝
COLOR_BORDER = "#DDE8F2"        # 边框色
COLOR_DELETE = "#E5676B"        # 删除按钮色
COLOR_DELETE_HOVER = "#D14A4F"  # 删除按钮悬停
COLOR_SEARCH_BG = "#FFFFFF"     # 搜索框背景
COLOR_SEARCH_BORDER = "#C8D8E8" # 搜索框边框
COLOR_STATUSBAR = "#E8EFF7"     # 状态栏背景
COLOR_SCROLLBAR = "#C0D0E0"     # 滚动条颜色

# ==================== 全局样式表 ====================

GLOBAL_STYLESHEET = f"""
/* ===== 全局 ===== */
QWidget {{
    font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
    font-size: 13px;
    color: {COLOR_TEXT};
}}

/* ===== 主窗口 ===== */
QMainWindow {{
    background-color: {COLOR_BG};
}}

/* ===== 搜索框 ===== */
QLineEdit {{
    background-color: {COLOR_SEARCH_BG};
    border: 1px solid {COLOR_SEARCH_BORDER};
    border-radius: 10px;
    padding: 8px 36px 8px 14px;
    font-size: 14px;
    color: {COLOR_TEXT};
}}

QLineEdit:focus {{
    border: 1px solid {COLOR_PRIMARY};
    background-color: #FFFFFF;
}}

QLineEdit::placeholder {{
    color: {COLOR_TEXT_SECONDARY};
}}

/* ===== 按钮 ===== */
QPushButton {{
    background-color: {COLOR_PRIMARY};
    color: white;
    border: none;
    border-radius: 6px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: bold;
}}

QPushButton:hover {{
    background-color: {COLOR_PRIMARY_DARK};
}}

QPushButton:pressed {{
    background-color: #2E7DD4;
}}

/* ===== 滚动区域 ===== */
QScrollArea {{
    background-color: transparent;
    border: none;
}}

QScrollBar:vertical {{
    background-color: transparent;
    width: 8px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical {{
    background-color: {COLOR_SCROLLBAR};
    border-radius: 4px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: #A0B8D0;
}}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {{
    background: transparent;
}}

/* ===== 状态栏 ===== */
QStatusBar {{
    background-color: {COLOR_STATUSBAR};
    border-top: 1px solid {COLOR_BORDER};
    color: {COLOR_TEXT_SECONDARY};
    font-size: 12px;
    padding: 4px 8px;
}}

/* ===== 标签 ===== */
QLabel {{
    color: {COLOR_TEXT};
}}

/* ===== 单选按钮 ===== */
QRadioButton {{
    spacing: 8px;
    color: {COLOR_TEXT};
}}

QRadioButton::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 9px;
    border: 2px solid {COLOR_SEARCH_BORDER};
    background-color: white;
}}

QRadioButton::indicator:checked {{
    border: 2px solid {COLOR_PRIMARY};
    background-color: {COLOR_PRIMARY};
}}

/* ===== 下拉框 ===== */
QComboBox {{
    background-color: white;
    border: 1px solid {COLOR_SEARCH_BORDER};
    border-radius: 6px;
    padding: 6px 12px;
    color: {COLOR_TEXT};
    min-width: 80px;
}}

QComboBox:hover {{
    border: 1px solid {COLOR_PRIMARY};
}}

QComboBox::drop-down {{
    border: none;
    padding-right: 8px;
}}

QComboBox QAbstractItemView {{
    background-color: white;
    border: 1px solid {COLOR_SEARCH_BORDER};
    border-radius: 4px;
    selection-background-color: {COLOR_CARD_HOVER};
    padding: 4px;
}}

/* ===== 复选框 ===== */
QCheckBox {{
    spacing: 8px;
    color: {COLOR_TEXT};
}}

QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid {COLOR_SEARCH_BORDER};
    background-color: white;
}}

QCheckBox::indicator:checked {{
    border: 2px solid {COLOR_PRIMARY};
    background-color: {COLOR_PRIMARY};
}}
"""

# ==================== 卡片样式（代码中动态应用） ====================

CARD_STYLE_BASE = f"""
    background-color: {COLOR_CARD_BG};
    border: 1px solid {COLOR_BORDER};
    border-radius: 10px;
    padding: 12px;
"""

CARD_STYLE_PINNED = f"""
    background-color: {COLOR_PIN_BG};
    border: 1px solid {COLOR_PIN};
    border-radius: 10px;
    padding: 12px;
"""

BUTTON_ICON_STYLE = """
    QPushButton {
        background-color: transparent;
        border: none;
        border-radius: 4px;
        padding: 4px 8px;
        font-size: 11px;
        color: #7F8C9B;
    }
    QPushButton:hover {
        background-color: #E8EEF5;
        color: #2C3E50;
    }
"""

BUTTON_DELETE_STYLE = f"""
    QPushButton {{
        background-color: transparent;
        border: none;
        border-radius: 4px;
        padding: 4px 8px;
        font-size: 11px;
        color: {COLOR_TEXT_SECONDARY};
    }}
    QPushButton:hover {{
        background-color: #FDECEC;
        color: {COLOR_DELETE};
    }}
"""

SETTINGS_BUTTON_STYLE = f"""
    QPushButton {{
        background-color: transparent;
        border: 1px solid {COLOR_SEARCH_BORDER};
        border-radius: 8px;
        padding: 6px 10px;
        font-size: 14px;
        color: {COLOR_TEXT_SECONDARY};
    }}
    QPushButton:hover {{
        background-color: {COLOR_CARD_HOVER};
        border: 1px solid {COLOR_PRIMARY};
        color: {COLOR_PRIMARY};
    }}
"""
