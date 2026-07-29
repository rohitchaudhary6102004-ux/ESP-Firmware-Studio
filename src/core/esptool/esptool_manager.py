import os
import sys
import time
import tempfile
import subprocess
from pathlib import Path
from src.core.parser.flash_parser import FlashParser


class ESPToolManager:

    def __init__(self):
        self.process = None
        self.partitions = []

        if getattr(sys, "frozen", False):
            self.base_path = Path(sys.executable).resolve().parent
        else:
            self.base_path = Path(__file__).resolve().parents[3]

        firmware_path = self.base_path / "tools" / "firmware"

        self.bootloader = firmware_path / "a_0x1000.bin"
        self.partitions_table = firmware_path / "b_0x8000.bin"
        self.boot_app0 = firmware_path / "d_0xe000.bin"
        
    def run_command(self, command, callback=None):
        time.sleep(0.3)
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        self.process = subprocess.Popen( command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,  creationflags=subprocess.CREATE_NO_WINDOW )
        for line in self.process.stdout:
            if self.process is None:
                break
            line = line.strip()

            if line and callback:
                callback(line)

        process = self.process
        if process is None:
            return False

        process.wait()
        try:
            process.stdout.close()
        except:
            pass    
        time.sleep(1)
        success = process.returncode == 0
        if self.process is process:
            self.process = None
        return success
    
    def analyze_device(self, port, baud, callback=None):

        backup_file = os.path.join(tempfile.gettempdir(), "esp_backup.bin")
        ESPTOOL = self.get_esptool_path()

        # Read Partition Table
        command = [
            ESPTOOL,
            "--chip", "esp32",
            "--port", port,
            "--baud", str(baud),
            "read-flash", "0x8000", "0x1000",
            backup_file
        ]

        if not self.run_command(command, callback):
            return False
        
        time.sleep(0.5)

        parser = FlashParser(backup_file)

        self.partitions = parser.load()

        if callback:
            callback("")
            callback("========== PARTITIONS ==========")

        for p in self.partitions:
            if callback:
                callback(
                    f"{p['name']} | Offset : {hex(p['offset'])} | Size : {hex(p['size'])}"
                )

        return True
    
    def recover_application(self, port, baud, output_file, selected_partitions, callback=None):
        partitions = self.partitions
        ESPTOOL = self.get_esptool_path()
        if not partitions:
            if callback:
                callback("Please analyze device first.")
            return False

        # Recover only NVS and APP0
        for p in partitions:

            if p["name"] not in selected_partitions:
                continue

            filename = f"{p["name"]}_{hex(p["offset"])}.bin"

            os.makedirs(output_file, exist_ok=True)
            save_path = os.path.join(output_file, filename)

            command = [
                ESPTOOL,
                "--chip", "esp32",
                "--port", port,
                "--baud", str(baud),
                "read-flash", hex(p["offset"]), hex(p["size"]),
                save_path
            ]

            if callback:
                callback(
                    f"Recovering {filename} "
                    f"({hex(p['offset'])} - {hex(p['size'])})"
                )

            if not self.run_command(command, callback):
                return False
            
            time.sleep(2)

        if callback:
            callback("Recovery completed successfully.")

        return True
    
    def cancel_operation(self):
        process = self.process
        if process is None:
            return
        
        try:
            process.terminate()
            process.wait(timeout=2)

        except Exception:
            process.kill()

        finally:
            if self.process is process:
                self.process = None
                    
    def erase_flash(self, port, baud, callback=None):
        ESPTOOL = self.get_esptool_path()

        command = [
            ESPTOOL,
            "--chip", "esp32",
            "--port", port,
            "--baud", str(baud),
            "erase_flash"
        ]

        return self.run_command(command, callback)   
    
    def write_firmware(self, port, baud, firmware_file, callback=None):
        ESPTOOL = self.get_esptool_path()
        
        command = [
            ESPTOOL,
            "--chip", "esp32",
            "--port", port,
            "--baud", str(baud),
            "--before", "default-reset",
            "--after", "hard-reset",
            "write-flash",
            "-z",
            "--flash-mode", "dio",
            "--flash-freq", "80m",
            "--flash-size", "4MB",
            "0x1000", str(self.bootloader),
            "0x8000", str(self.partitions_table),
            "0xe000", str(self.boot_app0),
            "0x10000", str(firmware_file)

        ]

        return self.run_command(command, callback)    

    def get_esptool_path(self):

        if getattr(sys, "frozen", False):
            base = os.path.dirname(sys.executable)
        else:
            base = os.path.abspath(
                os.path.join(
                    os.path.dirname(__file__),
                    "..", "..", ".."
                )
            )

        path = os.path.join(base, "tools", "esptool", "esptool.exe")

        print(path)
        print(os.path.exists(path))

        return path
    
    
