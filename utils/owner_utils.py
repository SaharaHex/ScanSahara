import os

def get_file_owner(uid):
    try:
        if os.name != 'nt':
            import pwd # Only available on Unix-like systems
            return pwd.getpwuid(uid).pw_name
    except Exception:
        pass
    return "[Unavailable]"
