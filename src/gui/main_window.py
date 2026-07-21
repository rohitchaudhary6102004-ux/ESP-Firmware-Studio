from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QWidget
from PySide6.QtWidgets import QComboBox
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QMainWindow
from PySide6.QtWidgets import QPushButton
from src.services.port_controller import PortController


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("ESP Firmware Studio V 1.0")
        self.resize(1200, 700)
        
        self.build_ui()
        
    def build_ui(self):
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.main_layout = QVBoxLayout()
        self.central_widget.setLayout(self.main_layout)

        self.port_label = QLabel("COM PORT")
        self.port_combo = QComboBox()
        self.refresh_button = QPushButton("Refresh Ports")
        
        self.main_layout.addWidget(self.port_label)
        self.main_layout.addWidget(self.port_combo)
        
        self.refresh_ports()
        
        
    
    def refresh_ports(self):
        
        
        self.port_combo.clear()
        self.ports = PortController.get_ports()
        self.port_combo.addItems(self.ports)
        
       
        self.main_layout.addWidget(self.refresh_button)
        self.refresh_button.clicked.connect(self.refresh_ports)
        
        if not self.ports:
            self.port_combo.addItem("No COM Port Found")