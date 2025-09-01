def format_file_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return ""
    elif size_bytes < 1024 ** 2:
        return f"({size_bytes / 1024:.2f} KB)"
    elif size_bytes < 1024 ** 3:
        return f"({size_bytes / (1024 ** 2):.2f} MB)"
    else:
        return f"({size_bytes / (1024 ** 3):.2f} GB)"
