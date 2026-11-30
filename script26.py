import tkinter as tk
import math
import random


class HexLifeAutomaton:
    def __init__(self, root):
        self.root = root
        self.root.title("Гексагональный клеточный автомат (B3-4 / S2-4)")
        self.root.configure(bg="#111622")

        self.rows = 24
        self.cols = 32
        self.hex_r = 14
        self.running = False
        self.generation = 0
        self.grid = [[0] * self.cols for _ in range(self.rows)]

        self.build_ui()
        self.draw_grid()
        self.loop()

    def build_ui(self):
        top = tk.Frame(self.root, bg="#1b2234")
        top.pack(fill=tk.X, padx=6, pady=4)

        self.btn_run = tk.Button(
            top, text="▶ Старт", bg="#2ecc71", fg="black",
            font=("Arial", 10, "bold"), command=self.toggle_run
        )
        self.btn_run.pack(side=tk.LEFT, padx=4, pady=4)

        tk.Button(
            top, text="⏭ 1 шаг", bg="#34495e", fg="white",
            command=self.step_generation
        ).pack(side=tk.LEFT, padx=4)

        tk.Button(
            top, text="🎲 Случайный мир", bg="#2980b9", fg="white",
            command=self.randomize_and_draw
        ).pack(side=tk.LEFT, padx=4)

        tk.Button(
            top, text="🧹 Очистить", bg="#7f2323", fg="white",
            command=self.clear_grid
        ).pack(side=tk.LEFT, padx=4)

        self.info_lbl = tk.Label(
            top, text="Поколение: 0 | Правило: B3-4 / S2-4",
            fg="#00f0ff", bg="#1b2234", font=("Consolas", 10)
        )
        self.info_lbl.pack(side=tk.RIGHT, padx=8)

        w = int(self.cols * self.hex_r * math.sqrt(3) + 40)
        h = int(self.rows * self.hex_r * 1.5 + 40)
        self.canvas = tk.Canvas(self.root, width=w, height=h, bg="#0b0f17", highlightthickness=0)
        self.canvas.pack(padx=6, pady=6)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)

    def hex_center(self, r, c):
        dx = self.hex_r * math.sqrt(3)
        dy = self.hex_r * 1.5
        offset = (dx / 2) if (r % 2 == 1) else 0
        cx = 25 + c * dx + offset
        cy = 25 + r * dy
        return cx, cy

    def get_neighbors(self, r, c):
        if r % 2 == 0:
            deltas = [(-1, -1), (-1, 0), (0, -1), (0, 1), (1, -1), (1, 0)]
        else:
            deltas = [(-1, 0), (-1, 1), (0, -1), (0, 1), (1, 0), (1, 1)]

        count = 0
        for dr, dc in deltas:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                count += self.grid[nr][nc]
        return count

    def step_generation(self):
        new_grid = [[0] * self.cols for _ in range(self.rows)]
        for r in range(self.rows):
            for c in range(self.cols):
                neighbors = self.get_neighbors(r, c)
                if self.grid[r][c] == 1:
                    # Выживает при 2-4 соседях (S2-4)
                    new_grid[r][c] = 1 if 2 <= neighbors <= 4 else 0
                else:
                    # Рождается при 3 или 4 соседях (B3-4)
                    new_grid[r][c] = 1 if neighbors in (3, 4) else 0

        self.grid = new_grid
        self.generation += 1
        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete("all")
        for r in range(self.rows):
            for c in range(self.cols):
                cx, cy = self.hex_center(r, c)
                pts = []
                for i in range(6):
                    angle = math.radians(60 * i - 30)
                    pts.extend([
                        cx + (self.hex_r - 1) * math.cos(angle),
                        cy + (self.hex_r - 1) * math.sin(angle)
                    ])
                fill_col = "#00f0ff" if self.grid[r][c] == 1 else "#161d2e"
                self.canvas.create_polygon(pts, fill=fill_col, outline="#26314a")

        alive = sum(sum(row) for row in self.grid)
        self.info_lbl.config(text=f"Поколение: {self.generation} | Живых: {alive} | B3-4 / S2-4")

    def find_cell(self, x, y):
        best_dist = 9999
        best_cell = None
        for r in range(self.rows):
            for c in range(self.cols):
                cx, cy = self.hex_center(r, c)
                dist = math.hypot(x - cx, y - cy)
                if dist < best_dist:
                    best_dist = dist
                    best_cell = (r, c)
        return best_cell if (best_cell and best_dist <= self.hex_r) else None

    def on_click(self, event):
        cell = self.find_cell(event.x, event.y)
        if cell:
            r, c = cell
            self.grid[r][c] = 1 - self.grid[r][c]
            self.draw_grid()

    def on_drag(self, event):
        cell = self.find_cell(event.x, event.y)
        if cell:
            r, c = cell
            if self.grid[r][c] == 0:
                self.grid[r][c] = 1
                self.draw_grid()

    def toggle_run(self):
        self.running = not self.running
        self.btn_run.config(text="⏸ Пауза" if self.running else "▶ Старт")

    def randomize_grid(self):
        self.generation = 0
        for r in range(self.rows):
            for c in range(self.cols):
                self.grid[r][c] = 1 if random.random() < 0.25 else 0

    def randomize_and_draw(self):
        self.randomize_grid()
        self.draw_grid()

    def clear_grid(self):
        self.running = False
        self.btn_run.config(text="▶ Старт")
        self.generation = 0
        self.grid = [[0] * self.cols for _ in range(self.rows)]
        self.draw_grid()

    def loop(self):
        if self.running:
            self.step_generation()
        self.root.after(140, self.loop)


if __name__ == "__main__":
    root = tk.Tk()
    app = HexLifeAutomaton(root)
    root.mainloop()