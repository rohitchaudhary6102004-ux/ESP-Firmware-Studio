from datetime import datetime
from PySide6.QtGui import QIcon
from PySide6.QtGui import QPixmap
from PySide6.QtCore import QSize
from PySide6.QtGui import QAction
from PySide6.QtCore import QThread
from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QWidget
from PySide6.QtWidgets import QComboBox
from PySide6.QtWidgets import QCheckBox
from PySide6.QtWidgets import QLineEdit
from PySide6.QtWidgets import QTextEdit
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QHBoxLayout
from PySide6.QtWidgets import QMainWindow
from PySide6.QtWidgets import QPushButton
from PySide6.QtWidgets import QFileDialog
from src.gui.about_dialog import AboutDialog
from src.services.device_manager import DeviceManager
from src.workers.firmware_worker import FirmwareWorker
from src.core.esptool.esptool_manager import ESPToolManager


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        
        self.device_manager = DeviceManager()
        self.esptool = ESPToolManager()

        self.resize(500, 900)
        self.setWindowTitle("ESP Firmware Studio V 2.0")
        self.setWindowIcon(QIcon(":/icons/app.ico"))
        
        self.build_ui()
        self.about_action.triggered.connect(self.show_about)
        self.operation_running = False
        
        self.partition_boxes = []
    
    def show_about(self):
        dialog = AboutDialog(self)
        dialog.exec()
            
    def build_ui(self):
        self.menu_bar = self.menuBar()
        
        self.file_menu = self.menu_bar.addMenu("File")
        self.about_menu = self.menu_bar.addMenu("About")
                
        self.about_action = QAction("About ESP Firmware Studio", self)
        self.about_menu.addAction(self.about_action)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.main_layout = QVBoxLayout()
        self.central_widget.setLayout(self.main_layout)
        
        # COM PORT
        
        self.port_label = QLabel("COM PORT")
        self.port_combo = QComboBox()
        self.port_combo.setFixedWidth(180)
        
        # BAUD RATE
        
        self.baud_label = QLabel("BAUD RATE")
        self.baud_combo = QComboBox()
        self.baud_combo.setFixedWidth(180)
        
        self.baud_combo.addItems(["9600", "19200", "57600", "115200", "230400", "460800", "921600", "1500000", "2000000"])
        
        self.baud_combo.setCurrentText("115200")
        
        # REFRESH BUTTON
        
        self.refresh_button = QPushButton("Refresh Ports")
        
        # COM + BAUD LAYOUT
        
        port_layout = QVBoxLayout()
        port_layout.addWidget(self.port_label)
        port_layout.addWidget(self.port_combo)
        
        baud_layout = QVBoxLayout()
        baud_layout.addWidget(self.baud_label)
        baud_layout.addWidget(self.baud_combo)
        
        row_layout = QHBoxLayout()
        row_layout.addLayout(port_layout)
        row_layout.addSpacing(20)
        row_layout.addLayout(baud_layout)
        
        self.file_label = QLabel("Firmware File")

        self.file_path = QLineEdit()
        self.file_path.setReadOnly(True)
        self.file_path.setPlaceholderText("No firmware selected...")

        self.browse_button = QPushButton("Browse Firmware")
        
        self.operations_label = QLabel("Firmware Operations")

        self.partition_layout = QHBoxLayout()

        self.write_button = QPushButton("Write Firmware")
        self.read_button = QPushButton("Recover Flash")
        self.analyze_button = QPushButton("Analyze Device")
        self.erase_button = QPushButton("Erase Flash")
        
        self.log_label = QLabel("Operation Log")
        
        self.log_action_button = QPushButton("Clear Log")

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)

        self.log_box.append("Ready...")
                
        self.refresh_button.setIcon(QIcon("resources/icons/refresh.svg"))
        self.refresh_button.setIconSize(QSize(20,20))         
        self.write_button.setIcon(QIcon("resources/icons/upload.svg"))
        self.write_button.setIconSize(QSize(20,20))         
        self.read_button.setIcon(QIcon("resources/icons/download.svg"))
        self.read_button.setIconSize(QSize(20,20))         
        self.analyze_button.setIcon(QIcon("resources/icons/search.svg"))
        self.analyze_button.setIconSize(QSize(20,20))         
        self.erase_button.setIcon(QIcon("resources/icons/erase.svg"))
        self.erase_button.setIconSize(QSize(20,20))         
        self.browse_button.setIcon(QIcon("resources/icons/folder.svg"))
        self.browse_button.setIconSize(QSize(20,20))         
        self.log_action_button.setIcon(QIcon("resources/icons/clear.svg"))
        self.log_action_button.setIconSize(QSize(20,20))       
        # self.port_combo.itemIcon(QIcon("resources/icons/comport.svg"))
        # self.port_combo.itemIconSize(QSize(20,20))       
        
           
                
        self.main_layout.addWidget(self.refresh_button)
        self.main_layout.addLayout(row_layout)
        self.main_layout.addWidget(self.file_label)
        self.main_layout.addWidget(self.file_path)
        self.main_layout.addWidget(self.browse_button)
        self.main_layout.addWidget(self.operations_label)

        self.main_layout.addWidget(self.write_button)
        self.main_layout.addWidget(self.read_button)
        self.main_layout.addWidget(self.analyze_button)
        self.main_layout.addWidget(self.erase_button)

        self.main_layout.addLayout(self.partition_layout)
        
        self.main_layout.addWidget(self.log_label)
        self.main_layout.addWidget(self.log_box)
        
        self.main_layout.addWidget(self.log_action_button)
        
        self.refresh_button.clicked.connect(self.refresh_ports)
        self.analyze_button.clicked.connect(self.analyze_device)
        self.browse_button.clicked.connect(self.browse_firmware)
        self.read_button.clicked.connect(self.recover_bin)
        self.log_action_button.clicked.connect(self.log_action)
        self.erase_button.clicked.connect(self.erase_flash)
        self.write_button.clicked.connect(self.write_firmware)
        
        self.write_button.setObjectName("writeButton")
        self.read_button.setObjectName("recoverButton")
        self.analyze_button.setObjectName("analyzeButton")
        self.erase_button.setObjectName("eraseButton")
        self.browse_button.setObjectName("browseButton")
        self.refresh_button.setObjectName("refreshButton")
        self.log_action_button.setObjectName("clearButton")
        
        self.refresh_ports()
    
    def refresh_ports(self):
        self.port_combo.clear()
        self.ports = self.device_manager.get_ports()
        if self.ports:
            self.port_combo.addItems(self.ports)

        else:
            self.port_combo.addItem("No COM Port Found")
            
    def analyze_device(self):
        port = self.port_combo.currentText()
        baud = int(self.baud_combo.currentText())
        self.add_log("Analyzing Device...")
        self.thread = QThread()
        self.worker = FirmwareWorker()
        self.worker.moveToThread(self.thread)
        self.worker.set_task( self.esptool.analyze_device, port, baud )
        self.thread.started.connect(self.worker.run)
        self.worker.log.connect(self.add_log)
        self.worker.success.connect(self.add_log)
        self.worker.error.connect(self.add_log)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.worker.finished.connect(self.operation_finished)
        self.worker.finished.connect(self.update_partition_checkboxes)
        
        self.operation_running = True
        self.log_action_button.setText("Cancel Operation")
        self.set_ui_busy(True)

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
        selected_partitions = []
        for box in self.partition_boxes:
            if box.isChecked():
                selected_partitions.append(box.text())
        folder = QFileDialog.getExistingDirectory( self, "Select Recovery Folder" )
        if not folder:
            return
           
        port = self.port_combo.currentText()
        baud = int(self.baud_combo.currentText())
        self.add_log("Recovering application...")
        
        self.thread = QThread()
        self.worker = FirmwareWorker()
        self.worker.moveToThread(self.thread)
        self.worker.set_task( self.esptool.recover_application, port, baud, folder, selected_partitions)
        self.thread.started.connect(self.worker.run)
        self.worker.success.connect(self.add_log)
        self.worker.error.connect(self.add_log)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.worker.finished.connect(self.operation_finished)
        
        self.operation_running = True
        self.log_action_button.setText("Cancel Operation")
        self.set_ui_busy(True)
        
        self.thread.start()
        
        self.worker.log.connect(self.add_log)
        
    def device_detected(self, partition):
        if partition is None:
            self.add_log("Partition not found.")
            return

        self.device.app_offset = partition["offset"]
        self.device.app_size = partition["size"]

        self.add_log(f"Application Offset : {hex(self.device.app_offset)}")
        self.add_log(f"Application Size   : {hex(self.device.app_size)}")        
            
    def log_action(self):
        if self.operation_running:
            self.cancel_operation()

        else:
            self.log_box.clear()
            self.add_log("Ready...")        
                        
    def operation_finished(self):
        self.operation_running = False
        self.log_action_button.setText("Clear Log") 
        self.set_ui_busy(False)   
        
    def cancel_operation(self):
        self.add_log("Cancelling operation...")
        self.esptool.cancel_operation()    
        
    def erase_flash(self):
        port = self.port_combo.currentText()
        baud = int(self.baud_combo.currentText())

        self.add_log("Erasing flash...")

        self.thread = QThread()
        self.worker = FirmwareWorker()
        self.worker.moveToThread(self.thread)
        self.worker.set_task(self.esptool.erase_flash, port, baud)
        self.thread.started.connect(self.worker.run)
        self.worker.log.connect(self.add_log)
        self.worker.success.connect(self.add_log)
        self.worker.error.connect(self.add_log)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.worker.finished.connect(self.operation_finished)
        
        self.operation_running = True
        self.log_action_button.setText("Cancel Operation")
        self.set_ui_busy(True)

        self.thread.start()   
        
    def write_firmware(self):
        firmware = self.file_path.text().strip()
        if not firmware:
            self.add_log("Please select a firmware file.")
            return

        port = self.port_combo.currentText()
        baud = int(self.baud_combo.currentText())

        self.add_log("Writing firmware...")

        self.thread = QThread()
        self.worker = FirmwareWorker()
        self.worker.moveToThread(self.thread)
        self.worker.set_task(self.esptool.write_firmware, port, baud, firmware)
        self.thread.started.connect(self.worker.run)
        self.worker.log.connect(self.add_log)
        self.worker.success.connect(self.add_log)
        self.worker.error.connect(self.add_log)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.worker.finished.connect(self.operation_finished)

        self.operation_running = True
        self.log_action_button.setText("Cancel Operation")
        self.set_ui_busy(True)

        self.thread.start()    
        
    def update_partition_checkboxes(self):
        while self.partition_layout.count():
            item = self.partition_layout.takeAt(0)
            
            if item.widget():
                item.widget().deleteLater()
                
        self.partition_boxes = []        
        
        for partition in self.esptool.partitions:
            checkbox = QCheckBox(partition["name"])
            checkbox.setChecked(partition["name"] in ("nvs", "app0"))
            # checkbox.setProperty("partition", partition)
            self.partition_boxes.append(checkbox)
            self.partition_layout.addWidget(checkbox)                
    
    def set_ui_busy(self, busy: bool):

        controls = [
            self.refresh_button,
            self.port_combo,
            self.baud_combo,
            self.browse_button,
            self.file_path,
            self.write_button,
            self.read_button,
            self.analyze_button,
            self.erase_button,
        ]

        for widget in controls:
            widget.setEnabled(not busy)                    
                        
                    