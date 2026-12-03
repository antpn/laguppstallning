import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from gui.models.signals import DataEvents
from gui.service.database.database import get_db
from gui.views.main_window import MainWindow

BASE_DIR = Path(__file__).resolve().parent
ICON_FILE = BASE_DIR / "resources" / "icon.png"

def main():
    app = QApplication(sys.argv)
    app.setOrganizationName("Laguppstallning")
    app.setApplicationName("Laguppstallning")
    app.setApplicationDisplayName("Laguppställning")
    app.setWindowIcon(QIcon(str(ICON_FILE)))

    db = get_db()
    if db is None:
        sys.exit(0)

    events = DataEvents()
    window = MainWindow(db, events)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()