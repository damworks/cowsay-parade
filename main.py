import sys

from PySide6.QtWidgets import QApplication

from gui import CowsayParadeApp


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CowsayParadeApp()
    window.show()
    sys.exit(app.exec())