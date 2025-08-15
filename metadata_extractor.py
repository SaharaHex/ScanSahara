import os
import time
from pathlib import Path
from PIL import Image
import magic

from permission_utils import decode_permissions
from hash_utils import compute_all_hashes
from icon_utils import icon_for

def extract_metadata(file_path, show_icon=True):
    # Convert file path to Path object for easier manipulation
    path = Path(file_path)

    # Retrieve basic file statistics (size, timestamps, permissions)
    stats = path.stat()

    # Attempt to detect MIME type and file type using libmagic
    try:
        mime_type = magic.from_file(file_path, mime=True)
        file_type = magic.from_file(file_path)
    except Exception as e:
        # Fallback values if detection fails
        mime_type = "Unknown"
        file_type = f"Error detecting type: {e}"

    # Extract permission code in octal format (e.g., '755')
    perm_code = oct(stats.st_mode)[-3:]

    # Compute multiple cryptographic hashes (e.g., MD5, SHA256)
    hashes = compute_all_hashes(file_path)

    # Initialize metadata list with basic file attributes
    metadata = [
        f"{icon_for('file', show_icon)}File: {path.name}",
        f"{icon_for('path', show_icon)}Path: {path.resolve()}",
        f"{icon_for('size', show_icon)}Size: {stats.st_size} bytes",
        f"{icon_for('created', show_icon)}Created: {time.ctime(stats.st_ctime)}",
        f"{icon_for('modified', show_icon)}Modified: {time.ctime(stats.st_mtime)}",
        f"{icon_for('mime', show_icon)}MIME Type: {mime_type}",
        f"{icon_for('type', show_icon)}File Type: {file_type}",
        f"{icon_for('permissions', show_icon)}Permissions: {perm_code}",
    ]

    # Decode permission bits into human-readable format (e.g., rwx)
    metadata.extend(decode_permissions(perm_code, show_icon))

    # Append hash values to metadata
    metadata.append(f"\n{icon_for('hashes', show_icon)}File Hashes:")
    for algo, value in hashes.items():
        metadata.append(f"  {algo}: {value}")

    # Retrieve file owner (Unix only; not supported on Windows)
    if os.name != 'nt':
        try:
            import pwd  # Only available on Unix-like systems
            owner = pwd.getpwuid(stats.st_uid).pw_name
            metadata.append(f"{icon_for('owner', show_icon)}Owner: {owner}")
        except Exception:
            metadata.append(f"{icon_for('owner', show_icon)}Owner: [Unavailable]")

    # Attempt to extract embedded metadata from image files
    try:
        img = Image.open(file_path)
        if img.info:
            metadata.append(f"\n{icon_for('image_meta', show_icon)}Embedded Metadata:")
            for key, value in img.info.items():
                metadata.append(f"  {key}: {value}")
        else:
            metadata.append(f"\n{icon_for('image_meta', show_icon)}No image metadata found.")
    except Exception:
        # Handle non-image files or unreadable formats
        metadata.append(f"\n{icon_for('image_meta', show_icon)}No image metadata found.")

    return metadata
