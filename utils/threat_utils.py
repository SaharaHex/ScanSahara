from utils import icon_for

def get_threat_color(malicious, suspicious, show_icon):
    if malicious > 0:
        return f"{icon_for('high_risk', show_icon)}High Risk"
    elif suspicious > 0:
        return f"{icon_for('suspicious', show_icon)}Suspicious"
    else:
        return f"{icon_for('clean', show_icon)}Clean"
