import os
import datetime
import xml.dom.minidom
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QComboBox, 
                               QPushButton, QHBoxLayout, QTextEdit, QProgressBar, 
                               QMessageBox, QSplitter)
from PySide6.QtCore import Qt, QThread, Signal

from gui.config_manager import ConfigManager
from nacm_testing.client import NETCONFClient
from nacm_testing.test_runner import TestRunner
from nacm_testing.tests import load_tests
from nacm_testing import html_report_generator

class SingleRpcWorker(QThread):
    log_signal = Signal(str)
    result_signal = Signal(dict)
    finished_signal = Signal(str) # Report path
    error_signal = Signal(str)

    def __init__(self, rpc_name, payload, customer_name, suite_name):
        super().__init__()
        self.rpc_name = rpc_name
        self.payload = payload
        self.customer_name = customer_name
        self.suite_name = suite_name

    def run(self):
        try:
            cfg = ConfigManager.load_connection_settings()
            if not cfg.get("host"):
                self.error_signal.emit("Connection details missing.")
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
            
            self.log_signal.emit(f"Sending RPC: {self.rpc_name}")
            
            # Construct a test case dict for runner
            test_case = {
                "name": self.rpc_name,
                "rpc_payload": self.payload,
                # "expected_result": "access-granted" # Optional, we just want to run it
            }
            
            runner = TestRunner(client)
            result = runner.run_test(test_case)
            
            client.close_session()
            
            self.result_signal.emit(result)
            
            # Generate Single Report
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            report_filename = f"single_test_report_{timestamp}.html"
            output_path = os.path.join("reports", report_filename)
            
            context = {
                "customer": self.customer_name,
                "suite": self.suite_name,
                "device": f"{cfg['host']}:{cfg['port']}",
                "user": cfg['username']
            }
            
            full_path = html_report_generator.generate_html_report([result], output_path, context)
            self.finished_signal.emit(full_path)
            
        except Exception as e:
            self.error_signal.emit(str(e))

