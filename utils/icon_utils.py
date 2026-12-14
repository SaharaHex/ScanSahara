import os
import platform

ICONS = {
    "file": "📄",
    "path": "📁",
    "size": "📏",
    "created": "🕒",
    "modified": "📝",
    "mime": "🧪",
    "type": "🔍",
    "permissions": "🔐",
    "owner": "👤",
    "group": "👥",
    "others": "🌍",
    "hashes": "🔑",
    "image_meta": "🖼️",
    "video_meta": "🎞️",
    "virus_total": "🛡️",
    "high_risk": "🔴",
    "suspicious": "🟠",
    "clean": "🟢"
}

# Detect if running on a Unix-like system
IS_UNIX = os.name == "posix" or platform.system() in {"Linux", "Darwin"}

def icon_for(key, show_icon):
    # Return the icon for a given key if show_icon is True and not on Unix-like systems; otherwise return an empty string

    if show_icon and not IS_UNIX:
        return f"{ICONS.get(key, '')} "
    return ""
