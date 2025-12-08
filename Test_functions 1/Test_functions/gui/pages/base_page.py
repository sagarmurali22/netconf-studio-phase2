from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

class BasePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)

    def add_header(self, title):
        label = QLabel(title)
        label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 20px;")
        self.layout.addWidget(label)
