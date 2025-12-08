import os
import datetime
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QComboBox, 
                               QPushButton, QHBoxLayout, QTextEdit, QFileDialog, 
                               QProgressBar, QMessageBox)
from PySide6.QtCore import Qt, QThread, Signal

from gui.config_manager import ConfigManager, ConfigManager

# Backend Imports
from nacm_testing.client import NETCONFClient
from nacm_testing.test_runner import TestRunner
from nacm_testing.tests import load_tests
from nacm_testing import html_report_generator

class TestWorker(QThread):
    log_signal = Signal(str)
    finished_signal = Signal(str) # Emits report path
    error_signal = Signal(str)

    def __init__(self, xml_file, customer_name):
        super().__init__()
        self.xml_file = xml_file
        self.customer_name = customer_name
        self.running = True

    def run(self):
        try:
            cfg = ConfigManager.load_connection_settings()
            if not cfg.get("host") or not cfg.get("username"):
                self.error_signal.emit("Connection details missing in Settings.")
                return

            self.log_signal.emit(f"Connecting to {cfg['host']}...")
            
            client = NETCONFClient(
                host=cfg['host'],
                port=cfg['port'],
                username=cfg['username'],
                password=cfg['password'],
                hostkey_verify=False
            )
            
            if not client.connect():
                self.error_signal.emit("Connection failed.")
                return
            
            self.log_signal.emit("Loading tests...")
            test_cases = load_tests(self.xml_file, use_xml=True)
            self.log_signal.emit(f"Loaded {len(test_cases)} tests.")
            
            runner = TestRunner(client)
            results = []
            
            for i, test in enumerate(test_cases, 1):
                if not self.running: break
                self.log_signal.emit(f"Running [{i}]: {test.get('name')}...")
                result = runner.run_test(test)
                results.append(result)
            
            client.close_session()
            
            # Generate Report
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            report_filename = f"test_report_{timestamp}.html"
            output_path = os.path.join("reports", report_filename)
            
            context = {
                "customer": self.customer_name,
                "suite": os.path.basename(self.xml_file),
                "device": f"{cfg['host']}:{cfg['port']}",
                "user": cfg['username']
            }
            
            full_path = html_report_generator.generate_html_report(results, output_path, context)
            self.finished_signal.emit(full_path)
            
        except Exception as e:
            self.error_signal.emit(str(e))
            
    def stop(self):
        self.running = False


class RunTestsPage(QWidget):
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        
        header = QLabel("Run Test Suite")
        header.setObjectName("HeaderLabel")
        layout.addWidget(header)
        
        # Controls Group
        controls = QHBoxLayout()
        
        self.combo_customer = QComboBox()
        self.combo_customer.setFixedWidth(200)
        self.combo_customer.currentTextChanged.connect(self.on_customer_change)
        
        self.btn_run = QPushButton("Run Tests")
        self.btn_run.setCursor(Qt.PointingHandCursor)
        self.btn_run.setStyleSheet("background-color: #27ae60; color: white; padding: 8px 20px; border-radius: 4px; font-weight: bold; border: none;")
        self.btn_run.clicked.connect(self.start_tests)
        
        controls.addWidget(QLabel("Customer:"))
        controls.addWidget(self.combo_customer)
        controls.addSpacing(20)
        controls.addWidget(self.btn_run)
        controls.addStretch()
        
        layout.addLayout(controls)
        
        # Custom File Picker
        self.file_picker_widget = QWidget()
        fp_layout = QHBoxLayout(self.file_picker_widget)
        fp_layout.setContentsMargins(0, 10, 0, 10)
        self.lbl_file = QLabel("No file selected")
        self.lbl_file.setStyleSheet("color: #666; font-style: italic;")
        btn_browse = QPushButton("Browse XML...")
        btn_browse.clicked.connect(self.browse_file)
        
        fp_layout.addWidget(QLabel("Custom File:"))
        fp_layout.addWidget(self.lbl_file)
        fp_layout.addWidget(btn_browse)
        fp_layout.addStretch()
        
        layout.addWidget(self.file_picker_widget)
        
        # Progress
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet("QProgressBar { height: 4px; border: none; background: #eee; } QProgressBar::chunk { background: #1a73e8; }")
        self.progress.hide()
        layout.addWidget(self.progress)
        
        # Console
        layout.addWidget(QLabel("Live Console:"))
        self.console = QTextEdit()
        self.console.setObjectName("Console")
        self.console.setReadOnly(True)
        layout.addWidget(self.console)
        
        # Open Report Button (Hidden initially)
        self.btn_open_report = QPushButton("Open Report")
        self.btn_open_report.setCursor(Qt.PointingHandCursor)
        self.btn_open_report.setStyleSheet("background-color: #1a73e8; color: white; padding: 10px; border-radius: 4px; font-weight: bold;")
        self.btn_open_report.hide()
        self.btn_open_report.clicked.connect(self.open_last_report)
        layout.addWidget(self.btn_open_report, alignment=Qt.AlignRight)
        
        # Initial State
        self.load_config()
        self.custom_path = None
        self.last_report_path = None
        self.worker = None

    def load_config(self):
        cfg = ConfigManager.load_app_settings()
        customers = cfg.get("visible_customers", [])
        
        self.combo_customer.addItems(customers)
        
        if cfg.get("enable_custom_rpc"):
            self.combo_customer.addItem("Custom File")
            
        # Trigger visibility check
        self.on_customer_change(self.combo_customer.currentText())

    def on_customer_change(self, text):
        if text == "Custom File":
            self.file_picker_widget.show()
        else:
            self.file_picker_widget.hide()

    def browse_file(self):
        f, _ = QFileDialog.getOpenFileName(self, "Select XML", "", "XML Files (*.xml)")
        if f:
            self.custom_path = f
            self.lbl_file.setText(os.path.basename(f))

    def start_tests(self):
        customer = self.combo_customer.currentText()
        xml_file = ""
        
        if customer == "Custom File":
            if not self.custom_path:
                QMessageBox.warning(self, "Error", "Select a file first.")
                return
            xml_file = self.custom_path
        elif customer == "AT&T":
            xml_file = "AT&T_rpc.xml"
        elif customer == "Frontier":
            xml_file = "frontier_rpc.xml"
        elif "Orange" in customer:
             QMessageBox.information(self, "Info", "Orange coming soon.")
             return
        
        if not os.path.exists(xml_file):
             QMessageBox.critical(self, "Error", f"File not found: {xml_file}")
             return

        # UI Prep
        self.console.clear()
        self.console.append(f"Starting execution for {customer}...")
        self.btn_run.setEnabled(False)
        self.progress.setRange(0, 0)
        self.progress.show()
        self.btn_open_report.hide()
        
        self.worker = TestWorker(xml_file, customer)
        self.worker.log_signal.connect(self.console.append)
        self.worker.error_signal.connect(self.on_error)
        self.worker.finished_signal.connect(self.on_finished)
        self.worker.start()

    def on_error(self, msg):
        self.console.append(f"ERROR: {msg}")
        self.btn_run.setEnabled(True)
        self.progress.hide()
        QMessageBox.critical(self, "Error", msg)

    def on_finished(self, path):
        self.btn_run.setEnabled(True)
        self.progress.hide()
        self.console.append(f"DONE. Report saved to: {path}")
        self.last_report_path = path
        self.btn_open_report.show()
        
        QMessageBox.information(self, "Complete", "Tests completed successfully.")

    def open_last_report(self):
        if self.last_report_path and os.path.exists(self.last_report_path):
            os.startfile(os.path.abspath(self.last_report_path))
