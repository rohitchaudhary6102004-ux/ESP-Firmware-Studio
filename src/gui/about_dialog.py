
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QDialog, QLabel, QPushButton, QVBoxLayout)
from PySide6.QtWidgets import QFrame

class AboutDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("About")
        self.setFixedSize(430, 520)

        self.build_ui()
        
    def build_ui(self):
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(25, 20, 25, 20)
        self.main_layout.setSpacing(12)
        
        self.setLayout(self.main_layout)    
        
        self.logo = QLabel()
        pixmap = QPixmap(":/icons/app.png")
        pixmap = pixmap.scaled(90, 90, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.logo.setPixmap(pixmap)
        self.logo.setAlignment(Qt.AlignCenter)

        self.main_layout.addWidget(self.logo)
        
        self.title = QLabel("ESP Firmware Studio V2.0")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet("""
                                        QLabel{
                                        font-size:20px;
                                        font-weight:bold;
                                        color:white;
                                    }
                                    """)
        self.main_layout.addWidget(self.title)
        
        self.tagline = QLabel("Professional ESP32 Firmware Utility")
        self.tagline.setAlignment(Qt.AlignCenter)
        self.tagline.setStyleSheet("""
        QLabel{
            color:#B0B0B0;
            font-size:11px;
        }
        """)

        self.main_layout.addWidget(self.tagline)
        
        self.description = QLabel(
            "ESP Firmware Studio is a professional desktop utility\n"
            "designed for reading, writing, recovering and analyzing\n"
            "ESP32 firmware images.\n\n"
            "It supports multiple ESP32 series chips and provides\n"
            "a simple, reliable and efficient firmware management\n"
            "experience for embedded developers.")

        self.description.setAlignment(Qt.AlignCenter)
        self.description.setWordWrap(True)

        self.description.setStyleSheet("""
        QLabel{
            color:#CFCFCF;
            font-size:11px;
        }
        """)

        self.main_layout.addWidget(self.description)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)

        self.main_layout.addWidget(line)
        
        self.author = QLabel(
            "Developed by\n\nRohit Chaudhary")
        self.author.setAlignment(Qt.AlignCenter)
        self.author.setStyleSheet("""
        QLabel{
            color:white;
            font-size:12px;
            font-weight:bold;
        }
        """)
        
        self.main_layout.addWidget(self.author)
        
        self.version = QLabel("Version : 2.0")
        self.version.setAlignment(Qt.AlignCenter)
        self.version.setStyleSheet("""
        QLabel{
            color:#B0B0B0;
            font-size:11px;
        }
        """)

        self.main_layout.addWidget(self.version)
        
        self.built_with = QLabel(
            "Built with\nPython • PySide6 • esptool")

        self.built_with.setAlignment(Qt.AlignCenter)

        self.built_with.setStyleSheet("""
        QLabel{
            color:#B0B0B0;
            font-size:11px;
        }
        """)

        self.main_layout.addWidget(self.built_with)
        
        self.copyright = QLabel(
            "© 2026 All Rights Reserved")
        self.copyright.setAlignment(Qt.AlignCenter)

        self.copyright.setStyleSheet("""
        QLabel{
            color:#808080;
            font-size:10px;
        }
        """)

        self.main_layout.addWidget(self.copyright)