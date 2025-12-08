from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
                               QStackedWidget, QLabel, QPushButton, QButtonGroup)
from PySide6.QtCore import Qt

from gui.pages.run_tests import RunTestsPage
from gui.pages.reports import ReportsPage
from gui.pages.settings import SettingsPage
from gui.pages.single_rpc import SingleRpcPage

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("NETCONF Studio")
        self.resize(1200, 800)
        
        # Central Container
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # --- Sidebar ---
        self.sidebar = QWidget()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(240)
        sb_layout = QVBoxLayout(self.sidebar)
        sb_layout.setContentsMargins(0, 0, 0, 0)
        sb_layout.setSpacing(5)
        
        # Title
        title = QLabel("NETCONF Studio")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #1a73e8; padding: 25px 0 25px 0;")
        sb_layout.addWidget(title)
        
        # Nav Buttons
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        
        self.btn_run = self.create_nav_button("Run Tests", 0)
        self.btn_single = self.create_nav_button("Single RPC", 1)
        self.btn_reports = self.create_nav_button("Reports", 2)
        self.btn_settings = self.create_nav_button("Settings", 3)
        
        sb_layout.addWidget(self.btn_run)
        sb_layout.addWidget(self.btn_single)
        sb_layout.addWidget(self.btn_reports)
        sb_layout.addWidget(self.btn_settings)
        sb_layout.addStretch()
        
        # Version
        ver = QLabel("v1.0.0")
        ver.setAlignment(Qt.AlignCenter)
        ver.setStyleSheet("color: #9aa0a6; padding-bottom: 20px;")
        sb_layout.addWidget(ver)
        
        main_layout.addWidget(self.sidebar)
        
        # --- Content ---
        self.stack = QStackedWidget()
        
        # Pages
        self.page_run = RunTestsPage()
        self.page_single = SingleRpcPage()
        self.page_reports = ReportsPage()
        self.page_settings = SettingsPage()
        
        self.stack.addWidget(self.page_run)      # 0
        self.stack.addWidget(self.page_single)   # 1
        self.stack.addWidget(self.page_reports)  # 2
        self.stack.addWidget(self.page_settings) # 3
        
        main_layout.addWidget(self.stack)
        
        # Init
        self.btn_run.setChecked(True)
        self.switch_page(0)

    def create_nav_button(self, text, index):
        btn = QPushButton(text)
        btn.setObjectName("NavButton")
        btn.setCheckable(True)
        btn.setCursor(Qt.PointingHandCursor)
        self.nav_group.addButton(btn, index)
        btn.clicked.connect(lambda: self.switch_page(index))
        return btn

    def switch_page(self, index):
        self.stack.setCurrentIndex(index)
        # Optional: refresh reports page if switched to
        if index == 2:
            self.page_reports.refresh_list()
