# About and Disclaimer
from PyQt5.QtWidgets import QDialog, QLabel, QVBoxLayout, QPushButton
from PyQt5.QtGui import QPixmap, QCursor
from PyQt5.QtCore import Qt
from utils import resource_path

class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About ScanSahara")
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint) # Remove the ? Help Button
        self.setFixedWidth(400)

        layout = QVBoxLayout()

        # Logo
        self.logo = QLabel()
        image_path = resource_path("assets/app_icon.png")
        pixmap = QPixmap(image_path).scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.logo.setPixmap(pixmap)
        self.logo.setAlignment(Qt.AlignCenter)
        self.logo.setCursor(QCursor(Qt.PointingHandCursor))
        self.logo.mousePressEvent = self.show_large_logo
        self.logo.setToolTip("Click to view larger logo")
        self.logo.setStyleSheet("""
            QLabel {
                border: 1px solid transparent;
            }
            QLabel:hover {
                border: 1px solid #ad591f;
                background-color: #cf8e3f;
            }
        """)

        # Text
        text = QLabel(
            "<b>ScanSahara - File Metadata Viewer</b><br>"
            "Version 1.0.1 (Dec 2026)<br><br>"
            "Disclaimer <br>"
            "⚠️ This tool is intended for educational and informational purposes only.<br><br>"
            "The presence or absence of metadata, hashes, or VirusTotal results does not guarantee the safety of any file.<br><br>"
            "Always use trusted antivirus software and exercise caution when handling unknown or suspicious files.<br><br>"
            "Developed by <a href='https://saharahex.uk/' style='color: #cf8e3f; text-decoration: none;'><b>SaharaHex</b></a>"
        )
        text.setTextFormat(Qt.RichText)
        text.setOpenExternalLinks(True)
        text.setWordWrap(True)
        text.setAlignment(Qt.AlignLeft)

        # OK button
        ok_button = QPushButton("OK")
        ok_button.clicked.connect(self.accept)

        layout.addWidget(self.logo)
        layout.addWidget(text)
        layout.addWidget(ok_button)
        self.setLayout(layout)

    def show_large_logo(self, event=None):
        viewer = QDialog(self)
        viewer.setWindowTitle("ScanSahara Logo")
        viewer.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint) # Remove the ? Help Button
        layout = QVBoxLayout()

        label = QLabel()
        image_path = resource_path("assets/app_icon.png")
        pixmap = QPixmap(image_path).scaled(256, 256, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        label.setPixmap(pixmap)
        label.setAlignment(Qt.AlignCenter)

        layout.addWidget(label)
        viewer.setLayout(layout)
        viewer.exec_()