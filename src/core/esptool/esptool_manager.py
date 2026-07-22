import subprocess
import sys

class ESPToolManager:

    def __init__(self):
        pass
    
    def run_command(self, command, callback=None):

        process = subprocess.Popen( command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1 )
        
        for line in process.stdout:
            line = line.strip()

            if not line:
                continue

            if callback:
                callback(line)

        process.wait()
        return process.returncode == 0
    
    def detect_chip(self, port, callback=None):

        command = [ sys.executable, "-m", "esptool", "--chip", "esp32", "--port", port, "chip-id" ]
        return self.run_command(command, callback)
    
    def recover_application(self, port, output_file, callback=None):

        command = [ sys.executable, "-m", "esptool", "--chip", "esp32", "--port", port, "read-flash", "0x10000", "0x200000", output_file ]
        return self.run_command(command, callback)
    
        
    
    
    
