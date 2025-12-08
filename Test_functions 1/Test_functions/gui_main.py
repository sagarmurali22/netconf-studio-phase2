import sys
import logging
import os
from PySide6.QtWidgets import QApplication

# Config
from gui.config_manager import ConfigManager

# Main Window
from gui.mainwindow import MainWindow

def main():
    # Setup Logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # Ensure directories
    os.makedirs("reports", exist_ok=True)
    os.makedirs("config", exist_ok=True)

    # Initialize Config Manager to check/create defaults
    ConfigManager.ensure_defaults()

    app = QApplication(sys.argv)
    
    # Load Styles
    from gui.styles import LIGHT_THEME_QSS
    app.setStyleSheet(LIGHT_THEME_QSS)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
