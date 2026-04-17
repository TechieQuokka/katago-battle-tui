import subprocess
import time
import os

class KataGoEngine:
    def __init__(self, katago_path, model_path, config_path):
        # KataGo 실행 명령어 구성
        cmd = [
            katago_path, "gtp",
            "-model", model_path,
            "-config", config_path
        ]
        
        # 프로세스 시작
        # stderr를 PIPE로 설정하여 초기 로딩 메시지를 확인할 수 있게 합니다.
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            bufsize=1
        )

        # 엔진이 준비될 때까지 기다림 (GTP ready 메시지 확인)
        while True:
            line = self.proc.stderr.readline()
            if "GTP ready" in line:
                break
            if not line and self.proc.poll() is not None:
                raise Exception("KataGo 엔진 시작 실패")

    def send_command(self, command):
        """GTP 명령어를 보내고 응답을 받습니다."""
        self.proc.stdin.write(command + "\n")
        self.proc.stdin.flush()
        
        response = ""
        while True:
            line = self.proc.stdout.readline()
            if line.strip() == "" and response: # GTP 응답은 결과 출력 후 빈 줄로 끝납니다.
                break
            if line.strip() != "":
                response += line
        return response.strip()

    def close(self):
        try:
            self.send_command("quit")
        finally:
            self.proc.terminate()

# --- 설정 정보 (현재 시스템 경로에 맞춤) ---
KATAGO_BIN = "/home/david/katago-temp/katago"
MODEL_FILE = "/home/david/.cache/huggingface/hub/models--Paolo626--KataGo/snapshots/e9a732905c0b0c7783f9cd0598b15489eb9bd0b6/katago-v1.14.1-opencl-windows-x64/kata1.bin.gz"
CONFIG_FILE = "/home/david/katago-temp/default_gtp.cfg"

def main():
    if not os.path.exists(KATAGO_BIN):
        print(f"오류: KataGo 실행 파일을 찾을 수 없습니다: {KATAGO_BIN}")
        return

    try:
        print("\n [실행] KataGo 엔진 로딩 중... (모델이 크므로 몇 초 걸릴 수 있습니다)")
        engine = KataGoEngine(KATAGO_BIN, MODEL_FILE, CONFIG_FILE)

        # 1. 엔진 정보 확인
        name = engine.send_command("name").replace("=", "").strip()
        version = engine.send_command("version").replace("=", "").strip()
        print(f" [엔진 정보] {name} (버전: {version})")

        # 2. 보드 초기화 및 규칙 설정
        engine.send_command("boardsize 19")
        engine.send_command("komi 6.5")
        engine.send_command("clear_board")
        print(" [설정 완료] 19x19 바둑판, 덤 6.5, 보드 초기화")

        # 3. 가상의 대국 진행 (흑이 화점에 두었을 때)
        black_move = "Q16"
        print(f" [대국 진행] 흑이 {black_move}에 두었습니다.")
        engine.send_command(f"play black {black_move}")

        # 4. KataGo(백)의 다음 수 계산
        print(" [계산 중] KataGo가 다음 수를 생각하고 있습니다...")
        start_time = time.time()
        raw_response = engine.send_command("genmove white")
        # 응답 형식 예: "= D4" -> "D4"만 추출
        white_move = raw_response.replace("=", "").strip()
        end_time = time.time()

        print(f" [결과] KataGo의 추천 수: {white_move}")
        print(f" [성능] 수읽기 소요 시간: {end_time - start_time:.2f}초")

        engine.close()
        print(" [종료] 엔진을 정상적으로 닫았습니다.\n")

    except Exception as e:
        print(f" 오류 발생: {e}")

if __name__ == "__main__":
    main()
