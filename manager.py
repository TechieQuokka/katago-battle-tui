import time
from rich.live import Live
from rich.console import Console
from engine import KataGoEngine
from board_ui import GoBoardUI

class GameManager:
    def __init__(self, katago_path, model_path, config_path):
        self.katago_path, self.model_path, self.config_path = katago_path, model_path, config_path
        self.ui, self.console, self.current_turn = GoBoardUI(), Console(), "black"

    def run_game(self, max_moves=500):
        self.ui.status_info["state"] = "READY"
        self.console.clear()
        self.console.print(self.ui.get_layout())
        self.console.print("\n [!] Press ENTER to Start...", style="bold green", justify="center")
        input() 

        self.ui.status_info["state"] = "LOADING"
        with Live(self.ui.get_layout(), screen=True, refresh_per_second=10) as live:
            try:
                self.engine = KataGoEngine(self.katago_path, self.model_path, self.config_path)
                self.engine.send_command("boardsize 19")
                self.engine.send_command("komi 6.5")
                self.engine.send_command("clear_board")
                
                self.ui.status_info["state"] = "RUNNING"
                last_pass, final_msg = False, ""

                for _ in range(max_moves):
                    move = self.engine.send_command(f"genmove {self.current_turn}").strip()
                    
                    if move.upper() == "RESIGN":
                        final_msg = f"Winner: {'WHITE' if self.current_turn == 'black' else 'BLACK'} (Resign)"
                        break
                    elif move.upper() == "PASS":
                        if last_pass:
                            score = self.engine.send_command("final_score")
                            final_msg = f"Result: {score}"
                            break
                        last_pass = True
                    else:
                        last_pass = False

                    self.ui.update_move(self.current_turn, move)
                    live.update(self.ui.get_layout())
                    self.current_turn = "white" if self.current_turn == "black" else "black"
                    time.sleep(0.01)

                if not final_msg: final_msg = "Match Ended (Max Moves)"
                self.ui.status_info["state"] = "FINISHED"
                self.ui.status_info["final_result"] = final_msg
                live.update(self.ui.get_layout())
                while True: time.sleep(1)
            except KeyboardInterrupt: pass
            finally:
                if hasattr(self, 'engine'): self.engine.close()

        self.console.clear()
        self.console.print(self.ui.get_layout())
        input()
