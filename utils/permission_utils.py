from utils.icon_utils import icon_for

def decode_permissions(octal_str, show_icon):
    # Mapping of octal digits to human-readable permission descriptions

    perms = {
        '0': 'No access',
        '1': 'Execute only',
        '2': 'Write only',
        '3': 'Write + Execute',
        '4': 'Read only',
        '5': 'Read + Execute',
        '6': 'Read + Write',
        '7': 'Read + Write + Execute'
    }

    if len(octal_str) != 3 or not all(c in perms for c in octal_str):
        return ["Invalid permission format"]

    return [
        f"{icon_for('owner', show_icon)}Owner: {perms[octal_str[0]]}",
        f"{icon_for('group', show_icon)}Group: {perms[octal_str[1]]}",
        f"{icon_for('others', show_icon)}Others: {perms[octal_str[2]]}"
    ]
