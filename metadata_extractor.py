import time
from pathlib import Path
from PIL import Image
import magic

from utils import icon_for, decode_permissions, compute_all_hashes, get_file_owner, get_threat_color, format_file_size, extract_video_codec_info
from api.virustotal_api import query_hash  # Add this import

def extract_metadata(file_path, check_virustotal=False):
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
    # After computing hashes, used for VirusTotal
    sha256 = hashes.get("SHA256")

    # Optionally query VirusTotal
    vt_result = None
    if check_virustotal and sha256:
        vt_result = query_hash(sha256)

    try:
        img = Image.open(file_path)
        image_info = img.info if img.info else None
    except Exception:
        image_info = None

    # Attempt to extract codec details from video files
    try:
        video_info = extract_video_codec_info(file_path)
    except Exception:
        video_info = None

    return {
        "path": path,
        "stats": stats,
        "mime_type": mime_type,
        "file_type": file_type,
        "perm_code": perm_code,
        "hashes": hashes,
        "sha256": sha256,
        "vt_result": vt_result,
        "owner": get_file_owner(stats.st_uid),
        "image_info": image_info,
        "video_info": video_info
    }

def format_metadata(data, show_icon=True):
    path = data["path"]
    stats = data["stats"]
    # Initialize metadata list with basic file attributes
    metadata = [
        f"{icon_for('file', show_icon)}File: {path.name}",
        f"{icon_for('path', show_icon)}Path: {path.resolve()}",
        f"{icon_for('size', show_icon)}Size: {stats.st_size} bytes {format_file_size(stats.st_size)}",
        f"{icon_for('created', show_icon)}Created: {time.ctime(stats.st_ctime)}",
        f"{icon_for('modified', show_icon)}Modified: {time.ctime(stats.st_mtime)}",
        f"{icon_for('mime', show_icon)}MIME Type: {data['mime_type']}",
        f"{icon_for('type', show_icon)}File Type: {data['file_type']}",
        f"{icon_for('permissions', show_icon)}Permissions: {data['perm_code']}",
    ]

    # Decode permission bits into human-readable format (e.g., rwx)
    metadata.extend(decode_permissions(data["perm_code"], show_icon))

    # Append hash values to metadata
    metadata.append(f"\n{icon_for('hashes', show_icon)}File Hashes:")
    for algo, value in data["hashes"].items():
        metadata.append(f"  {algo}: {value}")

    # Optionally query VirusTotal
    if data["vt_result"]:
        vt = data["vt_result"]
        if "error" in vt:
            metadata.append(f"\n{icon_for('virus_total', show_icon)} VirusTotal: {vt['error']}")
        else:
            threat_level = get_threat_color(vt.get("malicious", 0), vt.get("suspicious", 0), show_icon)
            metadata.append(f"\n{icon_for('virus_total', show_icon)} VirusTotal Scan: {threat_level}")
            metadata.append(f"  Malicious: {vt['malicious']}")
            metadata.append(f"  Suspicious: {vt['suspicious']}")
            metadata.append(f"  Harmless: {vt['harmless']}")
            metadata.append(f"  Detections:")
            for engine, category in vt["detections"].items():
                metadata.append(f"    {engine}: {category}")

    # Retrieve file owner (Unix only; not supported on Windows)
    if data["owner"] != "[Unavailable]":
        metadata.append(f"{icon_for('owner', show_icon)}Owner: {data['owner']}")

    # Attempt to extract embedded metadata from image files
    if data["image_info"]:
        metadata.append(f"\n{icon_for('image_meta', show_icon)}Embedded Metadata:")
        for key, value in data["image_info"].items():
            metadata.append(f"  {key}: {value}")
    else:
        # Handle non-image files or unreadable formats
        metadata.append(f"\n{icon_for('image_meta', show_icon)}No image metadata found.")

    # Append codec details for video files, when available
    video_info = data.get("video_info")
    if video_info:
        metadata.append(f"\n{icon_for('video_meta', show_icon)}Video Codec Information:")
        for key, value in video_info.items():
            metadata.append(f"  {key}: {value}")

    return metadata