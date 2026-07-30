import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from src.gui.main_window import MainWindow

app = QApplication(sys.argv)
if getattr(sys, "frozen", False):
    base_path = Path(sys.executable).resolve().parent
else:
    base_path = Path(__file__).resolve().parent

style_path = base_path / "resources" / "styles" / "dark_theme.qss"
if style_path.exists():
    with open(style_path, "r", encoding="utf-8") as f:
        app.setStyleSheet(f.read())
else:
    print(f"Theme file not found: {style_path}")
        
        
window = MainWindow()
window.show()


app.exec()

