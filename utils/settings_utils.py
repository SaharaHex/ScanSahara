from PyQt5.QtCore import QSettings
# Persistent settings
DARK_MODE_KEY = "dark_mode"
VT_API_KEY = "virustotal_api_key"
APP_ORG = "ScanSahara"
APP_NAME = "FileMetadataViewer"

def get_settings():
    return QSettings(APP_ORG, APP_NAME)

def get_api_key():
    return get_settings().value(VT_API_KEY, "").strip()

def save_api_key(key: str):
    settings = get_settings()
    settings.setValue(VT_API_KEY, key.strip())

def is_dark_mode_enabled():
    return get_settings().value(DARK_MODE_KEY, "false").lower() == "true"

def toggle_dark_mode_setting():
    settings = get_settings()
    current = settings.value(DARK_MODE_KEY, "false")
    new_value = "false" if current == "true" else "true"
    settings.setValue(DARK_MODE_KEY, new_value)
    return new_value