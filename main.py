import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtWidgets import QMainWindow
from PySide6.QtWidgets import QWidget
from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QComboBox
from PySide6.QtWidgets import QVBoxLayout


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("ESP Firmware Studio V 1.0")
        self.resize(1200, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        self.main_layout = QVBoxLayout()
        central_widget.setLayout(self.main_layout)

        port_label = QLabel("COM PORT")
        port_combo = QComboBox()
        port_combo.addItems(["COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7"])
        
        self.main_layout.addWidget(port_label)
        self.main_layout.addWidget(port_combo)
        
app = QApplication(sys.argv)

window = MainWindow()

window.show()

app.exec()