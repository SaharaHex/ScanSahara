DARK_THEME = """
QWidget {
    background-color: #121212;
    color: #e0e0e0;
}
QLabel, QTextEdit, QLineEdit {
    color: #e0e0e0;
}
QPushButton {
    background-color: #333;
    color: #e0e0e0;
    border: 1px solid #555;
    padding: 6px;
}
QPushButton:hover {
    background-color: #444;
}
QTextEdit, QLineEdit {
    background-color: #1e1e1e;
    border: 1px solid #555;
}
"""

def apply_dark_mode(widget):
    widget.setStyleSheet(DARK_THEME)

def reset_theme(widget):
    widget.setStyleSheet("")
