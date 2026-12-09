"""Application configuration loader."""

import configparser
import sys
from pathlib import Path


def get_application_folder() -> Path:
    """Return the application directory."""

    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent.parent


def load_config() -> configparser.ConfigParser:
    """Load application settings from config.ini."""

    config_path = get_application_folder() / "config.ini"

    if not config_path.is_file():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}"
        )

    config = configparser.ConfigParser(interpolation=None)
    config.read(config_path, encoding="utf-8")

    return config