from PySide6.QtCore import QObject
from PySide6.QtCore import Signal
from PySide6.QtCore import Slot
from PySide6.QtWidgets import QCheckBox


class FirmwareWorker(QObject):

    finished = Signal()
    success = Signal(str)
    error = Signal(str)
    log = Signal(str)
    progress = Signal(int)
    
    def __init__(self):
        super().__init__()
        
        self.operation = None
        self.args = ()
        
    def set_task(self, operation, *args):

        self.operation = operation
        self.args = args    
        
    @Slot()
    def run(self):

        try:
            success = self.operation(
                *self.args,
                callback=self.log.emit
            )

            if success:
                self.success.emit("Operation completed successfully.")
            else:
                self.error.emit("Operation failed.")

        except Exception as e:
            self.error.emit(str(e))

        finally:
            self.finished.emit()
        