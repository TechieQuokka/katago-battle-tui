import subprocess
import threading

class KataGoEngine:
    def __init__(self, katago_path, model_path, config_path):
        cmd = [katago_path, "gtp", "-model", model_path, "-config", config_path]
        self.proc = subprocess.Popen(
            cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            universal_newlines=True, bufsize=1
        )
        while True:
            line = self.proc.stderr.readline()
            if "GTP ready" in line: break
            if not line and self.proc.poll() is not None: raise Exception("Engine Start Failed")
        threading.Thread(target=self._drain_stderr, daemon=True).start()

    def _drain_stderr(self):
        while self.proc and self.proc.poll() is None:
            self.proc.stderr.readline()

    def send_command(self, command):
        self.proc.stdin.write(command + "\n")
        self.proc.stdin.flush()
        response = ""
        while True:
            line = self.proc.stdout.readline()
            if not line: break
            if line.strip() == "" and response: break
            if line.strip() != "": response += line
        return response[1:].strip() if response.startswith("=") else response.strip()

    def close(self):
        try:
            self.proc.stdin.write("quit\n")
            self.proc.stdin.flush()
        except: pass
        finally:
            self.proc.terminate()
