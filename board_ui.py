from rich.panel import Panel
from rich.text import Text
from rich.layout import Layout
from rich.align import Align
from rich.box import ROUNDED

class GoBoardUI:
    def __init__(self, size=19):
        self.size = size
        self.board = [['.' for _ in range(size)] for _ in range(size)]
        self.history = []
        self.prisoners = {"black": 0, "white": 0}
        self.status_info = {"state": "READY", "turn": "BLACK", "final_result": None}

    def update_move(self, color, gtp_move):
        if gtp_move.upper() == "PASS":
            self.history.append(f"{color[:1].upper()}:PASS")
            return
        col_map = "ABCDEFGHJKLMNOPQRST"
        try:
            c_idx = col_map.find(gtp_move[0].upper())
            r_idx = self.size - int(gtp_move[1:])
            if 0 <= c_idx < self.size and 0 <= r_idx < self.size:
                self.board[r_idx][c_idx] = '●' if color.lower() == 'black' else '○'
                opponent = '○' if color.lower() == 'black' else '●'
                captured = self._check_captures(r_idx, c_idx, opponent)
                if captured > 0: self.prisoners[color.lower()] += captured
                self.history.append(f"{color[:1].upper()}:{gtp_move}")
        except: pass

    def _check_captures(self, r, c, opponent_color):
        captured_total = 0
        for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.size and 0 <= nc < self.size and self.board[nr][nc] == opponent_color:
                group, libs = self._get_group_info(nr, nc)
                if libs == 0:
                    for gr, gc in group:
                        self.board[gr][gc] = '.'
                        captured_total += 1
        return captured_total

    def _get_group_info(self, r, c):
        color, group, libs, stack = self.board[r][c], set(), set(), [(r, c)]
        while stack:
            cr, cc = stack.pop()
            if (cr, cc) in group: continue
            group.add((cr, cc))
            for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                nr, nc = cr + dr, cc + dc
                if 0 <= nr < self.size and 0 <= nc < self.size:
                    if self.board[nr][nc] == '.': libs.add((nr, nc))
                    elif self.board[nr][nc] == color: stack.append((nr, nc))
        return group, len(libs)

    def get_layout(self):
        layout = Layout()
        layout.split_row(Layout(name="board", ratio=2), Layout(name="info", ratio=1))
        
        # 보드 렌더링
        if self.status_info["state"] == "READY":
            content = Align.center(Text("\n\n\nKATAGO BATTLE\n\n[ Press ENTER to Start ]", style="bold yellow"), vertical="middle")
        elif self.status_info["state"] == "LOADING":
            content = Align.center(Text("\n\n\nLOADING ENGINE...", style="bold cyan"), vertical="middle")
        else:
            txt, labels = Text(), "   A B C D E F G H J K L M N O P Q R S T"
            txt.append(labels + "\n", style="bold cyan")
            for i, row in enumerate(self.board):
                txt.append(f"{self.size-i:2} ", style="bold cyan")
                for cell in row:
                    style = "bold white on black" if cell == '●' else "bold white" if cell == '○' else "dim green"
                    txt.append(cell + " ", style=style)
                txt.append(f"{self.size-i:2}\n", style="bold cyan")
            txt.append(labels, style="bold cyan")
            content = Align.center(txt, vertical="middle")
        
        layout["board"].update(Panel(content, title="[bold yellow] Match [/]", border_style="bright_blue", box=ROUNDED))

        # 정보 창
        info = Text(f"\n [ STATUS ]\n State: {self.status_info['state']}\n Moves: {len(self.history)}\n", style="white")
        info.append(f"\n [ PRISONERS ]\n B: {self.prisoners['black']} | W: {self.prisoners['white']}\n", style="bold cyan")
        
        if self.status_info["final_result"]:
            info.append(f"\n [ RESULT ]\n {self.status_info['final_result']}\n", style="bold yellow on red")
            info.append("\n [ Press ENTER to Exit ]", style="dim green")

        info.append("\n [ LOG ]\n", style="underline bold cyan")
        recent = self.history[-40:]
        for i in range(0, len(recent), 2):
            line = f" {recent[i]:10} " + (recent[i+1] if i+1 < len(recent) else "")
            info.append(f"{line}\n", style="dim")

        layout["info"].update(Panel(info, title="[bold]Game Info[/]", border_style="green", box=ROUNDED))
        return layout
