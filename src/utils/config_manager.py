import json
import os
from src.utils.logger import logger, base_path

CONFIG_FILE = os.path.join(base_path, "config.json")


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                logger.info("Configuration loaded successfully")
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading config.json: {e}")

    return {
        "last_com_port": "",
        "calibration": {}
    }


def save_config(config_data):
    """Saves the configuration dictionary to a JSON file"""
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config_data, f, indent=4)
            logger.info("Configuration saved successfully")
    except Exception as e:
        logger.error(f"Error saving config.json: {e}")