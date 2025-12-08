from PySide6.QtWidgets import (QWidget, QFormLayout, QLineEdit, QPushButton, 
                               QVBoxLayout, QLabel, QMessageBox, QHBoxLayout)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator
from gui.config_manager import ConfigManager

class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(20)
        
        # Header
        header = QLabel("Connection Settings")
        header.setObjectName("HeaderLabel")
        main_layout.addWidget(header)
        
        # Form Container
        form_container = QWidget()
        form_layout = QFormLayout(form_container)
        form_layout.setSpacing(15)
        form_layout.setContentsMargins(0, 0, 0, 0)
        
        # Inputs
        self.host_input = QLineEdit()
        self.host_input.setPlaceholderText("192.168.1.1")
        
        self.port_input = QLineEdit()
        self.port_input.setValidator(QIntValidator(1, 65535))
        self.port_input.setPlaceholderText("830")
        self.port_input.setFixedWidth(100)
        
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("admin")
        
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.Password)
        self.pass_input.setPlaceholderText("password")
        
        # Add to Form
        form_layout.addRow("Host IP:", self.host_input)
        form_layout.addRow("Port:", self.port_input)
        form_layout.addRow("Username:", self.user_input)
        form_layout.addRow("Password:", self.pass_input)
        
        main_layout.addWidget(form_container)
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.btn_save = QPushButton("Save Connection Settings")
        self.btn_save.setCursor(Qt.PointingHandCursor)
        self.btn_save.addClassName("primary") if hasattr(QPushButton, "addClassName") else None
        # Manual ID for QSS
        self.btn_save.setProperty("class", "primary") 
        self.btn_save.setStyleSheet("background-color: #1a73e8; color: white; border: none; padding: 10px 20px; border-radius: 4px; font-weight: bold;")
        
        self.btn_save.clicked.connect(self.save_settings)
        
        btn_layout.addWidget(self.btn_save)
        btn_layout.addStretch()
        
        main_layout.addLayout(btn_layout)
        main_layout.addStretch()
        
        self.load_settings()

    def load_settings(self):
        cfg = ConfigManager.load_connection_settings()
        self.host_input.setText(cfg.get("host", ""))
        self.port_input.setText(str(cfg.get("port", "830")))
        self.user_input.setText(cfg.get("username", ""))
        self.pass_input.setText(cfg.get("password", ""))

    def save_settings(self):
        host = self.host_input.text().strip()
        port = self.port_input.text().strip()
        user = self.user_input.text().strip()
        
        if not host or not port or not user:
            QMessageBox.warning(self, "Validation Error", "Please fill in all required fields.")
            return

        data = {
            "host": host,
            "port": int(port),
            "username": user,
            "password": self.pass_input.text()
        }
        
        ConfigManager.save_connection_settings(data)
        QMessageBox.information(self, "Success", "Settings saved successfully.")
