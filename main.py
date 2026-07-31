import sys
import resources.resources_rc
from PySide6.QtWidgets import QApplication
from src.gui.main_window import MainWindow
from PySide6.QtCore import QFile, QIODevice

app = QApplication(sys.argv)

style_file = QFile(":/styles/dark_theme.qss")

if style_file.open(QIODevice.ReadOnly | QIODevice.Text):
    app.setStyleSheet(bytes(style_file.readAll()).decode("utf-8"))
    style_file.close()
        
        
window = MainWindow()
window.show()


app.exec()

