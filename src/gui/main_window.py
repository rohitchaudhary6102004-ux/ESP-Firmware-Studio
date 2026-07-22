from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QWidget
from PySide6.QtWidgets import QComboBox
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QHBoxLayout
from PySide6.QtWidgets import QMainWindow
from PySide6.QtWidgets import QPushButton
from PySide6.QtWidgets import QProgressBar
from PySide6.QtWidgets import QTextEdit
from PySide6.QtWidgets import QLineEdit
from PySide6.QtWidgets import QFileDialog
from PySide6.QtCore import QThread
from datetime import datetime
from src.services.device_manager import DeviceManager
from src.core.esptool.esptool_manager import ESPToolManager
from src.workers.firmware_worker import FirmwareWorker


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        
        self.device_manager = DeviceManager()
        self.esptool = ESPToolManager()

        self.setWindowTitle("ESP Firmware Studio V 1.0")
        self.resize(500, 900)
        
        self.build_ui()
        
    def build_ui(self):
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        
        self.main_layout = QVBoxLayout()
        self.central_widget.setLayout(self.main_layout)

        self.port_label = QLabel("COM PORT")
        self.port_combo = QComboBox()
        self.refresh_button = QPushButton("Refresh Ports")
        
        self.file_label = QLabel("Firmware File")

        self.file_path = QLineEdit()
        self.file_path.setReadOnly(True)
        self.file_path.setPlaceholderText("No firmware selected...")

        self.browse_button = QPushButton("Browse Firmware")
        
        self.operations_label = QLabel("Firmware Operations")

        self.write_button = QPushButton("Write Firmware")
        self.read_button = QPushButton("Read Flash")
        self.detect_button = QPushButton("Detect Chip")
        self.erase_button = QPushButton("Erase Flash")
        
        self.progress_label = QLabel("Progress")

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        
        self.log_label = QLabel("Operation Log")

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)

        self.log_box.append("Ready...")
                
        self.main_layout.addWidget(self.refresh_button)
        self.main_layout.addWidget(self.port_label)
        self.main_layout.addWidget(self.port_combo)
        self.main_layout.addWidget(self.file_label)
        self.main_layout.addWidget(self.file_path)
        self.main_layout.addWidget(self.browse_button)

        self.main_layout.addWidget(self.operations_label)
        self.main_layout.addWidget(self.write_button)
        self.main_layout.addWidget(self.read_button)
        self.main_layout.addWidget(self.detect_button)
        self.main_layout.addWidget(self.erase_button)

        self.main_layout.addWidget(self.progress_label)
        self.main_layout.addWidget(self.progress_bar)

        self.main_layout.addWidget(self.log_label)
        self.main_layout.addWidget(self.log_box)
        
        self.refresh_button.clicked.connect(self.refresh_ports)
        self.detect_button.clicked.connect(self.detect_chip)
        self.browse_button.clicked.connect(self.browse_firmware)
        self.read_button.clicked.connect(self.recover_bin)
        
        self.refresh_ports()
    
    def refresh_ports(self):

        self.port_combo.clear()
        self.ports = self.device_manager.get_ports()
         
        if self.ports:
            self.port_combo.addItems(self.ports)

        else:
            self.port_combo.addItem("No COM Port Found")
            
    def detect_chip(self):

        port = self.port_combo.currentText()
        self.add_log("Detecting chip...")
        self.thread = QThread()
        self.worker = FirmwareWorker()
        self.worker.moveToThread(self.thread)
        self.worker.set_task( self.esptool.detect_chip, port )
        self.thread.started.connect(self.worker.run)
        self.worker.log.connect(self.add_log)
        self.worker.success.connect(self.add_log)
        self.worker.error.connect(self.add_log)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start() 
        
    def browse_firmware(self):

        file_path, _ = QFileDialog.getOpenFileName(self, "Select Firmware", "", "Binary Files (*.bin)")

        if file_path:
            self.file_path.setText(file_path)
            self.add_log(f"Firmware Selected : {file_path}")  
            
    def add_log(self, message):

        current_time = datetime.now().strftime("%H:%M:%S")
        self.log_box.append(f"[{current_time}] {message}") 
        
    def recover_bin(self):

        file_path, _ = QFileDialog.getSaveFileName( self, "Save Firmware", "recovered_bin.bin", "Binary Files (*.bin)" )

        if not file_path:
            return   
        
        port = self.port_combo.currentText()
        self.add_log("Recovering application...")
        
        self.thread = QThread()
        self.worker = FirmwareWorker()
        self.worker.moveToThread(self.thread)
        self.worker.set_task( self.esptool.recover_application, port, file_path)
        self.thread.started.connect(self.worker.run)
        self.worker.success.connect(self.add_log)
        self.worker.error.connect(self.add_log)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        
        self.thread.start()
        
        self.worker.log.connect(self.add_log)
        
            
            
            
                    
                    