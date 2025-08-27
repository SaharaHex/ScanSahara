import time
from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QVBoxLayout, QFileDialog, QTextEdit, QMessageBox
)
from PyQt5.QtCore import Qt, QSettings
from PyQt5.QtGui import QDropEvent

from metadata_extractor import extract_metadata, format_metadata
from utils import export_metadata_batch
from ui.theme import apply_dark_mode, reset_theme

class MetadataApp(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("MDev", "MetadataViewer")  # Persistent settings
        self.init_ui()               # Set up UI components
        self.setAcceptDrops(True)    # Enable drag-and-drop support
        self.last_file_paths = []    # Track last selected/dropped files for export
        self.cached_metadata = {}    # Cached data without_icons for export to JSON
        self.last_virustotal_check = 0  # Timestamp of last check
        # Apply saved theme
        if self.settings.value("dark_mode", "false") == "true":
            apply_dark_mode(self)

    def init_ui(self):
        # Instruction label with dashed border for drag-and-drop
        self.label = QLabel('Select a file or drag one here', self)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("border: 2px dashed #aaa; padding: 20px;")

        # Button to open file dialog
        self.button = QPushButton('Choose File', self)
        self.button.clicked.connect(self.show_metadata)

        # Button to export metadata to JSON (initially disabled)
        self.export_button = QPushButton('Export to JSON', self)
        self.export_button.clicked.connect(self.handle_export_clicked)
        self.export_button.setEnabled(False)

        # Theme toggle button
        self.is_dark_mode = self.settings.value("dark_mode", "false") == "true"
        self.theme_button = QPushButton(
            "Switch to Light Mode" if self.is_dark_mode else "Switch to Dark Mode", self
        )
        self.theme_button.clicked.connect(self.toggle_dark_mode)

        # VirusTotal check button
        self.virustotal_button = QPushButton("Check file hash with VirusTotal", self)
        self.virustotal_button.clicked.connect(self.check_virustotal)
        self.virustotal_button.setEnabled(False)  # Enable after metadata is shown

        # Text area to display metadata output
        self.output = QTextEdit(self)
        self.output.setReadOnly(True)

        # Arrange widgets vertically
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.button)
        layout.addWidget(self.export_button)
        layout.addWidget(self.output)
        layout.addWidget(self.virustotal_button)
        layout.addWidget(self.theme_button)

        self.setLayout(layout)
        self.setWindowTitle('ScanSahara - File Metadata Viewer')
        self.resize(500, 400)

    def dragEnterEvent(self, event):
        # Highlight drop area when file is dragged over
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

            if self.settings.value("dark_mode", "false") == "true":
                self.label.setStyleSheet("border: 2px dashed #0078D7; background-color: #4c6476; padding: 20px;") # Grey
            else:
                self.label.setStyleSheet("border: 2px dashed #0078D7; background-color: #e6f2ff; padding: 20px;") # Blue
            self.label.setText("Drop the file here")

    def dragLeaveEvent(self, event):
        # Reset label when drag leaves the widget
        self.reset_label()

    def dropEvent(self, event: QDropEvent):
        # Handle dropped files
        urls = event.mimeData().urls()
        if urls:
            file_paths = [url.toLocalFile() for url in urls]
            if len(file_paths) > 5:
                self.output.setText("⚠️ Too many files dropped. Please select up to 5 files.")
            else:
                self.display_metadata(file_paths)
        self.reset_label()

    def reset_label(self):
        # Restore label to default appearance
        self.label.setStyleSheet("border: 2px dashed #aaa; padding: 20px;")
        self.label.setText("Select a file or drag one here")

    def show_metadata(self):
        # Open file dialog and display metadata for selected file
        file_path, _ = QFileDialog.getOpenFileName(self, 'Open File')
        if file_path:
            self.display_metadata([file_path])  # Wrap in list for consistency

    def display_metadata(self, file_paths):
        # Display metadata for one or more files
        self.last_file_paths = file_paths
        self.cached_metadata = {}  # Clear previous cache
        output_text = ""
        for path in file_paths:
            # Get metadata, run operation once
            raw_data = extract_metadata(path, check_virustotal=False)
            # Format twice: with and without icons
            with_icons = format_metadata(raw_data, show_icon=True)
            without_icons = format_metadata(raw_data, show_icon=False)

            output_text += (
                f"📄 {path}\n"
                + "-" * 60 + "\n"
                + "\n".join(with_icons) + "\n"
                + "=" * 56 + "\n\n"
            )
            self.cached_metadata[path] = without_icons  # Cache it

        self.output.setText(output_text)
        self.export_button.setEnabled(True)  # Enable export button after metadata is shown
        self.virustotal_button.setEnabled(True)
        count = min(len(self.last_file_paths), 4)
        self.virustotal_button.setText(f"Check file hash with VirusTotal (Last {count} Files)")

    def handle_export_clicked(self):
        # Export metadata for last viewed files to JSON
        if not self.last_file_paths:
            QMessageBox.warning(self, "No File", "Please view metadata first.")
            return

        output_dir = QFileDialog.getExistingDirectory(self, "Select Export Folder")
        if not output_dir:
            return

        result = export_metadata_batch(self.cached_metadata, output_dir) # Export cached data
        QMessageBox.information(self, "Exported", f"Metadata saved to:\n{result}")

    def toggle_dark_mode(self):
        # Switch to theme - dark mode
        current = self.settings.value("dark_mode", "false")
        new_value = "false" if current == "true" else "true"
        self.settings.setValue("dark_mode", new_value)

        if new_value == "true":
            apply_dark_mode(self)
            self.theme_button.setText("Switch to Light Mode")
        else:
            reset_theme(self) # Reset to default
            self.theme_button.setText("Switch to Dark Mode")

    def check_virustotal(self):
        # Check file hash with VirusTotal
        current_time = time.time()
        if current_time - self.last_virustotal_check < 60:
            QMessageBox.information(self, "Rate Limit", "Please wait at least 1 minute between VirusTotal checks.")
            return

        if not self.last_file_paths:
            QMessageBox.warning(self, "No File", "Please view metadata first.")
            return

        recent_files = self.last_file_paths[-4:] # Get up to the last 4 files (4 lookups / min)

        output_text = ""
        self.cached_metadata = {}  # Clear previous cache
        for path in recent_files:
            # Get metadata, run operation once
            raw_data = extract_metadata(path, check_virustotal=True)
            # Format twice: with and without icons
            with_icons = format_metadata(raw_data, show_icon=True)
            without_icons = format_metadata(raw_data, show_icon=False)

            output_text += (
                    f"🛡️ VirusTotal (hash) Check for:\n📄 {path}\n"
                    + "-" * 60 + "\n"
                    + "\n".join(with_icons) + "\n"
                    + "=" * 56 + "\n\n"
            )
            self.cached_metadata[path] = without_icons  # Cache it

        self.output.setText(output_text)
        self.last_virustotal_check = current_time  # Update timestamp