class SingleRpcPage(QWidget):
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        
        header = QLabel("Run Single RPC")
        header.setObjectName("HeaderLabel")
        layout.addWidget(header)
        
        # Toolbar
        toolbar = QHBoxLayout()
        
        self.combo_customer = QComboBox()
        self.combo_customer.setFixedWidth(200)
        self.combo_customer.currentTextChanged.connect(self.on_customer_change)
        
        self.combo_rpc = QComboBox()
        self.combo_rpc.setFixedWidth(250)
        self.combo_rpc.addItem("Select RPC...")
        
        self.btn_load = QPushButton("Load RPC")
        self.btn_load.setCursor(Qt.PointingHandCursor)
        self.btn_load.setStyleSheet("background-color: #f1f3f4; color: #333; border: 1px solid #dadce0; border-radius: 4px; padding: 6px 12px;")
        self.btn_load.clicked.connect(self.load_rpc_payload)
        
        self.btn_run = QPushButton("Run RPC")
        self.btn_run.setCursor(Qt.PointingHandCursor)
        self.btn_run.setStyleSheet("background-color: #1a73e8; color: white; padding: 8px 24px; border-radius: 4px; font-weight: bold; border: none;")
        self.btn_run.clicked.connect(self.run_rpc)
        
        toolbar.addWidget(QLabel("Customer:"))
        toolbar.addWidget(self.combo_customer)
        toolbar.addWidget(QLabel("RPC:"))
        toolbar.addWidget(self.combo_rpc)
        toolbar.addWidget(self.btn_load)
        toolbar.addStretch()
        toolbar.addWidget(self.btn_run)
        
        layout.addLayout(toolbar)
        
        # Loading Indicator
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setStyleSheet("QProgressBar { height: 4px; border: none; background: #eee; } QProgressBar::chunk { background: #1a73e8; }")
        self.progress.hide()
        layout.addWidget(self.progress)
        
        # Editors (Splitter)
        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet("QSplitter::handle { background-color: #e0e0e0; }")
        
        # Left: Request
        req_container = QWidget()
        req_layout = QVBoxLayout(req_container)
        req_layout.setContentsMargins(0,0,5,0)
        req_layout.addWidget(QLabel("RPC Request (Editable)"))
        
        self.req_editor = QTextEdit()
        self.req_editor.setObjectName("Console") # Reuse styling
        req_layout.addWidget(self.req_editor)
        
        # Right: Response
        res_container = QWidget()
        res_layout = QVBoxLayout(res_container)
        res_layout.setContentsMargins(5,0,0,0)
        
        # Status Header
        status_layout = QHBoxLayout()
        status_layout.addWidget(QLabel("RPC Reply"))
        self.lbl_status = QLabel("")
        self.lbl_status.setStyleSheet("font-weight: bold; margin-left: 10px;")
        status_layout.addWidget(self.lbl_status)
        status_layout.addStretch()
        
        self.btn_open_report = QPushButton("Open Report")
        self.btn_open_report.setCursor(Qt.PointingHandCursor)
        self.btn_open_report.setStyleSheet("color: #1a73e8; font-weight: bold; border: 1px solid #e0e0e0; border-radius: 4px; padding: 4px 8px; background: white;")
        self.btn_open_report.clicked.connect(self.open_last_report)
        self.btn_open_report.hide()
        status_layout.addWidget(self.btn_open_report)
        
        res_layout.addLayout(status_layout)
        
        self.res_viewer = QTextEdit()
        self.res_viewer.setObjectName("Console")
        self.res_viewer.setReadOnly(True)
        self.res_viewer.setStyleSheet("background-color: #f8f9fa;")
        res_layout.addWidget(self.res_viewer)
        
        splitter.addWidget(req_container)
        splitter.addWidget(res_container)
        splitter.setSizes([500, 500])
        
        layout.addWidget(splitter)
        
        # State
        self.loaded_tests = []
        self.last_report_path = None
        self.worker = None
        
        self.load_customers()

    def load_customers(self):
        cfg = ConfigManager.load_app_settings()
        customers = cfg.get("visible_customers", [])
        self.combo_customer.addItems(customers)
        self.on_customer_change(self.combo_customer.currentText())

    def on_customer_change(self, text):
        self.combo_rpc.clear()
        self.combo_rpc.addItem("Select RPC...")
        self.loaded_tests = []
        self.req_editor.clear()
        
        xml_file = ""
        if text == "AT&T": xml_file = "AT&T_rpc.xml"
        elif text == "Frontier": xml_file = "frontier_rpc.xml"
        
        if xml_file and os.path.exists(xml_file):
            try:
                self.loaded_tests = load_tests(xml_file, use_xml=True)
                for t in self.loaded_tests:
                    self.combo_rpc.addItem(t.get('name', 'Unnamed'))
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to load tests: {e}")

    def load_rpc_payload(self):
        idx = self.combo_rpc.currentIndex()
        if idx <= 0: return # First item is placeholder
        
        test = self.loaded_tests[idx - 1]
        payload = test.get('rpc_payload', '')
        self.req_editor.setPlainText(payload)

    def run_rpc(self):
        payload = self.req_editor.toPlainText().strip()
        if not payload:
            QMessageBox.warning(self, "Warning", "RPC Payload is empty.")
            return

        self.btn_run.setEnabled(False)
        self.progress.show()
        self.res_viewer.setPlainText("Sending...")
        self.lbl_status.setText("")
        self.btn_open_report.hide()
        
        customer = self.combo_customer.currentText()
        rpc_name = self.combo_rpc.currentText()
        if rpc_name == "Select RPC...": rpc_name = "Manual RPC"
        
        suite = f"{customer} Suite" if customer else "Single RPC"
        
        self.worker = SingleRpcWorker(rpc_name, payload, customer, suite)
        self.worker.result_signal.connect(self.on_result)
        self.worker.finished_signal.connect(self.on_finished)
        self.worker.error_signal.connect(self.on_error)
        self.worker.start()

    def on_result(self, result):
        import xml.dom.minidom
        
        reply = result.get('rpc_reply') or result.get('error') or "No Reply"
        status = result.get('result', 'unknown')
        
        # Colorize Status
        color = "#555"
        if status == "access-granted": color = "#27ae60" # Green
        elif status == "access-denied": color = "#d35400" # Orange
        elif status == "failed": color = "#c0392b" # Red
        
        self.lbl_status.setText(status.upper())
        self.lbl_status.setStyleSheet(f"color: {color}; font-weight: bold; margin-left: 10px;")
        
        # Pretty Print XML
        try:
            dom = xml.dom.minidom.parseString(reply)
            pretty = dom.toprettyxml(indent="  ")
            self.res_viewer.setPlainText(pretty)
        except:
            self.res_viewer.setPlainText(reply)

    def on_finished(self, path):
        self.btn_run.setEnabled(True)
        self.progress.hide()
        self.last_report_path = path
        self.btn_open_report.show()

    def on_error(self, msg):
        self.btn_run.setEnabled(True)
        self.progress.hide()
        self.res_viewer.setPlainText(f"ERROR: {msg}")
        QMessageBox.critical(self, "Error", msg)

    def open_last_report(self):
        if self.last_report_path and os.path.exists(self.last_report_path):
            os.startfile(os.path.abspath(self.last_report_path))
