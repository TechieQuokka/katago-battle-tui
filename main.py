from manager import GameManager

# --- 환경 설정 ---
KATAGO_BIN = "/home/david/katago-temp/katago"
MODEL_FILE = "/home/david/.cache/huggingface/hub/models--Paolo626--KataGo/snapshots/e9a732905c0b0c7783f9cd0598b15489eb9bd0b6/katago-v1.14.1-opencl-windows-x64/kata1.bin.gz"
CONFIG_FILE = "/home/david/katago-temp/default_gtp.cfg"

def main():
    try:
        game = GameManager(KATAGO_BIN, MODEL_FILE, CONFIG_FILE)
        # 400수까지 허용하여 대국이 완전히 끝나도록 설정
        game.run_game(max_moves=400)
    except KeyboardInterrupt:
        print("\n사용자에 의해 대국이 중단되었습니다.")
    except Exception as e:
        print(f"\n오류 발생: {e}")

if __name__ == "__main__":
    main()
