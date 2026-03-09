import tkinter as tk
from tkinter import font
import itertools
import pygame
import random
import copy
import time

# ---------- Optional Music ----------
pygame.init()
pygame.mixer.init()

try:
    pygame.mixer.music.load("bgm.mp3")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)
except:
    pass


# ---------- Confetti Popup ----------
class ConfettiPopup(tk.Toplevel):

    def __init__(self, master, win=True):
        super().__init__(master)

        self.win = win
        self.title("Result")
        self.geometry("400x300")
        self.configure(bg="white")

        heading_font = font.Font(family="Helvetica", size=27, weight="bold")

        text = "🎉 You Win! 🎉" if win else "😞 You Lose! Try Again!"
        label = tk.Label(self, text=text, font=heading_font, bg="white")
        label.pack(pady=30)

        tk.Button(self, text="Close", command=self.destroy).pack()


# ---------- Main Game ----------
class FutoshikiApp:

    def __init__(self, main_window):

        self.main_window = main_window
        self.main_window.attributes('-fullscreen', True)

        self.level = 1
        self.difficulty = tk.StringVar(value="Easy")
        self.grid_size = tk.IntVar(value=5)

        self.show_homepage()

    # ---------- Home Page ----------
    def show_homepage(self):

        self.clear_screen()

        main_frame = tk.Frame(self.main_window, bg="#F5CFF3")
        main_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(
            main_frame,
            text="Futoshiki Puzzle",
            font=("Helvetica", 30, "bold"),
            bg="#F5CFF3"
        ).pack(pady=20)

        tk.Button(
            main_frame,
            text="Start Game",
            font=("Arial", 16),
            command=self.settings
        ).pack(pady=10)

        tk.Button(
            main_frame,
            text="Exit Game",
            font=("Arial", 16),
            command=self.main_window.destroy
        ).pack(pady=10)

    # ---------- Settings ----------
    def settings(self):

        self.clear_screen()

        frame = tk.Frame(self.main_window, bg="#F5CFF3")
        frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(
            frame,
            text="Select Difficulty",
            font=("Arial", 16),
            bg="#F5CFF3"
        ).grid(row=0, column=0)

        tk.OptionMenu(
            frame,
            self.difficulty,
            "Easy",
            "Medium",
            "Hard"
        ).grid(row=0, column=1)

        tk.Label(
            frame,
            text="Grid Size",
            font=("Arial", 16),
            bg="#F5CFF3"
        ).grid(row=1, column=0)

        tk.OptionMenu(
            frame,
            self.grid_size,
            *range(3, 8)
        ).grid(row=1, column=1)

        tk.Button(
            frame,
            text="Start Game",
            command=self.start_game
        ).grid(row=2, column=0, columnspan=2, pady=20)

    # ---------- Start Game ----------
    def start_game(self):

        self.clear_screen()

        self.setup_status()
        self.setup_grid()

        self.new_game()

    # ---------- Clear Screen ----------
    def clear_screen(self):

        for widget in self.main_window.winfo_children():
            widget.destroy()

    # ---------- Status Bar ----------
    def setup_status(self):

        self.status_bar = tk.Frame(self.main_window, bg="#F5CFF3")
        self.status_bar.pack(pady=10)

        self.level_label = tk.Label(
            self.status_bar,
            text=f"Level: {self.level}",
            font=("Arial", 14),
            bg="#F5CFF3"
        )
        self.level_label.pack(side=tk.LEFT, padx=10)

        self.timer_label = tk.Label(
            self.status_bar,
            text="Time: 00:00",
            font=("Arial", 14),
            bg="#F5CFF3"
        )
        self.timer_label.pack(side=tk.LEFT, padx=10)

        tk.Button(
            self.status_bar,
            text="Check",
            command=self.check_solution
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            self.status_bar,
            text="Exit",
            command=self.show_homepage
        ).pack(side=tk.RIGHT, padx=10)

    # ---------- Grid ----------
    def setup_grid(self):

        self.frame = tk.Frame(self.main_window, bg="#F5CFF3")
        self.frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    # ---------- Timer ----------
    def start_timer(self):

        self.start_time = time.time()
        self.timer_running = True
        self.update_timer()

    def update_timer(self):

        if self.timer_running:

            elapsed = int(time.time() - self.start_time)
            mins, secs = divmod(elapsed, 60)

            self.timer_label.config(
                text=f"Time: {mins:02d}:{secs:02d}"
            )

            self.main_window.after(1000, self.update_timer)

    # ---------- Grid Generator ----------
    def create_empty_grid(self):

        N = self.grid_size.get()
        return [[0 for _ in range(N)] for _ in range(N)]

    def is_valid(self, grid, row, col, num):

        N = self.grid_size.get()

        for i in range(N):

            if grid[row][i] == num:
                return False

            if grid[i][col] == num:
                return False

        return True

    def fill_grid(self, grid):

        N = self.grid_size.get()

        for r in range(N):

            for c in range(N):

                if grid[r][c] == 0:

                    nums = list(range(1, N+1))
                    random.shuffle(nums)

                    for num in nums:

                        if self.is_valid(grid, r, c, num):

                            grid[r][c] = num

                            if self.fill_grid(grid):
                                return True

                            grid[r][c] = 0

                    return False

        return True

    def remove_numbers(self, grid, count):

        N = self.grid_size.get()

        removed = 0

        while removed < count:

            r = random.randint(0, N-1)
            c = random.randint(0, N-1)

            if grid[r][c] != 0:

                grid[r][c] = 0
                removed += 1

    # ---------- Draw Grid ----------
    def draw_grid(self, puzzle):

        for widget in self.frame.winfo_children():
            widget.destroy()

        N = self.grid_size.get()

        self.entries = [[None]*N for _ in range(N)]

        for r in range(N):

            for c in range(N):

                entry = tk.Entry(
                    self.frame,
                    width=5,
                    font=("Arial", 18),
                    justify="center"
                )

                entry.grid(row=r, column=c, padx=4, pady=4)

                if puzzle[r][c] != 0:

                    entry.insert(0, str(puzzle[r][c]))
                    entry.config(state="disabled")

                self.entries[r][c] = entry

    # ---------- New Game ----------
    def new_game(self):

        N = self.grid_size.get()

        grid = self.create_empty_grid()

        self.fill_grid(grid)

        self.solution = copy.deepcopy(grid)

        self.remove_numbers(grid, N + 2)

        self.draw_grid(grid)

        self.level_label.config(text=f"Level: {self.level}")

        self.level += 1

        self.timer_running = False
        self.start_timer()

    # ---------- Check Solution ----------
    def check_solution(self):

        try:

            N = self.grid_size.get()

            for r in range(N):

                row = []

                for c in range(N):

                    val = self.entries[r][c].get()

                    if not val.isdigit():
                        raise ValueError

                    row.append(int(val))

                if len(set(row)) < N:
                    raise ValueError

            self.timer_running = False

            ConfettiPopup(self.main_window, win=True)

        except:

            ConfettiPopup(self.main_window, win=False)


# ---------- Run ----------
if __name__ == "__main__":

    root = tk.Tk()

    app = FutoshikiApp(root)

    root.mainloop()