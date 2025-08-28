from PyQt5.QtCore import QSettings
from cryptography.fernet import Fernet

# Persistent settings
DARK_MODE_KEY = "dark_mode"
VT_API_KEY = "virustotal_api_key"
APP_ORG = "ScanSahara"
APP_NAME = "FileMetadataViewer"

def get_settings():
    return QSettings(APP_ORG, APP_NAME)

def _get_fernet():
    # Change for release
    x = b'GkYzv6gYvX8rVZKxKZzTgkWq9gJvZz7ZKZzTgkWq9gJ='
    return Fernet(x)

def save_api_key(api_key: str):
    encrypted = _get_fernet().encrypt(api_key.strip().encode()).decode()
    get_settings().setValue(VT_API_KEY, encrypted)

def get_api_key():
    encrypted = get_settings().value(VT_API_KEY, "")
    if not encrypted:
        return ""
    try:
        return _get_fernet().decrypt(encrypted.encode()).decode()
    except Exception:
        return ""

def is_dark_mode_enabled():
    return get_settings().value(DARK_MODE_KEY, "false").lower() == "true"

def toggle_dark_mode_setting():
    settings = get_settings()
    current = settings.value(DARK_MODE_KEY, "false")
    new_value = "false" if current == "true" else "true"
    settings.setValue(DARK_MODE_KEY, new_value)
    return new_value