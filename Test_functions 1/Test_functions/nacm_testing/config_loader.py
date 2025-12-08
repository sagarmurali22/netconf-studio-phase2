"""
Configuration Loader
Handles loading and saving of connection settings using config.ini.
"""

import configparser
import os
import logging
from typing import Dict, Any

CONFIG_FILE = "config.ini"
logger = logging.getLogger(__name__)

DEFAULT_SETTINGS = {
    "host": "192.168.205.80",
    "port": 830,
    "username": "oper",
    "password": "oper",
    "hostkey_verify": False
}

def load_settings() -> Dict[str, Any]:
    """
    Load settings from config.ini.
    Returns default settings if file is missing or invalid.
    """
    settings = DEFAULT_SETTINGS.copy()
    
    if not os.path.exists(CONFIG_FILE):
        logger.info(f"{CONFIG_FILE} not found. Using defaults.")
        return settings

    config = configparser.ConfigParser()
    try:
        config.read(CONFIG_FILE)
        if "connection" in config:
            conn = config["connection"]
            settings["host"] = conn.get("host", settings["host"])
            settings["username"] = conn.get("username", settings["username"])
            settings["password"] = conn.get("password", settings["password"])
            try:
                settings["port"] = int(conn.get("port", settings["port"]))
            except ValueError:
                logger.warning("Invalid port in config.ini, using default.")
            
            # Since config.ini stores everything as strings, hostkey_verify logic implies False by default 
            # unless we explicitly parse boolean string, but for now defaults are fine.
            
    except Exception as e:
        logger.error(f"Error reading {CONFIG_FILE}: {e}")
    
    return settings

def save_settings(settings: Dict[str, Any]) -> bool:
    """
    Save settings to config.ini.
    """
    config = configparser.ConfigParser()
    
    # Preserve existing content if possible (though we're overwriting usually in this simple case)
    # To be safe, we just write the connection section.
    
    config["connection"] = {
        "host": settings.get("host", ""),
        "port": str(settings.get("port", 830)),
        "username": settings.get("username", ""),
        "password": settings.get("password", "")
    }
    
    try:
        with open(CONFIG_FILE, 'w') as configfile:
            config.write(configfile)
        logger.info(f"Settings saved to {CONFIG_FILE}")
        return True
    except Exception as e:
        logger.error(f"Failed to save settings: {e}")
        return False
