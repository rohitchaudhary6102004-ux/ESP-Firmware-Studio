import os
import sys
import time
import shutil
import tempfile
import subprocess
from pathlib import Path
from esptool.bin_image import LoadFirmwareImage
from src.core.parser.flash_parser import FlashParser


class ESPToolManager:

    def __init__(self):
        self.chip = "esp32"
        self.process = None
        self.partitions = []

        if getattr(sys, "frozen", False):
            self.base_path = Path(sys.executable).resolve().parent
        else:
            self.base_path = Path(__file__).resolve().parents[3]

    def get_firmware_files(self):
        firmware_path = self.base_path / "tools" / "firmware" / self.chip

        if self.chip == "esp32":
            return {
                "bootloader": firmware_path / "a_0x1000.bin",
                "partition": firmware_path / "b_0x8000.bin",
                "boot_app0": firmware_path / "d_0xe000.bin"
            }

        elif self.chip == "esp32s3":
            return {
                "bootloader": firmware_path / "a_0x000.bin",
                "partition": firmware_path / "b_0x8000.bin"
            }
        else:
            raise ValueError(f"Unsupported chip: {self.chip}")    
        
    def run_command(self, command, callback=None, capture=False):
       
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        self.process = subprocess.Popen( command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,  creationflags=subprocess.CREATE_NO_WINDOW )
        output = []
        for line in self.process.stdout:
            if self.process is None:
                break
            line = line.strip()
            if capture:
                output.append(line)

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
        
        success = process.returncode == 0
        if self.process is process:
            self.process = None
        if capture:
            return success, "\n".join(output)    
        return success
    
    def analyze_device(self, port, baud, callback=None):
        backup_file = os.path.join(tempfile.gettempdir(), "esp_backup.bin")
        ESPTOOL = self.get_esptool_path()
        
        command = [
            ESPTOOL,
            "--port", port,
            "chip-id"
        ]
        
        success, output = self.run_command(command, callback, capture=True)
        if not success:
            return False
               
        if "ESP32-S3" in output:
            self.chip = "esp32s3"
        
        elif "ESP32-C3" in output:
            self.chip = "esp32c3"
        
        elif "ESP32-S2" in output:
            self.chip = "esp32s2"
        
        else:
            self.chip = "esp32"
            
        if callback:
            callback(f"Detected Chip : {self.chip.upper()}")     

        # Read Partition Table
        command = [
            ESPTOOL,
            "--chip", self.chip,
            "--port", port,
            "--baud", str(baud),
            "read-flash", "0x8000", "0x1000",
            backup_file
        ]

        if not self.run_command(command, callback):
            return False
        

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
        if not partitions:
            if callback:
                callback("Please analyze device first.")
            return False

        for p in partitions:

            if p["name"] not in selected_partitions:
                continue

            filename = f"{p["name"]}_{hex(p["offset"])}.bin"

            os.makedirs(output_file, exist_ok=True)
            
            
            time.sleep(5)
            
            import tempfile

            temp_dir = os.path.join(tempfile.gettempdir(), "ESPFirmwareStudio")
            os.makedirs(temp_dir, exist_ok=True)
            temp_path = os.path.join(temp_dir, f"{p['name']}_temp.bin")
            save_path = os.path.join(output_file, filename)
            callback(f"{p['name']} " f"{hex(p['offset'])} " f"{hex(p['size'])}")
            
            ESPTOOL = self.get_esptool_path()
            command = [
                ESPTOOL,
                "--chip", self.chip,
                "--port", port,
                "--baud", str(baud),
                "read-flash", hex(p["offset"]), hex(p["size"]),
                temp_path
            ]
            if callback:
                callback(f"Recovering {filename} "
                         f"({hex(p['offset'])} - {hex(p['size'])})")
            
            if not self.run_command(command, callback):
                return False
            
            try:
                if p["name"] in ["app0", "factory", "app1"]:
                    image = LoadFirmwareImage(self.chip, temp_path)
                    actual_size = image.data_length
                    if image.append_digest:
                        actual_size += 32
                with open(temp_path, "rb") as src:
                    with open(save_path, "wb") as dst:
                        dst.write(src.read(actual_size))  
                
            except Exception:
                shutil.copy(temp_path, save_path)    
            
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            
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
            "--chip", self.chip,
            "--port", port,
            "--baud", str(baud),
            "erase_flash"
        ]

        return self.run_command(command, callback)   
    
    def write_firmware(self, port, baud, firmware_file, callback=None):
        files = self.get_firmware_files()
        ESPTOOL = self.get_esptool_path()
        
        if self.chip == "esp32":

            command = [
                ESPTOOL,
                "--chip", self.chip,
                "--port", port,
                "--baud", str(baud),
                "--before", "default-reset",
                "--after", "hard-reset",
                "write-flash",
                "-z",
                "--flash-mode", "dio",
                "--flash-freq", "80m",
                "--flash-size", "4MB",
                "0x1000", str(files["bootloader"]),
                "0x8000", str(files["partition"]),
                "0xe000", str(files["boot_app0"]),
                "0x10000", str(firmware_file)
            ]

        elif self.chip == "esp32s3":

            command = [
                ESPTOOL,
                "--chip", self.chip,
                "--port", port,
                "--baud", str(baud),
                "--before", "default-reset",
                "--after", "hard-reset",
                "write-flash",
                "-z",
                "--flash-mode", "dio",
                "--flash-freq", "80m",
                "--flash-size", "4MB",
                "0x0000", str(files["bootloader"]),
                "0x8000", str(files["partition"]),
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

        return path
    
    
