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
    "virus_total": "🛡️",
    "high_risk": "🔴",
    "suspicious": "🟠",
    "clean": "🟢"
}

def icon_for(key, show_icon):
    # Return the icon for a given key if show_icon is True; otherwise return an empty string

    return f"{ICONS.get(key, '')} " if show_icon else ""
