LIGHT_THEME_QSS = """
/* Global */
QWidget {
    background-color: #f8f9fa;
    color: #333333;
    font-family: 'Segoe UI', sans-serif;
    font-size: 14px;
}

/* Sidebar */
#Sidebar {
    background-color: #ffffff;
    border-right: 1px solid #e0e0e0;
}
QPushButton#NavButton {
    text-align: left;
    padding: 12px 20px;
    border: none;
    background-color: transparent;
    color: #555;
    font-size: 15px;
    border-left: 4px solid transparent;
}
QPushButton#NavButton:hover {
    background-color: #f1f3f4;
    color: #000;
}
QPushButton#NavButton:checked {
    background-color: #e8f0fe;
    color: #1967d2;
    border-left: 4px solid #1967d2;
    font-weight: bold;
}

/* Header */
QLabel#HeaderLabel {
    font-size: 24px;
    font-weight: 600;
    color: #202124;
    margin-bottom: 20px;
}

/* Inputs */
QLineEdit {
    padding: 8px;
    border: 1px solid #dadce0;
    border-radius: 4px;
    background: #fff;
    selection-background-color: #badcfd;
}
QLineEdit:focus {
    border: 2px solid #1a73e8;
}

/* Buttons */
QPushButton.primary {
    background-color: #1a73e8;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: 500;
}
QPushButton.primary:hover {
    background-color: #1557b0;
}

QComboBox {
    padding: 6px;
    border: 1px solid #dadce0;
    border-radius: 4px;
    background: white;
}

/* Log Console */
QTextEdit#Console {
    background-color: #ffffff;
    border: 1px solid #e0e0e0;
    color: #444;
    font-family: Consolas, monospace;
    font-size: 13px;
    border-radius: 4px;
}

/* List Widget */
QListWidget {
    background-color: #fff;
    border: 1px solid #dadce0;
    border-radius: 4px;
}
QListWidget::item {
    padding: 8px;
    border-bottom: 1px solid #f1f3f4;
}
QListWidget::item:selected {
    background-color: #e8f0fe;
    color: #1967d2;
}
"""
