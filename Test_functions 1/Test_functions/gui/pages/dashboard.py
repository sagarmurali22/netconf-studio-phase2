import os
import glob
from PySide6.QtWidgets import QLabel, QPushButton, QHBoxLayout, QFrame, QVBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor
from .base_page import BasePage

class DashboardPage(BasePage):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.add_header("Dashboard")
        
        # Stats Layout
        self.stats_layout = QHBoxLayout()
        self.layout.addLayout(self.stats_layout)
        
        # Actions
        action_label = QLabel("Quick Actions")
        action_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 30px; margin-bottom: 10px;")
        self.layout.addWidget(action_label)
        
        actions_layout = QHBoxLayout()
        
        self.btn_run_suite = QPushButton("Run Test Suite")
        self.btn_run_suite.setFixedSize(200, 50)
        self.btn_run_suite.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_run_suite.setStyleSheet("background-color: #3498db; color: white; border-radius: 6px; font-weight: bold;")
        self.btn_run_suite.clicked.connect(lambda: self.main_window.nav_list.setCurrentRow(1))
        
        self.btn_open_report = QPushButton("Open Latest Report")
        self.btn_open_report.setFixedSize(200, 50)
        self.btn_open_report.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_open_report.setStyleSheet("background-color: #27ae60; color: white; border-radius: 6px; font-weight: bold;")
        self.btn_open_report.clicked.connect(self.open_latest_report)
        
        actions_layout.addWidget(self.btn_run_suite)
        actions_layout.addWidget(self.btn_open_report)
        actions_layout.addStretch()
        
        self.layout.addLayout(actions_layout)
        self.layout.addStretch()
        
        # Refresh Data
        self.refresh_stats()

    def refresh_stats(self):
        # Count Reports
        reports = glob.glob("test_report_*.html") + glob.glob("single_test_report_*.html")
        total_runs = len(reports)
        
        # Update UI (Clear previous widgets)
        while self.stats_layout.count():
            child = self.stats_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
        self.create_card(self.stats_layout, "Total Reports", str(total_runs), "#34495e")
        self.create_card(self.stats_layout, "Last Run", "Unknown", "#7f8c8d")

    def create_card(self, layout, title, value, color="#3498db"):
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {color}; border-radius: 8px; color: white;")
        frame.setFixedSize(220, 110)
        
        fl = QVBoxLayout(frame)
        val_lbl = QLabel(value)
        val_lbl.setStyleSheet("font-size: 32px; font-weight: bold;")
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("font-size: 14px; opacity: 0.8;")
        
        fl.addWidget(val_lbl)
        fl.addWidget(title_lbl)
        
        layout.addWidget(frame)

    def open_latest_report(self):
        reports = glob.glob("test_report_*.html")
        if not reports:
            return
            
        # Get latest
        latest_file = max(reports, key=os.path.getctime)
        if os.name == 'nt':
            os.startfile(latest_file)
        else:
            # Linux/Mac support if needed
            pass
