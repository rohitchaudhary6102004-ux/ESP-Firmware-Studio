import subprocess
import sys
import tempfile
import os
from pathlib import Path
from esptool.bin_image import LoadFirmwareImage

class ESPToolManager:

    def __init__(self):
        self.process = None
        
        self.base_path = Path(__file__).resolve().parents[3]

        self.resources_path = self.base_path / "resources" / "esp32"

        self.bootloader = self.resources_path / "a_0x1000.bin"
        self.partitions = self.resources_path / "b_0x8000.bin"
        self.boot_app0 = self.resources_path / "d_0xe000.bin"
        
    def run_command(self, command, callback=None):

        self.process = subprocess.Popen( command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1 )
        
        for line in self.process.stdout:
            if self.process is None:
                break
            line = line.strip()

            if not line:
                continue

            if callback:
                callback(line)

        process = self.process
        if process is None:
            return False

        process.wait()
        success = process.returncode == 0
        if self.process is process:
            self.process = None
        return success
    
    def detect_chip(self, port, baud, callback=None):

        command = [ sys.executable, "-m", "esptool", "--chip", "esp32", "--port", port, "--baud", str(baud), "chip-id" ]
        return self.run_command(command, callback)
    
    def recover_application(self, port, baud, output_file, callback=None):
        temp_file = os.path.join(tempfile.gettempdir(), "esp_temp.bin")

        # Stage 1 : Read temporary 2MB
        command = [
            sys.executable,
            "-m",
            "esptool",
            "--chip",
            "esp32",
            "--port",
            port,
            "--baud",
            str(baud),
            "read-flash",
            "0x10000",
            "0x200000",
            temp_file
        ]

        if not self.run_command(command, callback):
            return False

        # Detect actual firmware size
        try:
            
            image_size = self.get_image_size(temp_file)
            callback(f"Calculated Size : {image_size}")
            callback(f"Hex : {hex(image_size)}")
            
        except Exception as e:
            if callback:
                callback(f"Image Parse Error : {e}") 
            
            if os.path.exists(temp_file):
                os.remove(temp_file)       

        if callback:
            callback(f"Detected Firmware Size : {image_size} bytes")
        import shutil

        shutil.copy(temp_file, output_file)
        os.remove(temp_file)

        callback("Temporary firmware copied (2MB test).")

        return True

        # os.remove(temp_file)

        # Stage 2 : Recover only required bytes
        # command = [
        #     sys.executable,
        #     "-m",
        #     "esptool",
        #     "--chip",
        #     "esp32",
        #     "--port",
        #     port,
        #     "--baud",
        #     str(baud),
        #     "read-flash",
        #     "0x10000",
        #     hex(image_size),
        #     output_file
        # ]

        # return self.run_command(command, callback)
    
    def get_image_size(self, firmware_file):
        img = LoadFirmwareImage("esp32", firmware_file)

        size = 24  # Image Header

        for segment in img.segments:
            size += 8                  # Segment Header
            size += len(segment.data)  # Segment Data

        size += 1  # Checksum

        if getattr(img, "append_digest", False):
            size += 32  # SHA256 Digest

        return size
    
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

        command = [
            sys.executable,
            "-m",
            "esptool",
            "--chip", "esp32",
            "--port", port,
            "--baud", str(baud),
            "erase_flash"
        ]

        return self.run_command(command, callback)   
    
    def write_firmware(self, port, baud, firmware_file, callback=None):

        command = [

            sys.executable,
            "-m",
            "esptool",
            "--chip", "esp32",
            "--port", port,
            "--baud", str(baud),
            "--before", "default_reset",
            "--after", "hard_reset",
            "write-flash",
            "-z",
            "--flash-mode", "dio",
            "--flash-freq", "80m",
            "--flash-size", "4MB",
            "0x1000", str(self.bootloader),
            "0x8000", str(self.partitions),
            "0xe000", str(self.boot_app0),
            "0x10000", str(firmware_file)

        ]

        return self.run_command(command, callback)             

    
    
