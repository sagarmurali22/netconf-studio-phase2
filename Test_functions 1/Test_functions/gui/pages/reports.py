import os
import glob
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QListWidget, 
                               QListWidgetItem, QPushButton, QHBoxLayout, QMessageBox)
from PySide6.QtCore import Qt

class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        
        header = QLabel("Reports History")
        header.setObjectName("HeaderLabel")
        layout.addWidget(header)
        
        # List
        self.list_widget = QListWidget()
        self.list_widget.cursor().setShape(Qt.PointingHandCursor)
        self.list_widget.itemDoubleClicked.connect(self.open_report)
        layout.addWidget(self.list_widget)
        
        # Actions
        actions = QHBoxLayout()
        
        btn_refresh = QPushButton("Refresh")
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.clicked.connect(self.refresh_list)
        
        btn_open = QPushButton("Open Selected")
        btn_open.setCursor(Qt.PointingHandCursor)
        btn_open.setStyleSheet("background-color: #1a73e8; color: white; border-radius: 4px; padding: 8px 16px;")
        btn_open.clicked.connect(self.open_selected)
        
        actions.addWidget(btn_refresh)
        actions.addStretch()
        actions.addWidget(btn_open)
        
        layout.addLayout(actions)
        
        self.refresh_list()

    def refresh_list(self):
        self.list_widget.clear()
        
        # Combine scan from root/reports and root (legacy)
        search_paths = [
            os.path.join("reports", "test_report_*.html"),
            "test_report_*.html"
        ]
        
        files = []
        for ptrn in search_paths:
            files.extend(glob.glob(ptrn))
            
        # Sort by mtime desc
        files.sort(key=os.path.getmtime, reverse=True)
        
        for f in files:
            # Show filename
            item = QListWidgetItem(f)
            item.setData(Qt.UserRole, f) # Store full path
            self.list_widget.addItem(item)
            
    def open_report(self, item):
        path = item.data(Qt.UserRole)
        os.startfile(os.path.abspath(path))

    def open_selected(self):
        item = self.list_widget.currentItem()
        if item:
            self.open_report(item)
        else:
            QMessageBox.information(self, "Info", "Please select a report to open.")
