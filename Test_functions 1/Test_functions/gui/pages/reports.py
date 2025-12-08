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
        
        btn_delete = QPushButton("Delete Selected")
        btn_delete.setCursor(Qt.PointingHandCursor)
        btn_delete.setStyleSheet("background-color: #ff9800; color: white; border-radius: 4px; padding: 8px 16px; border: none;")
        btn_delete.clicked.connect(self.delete_selected)
        
        btn_clear = QPushButton("Clear History")
        btn_clear.setCursor(Qt.PointingHandCursor)
        btn_clear.setStyleSheet("background-color: #dc3545; color: white; border-radius: 4px; padding: 8px 16px; border: none;")
        btn_clear.clicked.connect(self.clear_history)
        
        btn_open = QPushButton("Open Selected")
        btn_open.setCursor(Qt.PointingHandCursor)
        btn_open.setStyleSheet("background-color: #1a73e8; color: white; border-radius: 4px; padding: 8px 16px; border: none;")
        btn_open.clicked.connect(self.open_selected)
        
        actions.addWidget(btn_refresh)
        actions.addWidget(btn_delete)
        actions.addWidget(btn_clear)
        actions.addStretch()
        actions.addWidget(btn_open)
        
        layout.addLayout(actions)
        
        self.refresh_list()

    def refresh_list(self):
        self.list_widget.clear()
        
        # Combine scan from root/reports and root (legacy)
        search_paths = [
            os.path.join("reports", "test_report_*.html"),
            os.path.join("reports", "single_test_report_*.html"),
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
        if os.path.exists(path):
            os.startfile(os.path.abspath(path))
        else:
            QMessageBox.warning(self, "Error", "File not found. It may have been deleted.")
            self.refresh_list()

    def open_selected(self):
        item = self.list_widget.currentItem()
        if item:
            self.open_report(item)
        else:
            QMessageBox.information(self, "Info", "Please select a report to open.")

    def delete_selected(self):
        item = self.list_widget.currentItem()
        if not item:
            QMessageBox.warning(self, "Warning", "Please select a report to delete.")
            return

        path = item.data(Qt.UserRole)
        if not os.path.exists(path):
            QMessageBox.warning(self, "Error", "File not found. refreshing list.")
            self.refresh_list()
            return

        reply = QMessageBox.question(
            self, 
            "Delete Report", 
            f"Are you sure you want to delete?\n{os.path.basename(path)}",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                os.remove(path)
                self.refresh_list()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete file: {e}")

    def clear_history(self):
        count = self.list_widget.count()
        if count == 0:
            QMessageBox.information(self, "Info", "No reports to clear.")
            return

        reply = QMessageBox.question(
            self, 
            "Clear History", 
            "Are you sure you want to delete ALL reports?\nThis action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                # Get all files currently listed
                files_to_delete = []
                for i in range(count):
                    item = self.list_widget.item(i)
                    files_to_delete.append(item.data(Qt.UserRole))
                
                deleted_count = 0
                for f in files_to_delete:
                    if os.path.exists(f):
                        os.remove(f)
                        deleted_count += 1
                
                self.refresh_list()
                QMessageBox.information(self, "Success", f"Deleted {deleted_count} reports.")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error clearing history: {e}")
