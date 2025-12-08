import json
import os
import logging

logger = logging.getLogger(__name__)

APP_SETTINGS_PATH = "config/app_settings.json"
CONN_SETTINGS_PATH = "config/settings.json"

DEFAULT_APP_SETTINGS = {
    "visible_customers": ["AT&T", "Frontier", "Orange"],
    "enable_custom_rpc": True
}

DEFAULT_CONN_SETTINGS = {
    "host": "127.0.0.1",
    "port": 830,
    "username": "admin",
    "password": "password"
}

class ConfigManager:
    @staticmethod
    def ensure_defaults():
        if not os.path.exists(APP_SETTINGS_PATH):
            ConfigManager.save_json(APP_SETTINGS_PATH, DEFAULT_APP_SETTINGS)
        if not os.path.exists(CONN_SETTINGS_PATH):
            ConfigManager.save_json(CONN_SETTINGS_PATH, DEFAULT_CONN_SETTINGS)

    @staticmethod
    def load_app_settings():
        return ConfigManager.load_json(APP_SETTINGS_PATH, DEFAULT_APP_SETTINGS)

    @staticmethod
    def load_connection_settings():
        return ConfigManager.load_json(CONN_SETTINGS_PATH, DEFAULT_CONN_SETTINGS)

    @staticmethod
    def save_connection_settings(data):
        ConfigManager.save_json(CONN_SETTINGS_PATH, data)

    @staticmethod
    def load_json(path, default):
        try:
            if not os.path.exists(path):
                return default
            with open(path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading {path}: {e}")
            return default

    @staticmethod
    def save_json(path, data):
        try:
            with open(path, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            logger.error(f"Error saving {path}: {e}")
