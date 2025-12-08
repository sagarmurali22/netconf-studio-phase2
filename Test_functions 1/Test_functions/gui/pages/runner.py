import os
import datetime
from PySide6.QtWidgets import (QLabel, QComboBox, QPushButton, QVBoxLayout, 
                               QHBoxLayout, QTextEdit, QProgressBar, QFileDialog, QMessageBox, QWidget)
from PySide6.QtCore import Qt, QThread, Signal
from .base_page import BasePage

from nacm_testing.client import NETCONFClient
from nacm_testing.test_runner import TestRunner
from nacm_testing.tests import load_tests
from nacm_testing import config_loader
from nacm_testing import html_report_generator

# Thread Worker for running tests
class TestWorker(QThread):
    log_signal = Signal(str)
    finished_signal = Signal(list)
    error_signal = Signal(str)

    def __init__(self, xml_file, customer_name):
        super().__init__()
        self.xml_file = xml_file
        self.customer_name = customer_name
        self.running = True

    def run(self):
        try:
            settings = config_loader.load_settings()
            if not settings.get("host") or not settings.get("username"):
                self.error_signal.emit("Connection settings missing.")
                return

            self.log_signal.emit(f"Connecting to {settings['host']}...")
            
            client = NETCONFClient(
                host=settings['host'],
                port=settings['port'],
                username=settings['username'],
                password=settings['password'],
                hostkey_verify=settings['hostkey_verify']
            )
            
            if not client.connect():
                self.error_signal.emit("Connection failed.")
                return
            
            self.log_signal.emit("Connected. Loading tests...")
            test_cases = load_tests(self.xml_file, use_xml=True)
            self.log_signal.emit(f"Loaded {len(test_cases)} tests.")
            
            runner = TestRunner(client)
            results = []
            
            for i, test in enumerate(test_cases, 1):
                if not self.running: break
                
                self.log_signal.emit(f"Running [{i}/{len(test_cases)}]: {test.get('name')}...")
                result = runner.run_test(test)
                results.append(result)
                
            client.close_session()
            self.finished_signal.emit(results)
            
        except Exception as e:
            self.error_signal.emit(str(e))

    def stop(self):
        self.running = False


class RunnerPage(BasePage):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.add_header("Run Test Suite")
        
        # Controls
        controls_layout = QHBoxLayout()
        
        self.combo_customer = QComboBox()
        self.combo_customer.addItems(["AT&T", "Frontier", "Orange (Coming Soon)", "Custom File"])
        self.combo_customer.setFixedWidth(200)
        self.combo_customer.setStyleSheet("padding: 8px;")
        self.combo_customer.currentTextChanged.connect(self.on_customer_change)
        
        self.btn_run = QPushButton("Run Tests")
        self.btn_run.setFixedWidth(150)
        self.btn_run.setStyleSheet("background-color: #27ae60; color: white; border: none; padding: 10px; border-radius: 4px; font-weight: bold;")
        self.btn_run.clicked.connect(self.run_tests)
        
        controls_layout.addWidget(QLabel("Select Customer:"))
        controls_layout.addWidget(self.combo_customer)
        controls_layout.addSpacing(20)
        controls_layout.addWidget(self.btn_run)
        controls_layout.addStretch()
        
        self.layout.addLayout(controls_layout)
        
        # File Picker (Hidden by default)
        self.file_picker_widget = QWidget()
        fp_layout = QHBoxLayout(self.file_picker_widget)
        self.lbl_file = QLabel("No file selected")
        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self.browse_file)
        fp_layout.addWidget(QLabel("XML File:"))
        fp_layout.addWidget(self.lbl_file)
        fp_layout.addWidget(btn_browse)
        fp_layout.addStretch()
        
        self.layout.addWidget(self.file_picker_widget)
        self.file_picker_widget.hide()
        
        # Progress Bar
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet("QProgressBar { height: 4px; background: #ddd; border: none; } QProgressBar::chunk { background: #3498db; }")
        self.layout.addWidget(self.progress)
        self.progress.hide()
        
        # Console Log
        self.layout.addWidget(QLabel("Execution Log:"))
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setStyleSheet("background-color: #1e1e1e; color: #dcdcdc; font-family: Consolas, monospace; border-radius: 4px; padding: 10px;")
        self.layout.addWidget(self.console)
        
        # Worker Ref
        self.worker = None
        self.custom_file_path = None

    def on_customer_change(self, text):
        if text == "Custom File":
            self.file_picker_widget.show()
        else:
            self.file_picker_widget.hide()

    def browse_file(self):
        fname, _ = QFileDialog.getOpenFileName(self, "Select XML Test File", "", "XML Files (*.xml)")
        if fname:
            self.custom_file_path = fname
            self.lbl_file.setText(os.path.basename(fname))

    def run_tests(self):
        customer = self.combo_customer.currentText()
        xml_file = ""
        
        if customer == "AT&T":
            xml_file = "AT&T_rpc.xml"
        elif customer == "Frontier":
            xml_file = "frontier_rpc.xml"
        elif customer == "Custom File":
            if not self.custom_file_path:
                QMessageBox.warning(self, "Warning", "Please select a file first.")
                return
            xml_file = self.custom_file_path
        elif "Orange" in customer:
            QMessageBox.information(self, "Info", "Orange suite is coming soon.")
            return

        if not os.path.exists(xml_file):
             QMessageBox.critical(self, "Error", f"File not found: {xml_file}")
             return

        # Start Execution
        self.console.clear()
        self.console.append(f"Starting test suite: {customer}")
        self.btn_run.setEnabled(False)
        self.progress.show()
        self.progress.setRange(0, 0) # Indeterminate mode
        
        self.worker = TestWorker(xml_file, customer)
        self.worker.log_signal.connect(self.log_message)
        self.worker.error_signal.connect(self.on_error)
        self.worker.finished_signal.connect(lambda res: self.on_finished(res, customer, xml_file))
        self.worker.start()

    def log_message(self, msg):
        self.console.append(msg)

    def on_error(self, msg):
        self.console.append(f"ERROR: {msg}")
        self.btn_run.setEnabled(True)
        self.progress.hide()
        QMessageBox.critical(self, "Execution Error", msg)

    def on_finished(self, results, customer, xml_file):
        self.btn_run.setEnabled(True)
        self.progress.hide()
        self.console.append(f"Completed. Scanned {len(results)} tests.")
        
        # Generate Report
        try:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            report_file = f"test_report_{timestamp}.html"
            settings = config_loader.load_settings()
            
            context = {
                "customer": customer,
                "suite": os.path.basename(xml_file),
                "device": f"{settings.get('host')}:{settings.get('port')}",
                "user": settings.get('username')
            }
            
            path = html_report_generator.generate_html_report(results, report_file, context)
            self.console.append(f"Report generated: {path}")
            
            # Ask to open
            reply = QMessageBox.question(self, "Tests Complete", "Tests finished successfully.\nOpen report now?", QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                os.startfile(path)
                
            # Refresh Dashboard stats since new report exists
            # (Requires reference or signal, skipping for now)

        except Exception as e:
            self.console.append(f"Failed to generate report: {e}")
