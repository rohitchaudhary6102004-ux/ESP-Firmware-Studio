import subprocess

class ESPToolManager:

    def __init__(self):
        pass
    
    def run_command(self, command):

        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )

        return result
    
    def detect_chip(self, port):

        command = [
            "python",
            "-m",
            "esptool",
            "--chip",
            "esp32",
            "--port",
            port,
            "chip_id"
        ]

        return self.run_command(command)
    
    
