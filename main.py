import sys
from PyQt5.QtWidgets import QApplication
from ui.app_window import MetadataApp

def main():
    app = QApplication(sys.argv)
    window = MetadataApp()
    window.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
