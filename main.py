import sys
from PySide6.QtWidgets import QApplication

from database.connection import Database
from gui.views.main_window import MainWindow

db = Database("C:\\Users\\anton\\Documents\\laguppställning.sqlite")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow(db)
    window.show()
    sys.exit(app.exec())