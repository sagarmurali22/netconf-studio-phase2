import datetime
from PySide6.QtWidgets import (QLabel, QComboBox, QPushButton, QVBoxLayout, QHBoxLayout, 
                               QTextEdit, QMessageBox, QSplitter)
from PySide6.QtCore import Qt
from .base_page import BasePage
from .runner import TestWorker  # Reuse worker if possible, or simple direct call since it's single
# Actually for single RPC we want immediate feedback in the text editor, better to separate.

from nacm_testing.client import NETCONFClient
from nacm_testing.test_runner import TestRunner
from nacm_testing.tests import load_tests
from nacm_testing import config_loader

class SingleRpcPage(BasePage):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.add_header("Single RPC Editor")
        
        # Toolbar
        toolbar = QHBoxLayout()
        
        self.combo_source = QComboBox()
        self.combo_source.addItems(["Select Suite...", "AT&T", "Frontier"])
        self.combo_source.currentTextChanged.connect(self.load_rpcs)
        
        self.combo_rpc = QComboBox()
        self.combo_rpc.addItem("Select RPC...")
        self.combo_rpc.currentIndexChanged.connect(self.populate_editor)
        
        self.btn_send = QPushButton("Send RPC")
        self.btn_send.setStyleSheet("background-color: #27ae60; color: white; border: none; padding: 6px 12px; border-radius: 4px; font-weight: bold;")
        self.btn_send.clicked.connect(self.send_rpc)
        
        toolbar.addWidget(QLabel("Source:"))
        toolbar.addWidget(self.combo_source)
        toolbar.addWidget(QLabel("RPC:"))
        toolbar.addWidget(self.combo_rpc)
        toolbar.addStretch()
        toolbar.addWidget(self.btn_send)
        
        self.layout.addLayout(toolbar)
        
        # Splitter for Request / Response
        splitter = QSplitter(Qt.Vertical)
        
        # Request Editor
        req_widget = QSplitter(Qt.Vertical) # Just using widget container
        self.req_editor = QTextEdit()
        self.req_editor.setPlaceholderText("<!-- XML RPC Payload -->")
        self.req_editor.setStyleSheet("font-family: Consolas; font-size: 13px; background-color: #2d2d2d; color: #e0e0e0;")
        
        # Response Viewer
        self.res_viewer = QTextEdit()
        self.res_viewer.setReadOnly(True)
        self.res_viewer.setPlaceholderText("<!-- RPC Reply will appear here -->")
        self.res_viewer.setStyleSheet("font-family: Consolas; font-size: 13px; background-color: #1e1e1e; color: #a5d6a7;")
        
        splitter.addWidget(QLabel("RPC Request (XML):"))
        splitter.addWidget(self.req_editor)
        splitter.addWidget(QLabel("RPC Reply:"))
        splitter.addWidget(self.res_viewer)
        splitter.setSizes([30, 400, 30, 300])
        
        self.layout.addWidget(splitter)
        
        # Data
        self.loaded_tests = []
        self.current_test = None

    def load_rpcs(self, source):
        self.combo_rpc.clear()
        self.combo_rpc.addItem("Select RPC...")
        self.req_editor.clear()
        self.loaded_tests = []
        
        xml_file = ""
        if source == "AT&T":
            xml_file = "AT&T_rpc.xml"
        elif source == "Frontier":
            xml_file = "frontier_rpc.xml"
            
        if xml_file:
            try:
                self.loaded_tests = load_tests(xml_file, use_xml=True)
                for t in self.loaded_tests:
                    self.combo_rpc.addItem(t.get('name', 'Unnamed'))
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to load tests: {e}")

    def populate_editor(self, index):
        if index <= 0 or index > len(self.loaded_tests):
            return
            
        test = self.loaded_tests[index - 1]
        self.current_test = test
        
        # Prefer rpc_payload if available
        payload = test.get('rpc_payload', '')
        self.req_editor.setPlainText(payload)
        self.res_viewer.clear()

    def send_rpc(self):
        payload = self.req_editor.toPlainText().strip()
        if not payload:
            QMessageBox.warning(self, "Warning", "RPC payload is empty.")
            return

        # Prepare a temporary test case dict to reuse TestRunner logic
        temp_test = {
            "name": "Manual Single RPC",
            "rpc_payload": payload,
            # We don't necessarily care about expected result here, just running it
        }

        # Settings
        settings = config_loader.load_settings()
        if not settings.get("host"):
            QMessageBox.critical(self, "Error", "Connection settings not configured.")
            return

        self.res_viewer.setPlainText("Sending...")
        
        # Run in thread? Yes, always.
        self.worker = TestWorkerSingle(settings, temp_test)
        self.worker.finished_signal.connect(self.on_rpc_finished)
        self.worker.start()

    def on_rpc_finished(self, result):
        import xml.dom.minidom
        
        # Format Reply
        reply = result.get('rpc_reply') or result.get('error') or "No Reply"
        
        # Try to format XML
        try:
            dom = xml.dom.minidom.parseString(reply)
            pretty = dom.toprettyxml(indent="  ")
            self.res_viewer.setPlainText(pretty)
        except:
            self.res_viewer.setPlainText(reply)


# Helper Thread for Single Run
from PySide6.QtCore import QThread, Signal
class TestWorkerSingle(QThread):
    finished_signal = Signal(dict)
    
    def __init__(self, settings, test_case):
        super().__init__()
        self.settings = settings
        self.test_case = test_case
        
    def run(self):
        result_data = {}
        try:
            client = NETCONFClient(
                host=self.settings['host'],
                port=self.settings['port'],
                username=self.settings['username'],
                password=self.settings['password'],
                hostkey_verify=self.settings['hostkey_verify']
            )
            if client.connect():
                runner = TestRunner(client)
                result = runner.run_test(self.test_case)
                result_data = result
                client.close_session()
            else:
                result_data = {"error": "Connection Failed"}
        except Exception as e:
            result_data = {"error": str(e)}
            
        self.finished_signal.emit(result_data)
