import heapq
import tkinter as tk


ROWS = 20
COLS = 30
CELL_SIZE = 30

START = (0, 0)
GOAL = (ROWS - 1, COLS - 1)

TERRAINS = {
    "free": {"label": "Volne (0)", "cost": 0, "color": "#f2f2f2", "passable": True},
    "forest": {"label": "Les (5)", "cost": 5, "color": "#66bb6a", "passable": True},
    "water": {"label": "Voda (10)", "cost": 10, "color": "#42a5f5", "passable": True},
    "fire": {"label": "Ohen (20)", "cost": 20, "color": "#ef5350", "passable": True},
    "wall": {"label": "Stena (neprejazdna)", "cost": 999, "color": "#424242", "passable": False},
}


class PathfindingApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Najlacnejsia cesta A -> B (Dijkstra)")

        self.grid_data = [["free" for _ in range(COLS)] for _ in range(ROWS)]
        self.selected_terrain = tk.StringVar(value="forest")
        self.status_text = tk.StringVar(value="Nastav teren a klikni na Start.")

        self.path_cells = set()
        self.path_costs = {}
        self.animating = False

        self._build_ui()
        self._draw_grid()

    def _build_ui(self):
        control_frame = tk.Frame(self.root, padx=8, pady=8)
        control_frame.pack(fill="x")

        tk.Label(control_frame, text="Vyber teren:").pack(side="left")

        for key in ["forest", "water", "fire", "wall", "free"]:
            terrain = TERRAINS[key]
            tk.Radiobutton(
                control_frame,
                text=terrain["label"],
                variable=self.selected_terrain,
                value=key,
            ).pack(side="left", padx=2)

        tk.Button(control_frame, text="Start", command=self.start_pathfinding).pack(
            side="left", padx=8
        )
        tk.Button(control_frame, text="Vymaz mapu", command=self.clear_map).pack(
            side="left"
        )

        tk.Label(self.root, textvariable=self.status_text, anchor="w", padx=8).pack(fill="x")

        self.canvas = tk.Canvas(
            self.root,
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
            bg="white",
            highlightthickness=0,
        )
        self.canvas.pack(padx=8, pady=8)
        self.canvas.bind("<Button-1>", self.on_left_click)
        self.canvas.bind("<Button-3>", self.on_right_click)

        self.rectangles = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.texts = [[None for _ in range(COLS)] for _ in range(ROWS)]

    def _draw_grid(self):
        for r in range(ROWS):
            for c in range(COLS):
                x1 = c * CELL_SIZE
                y1 = r * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE
                rect_id = self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill="white", outline="#cccccc"
                )
                text_id = self.canvas.create_text(
                    x1 + CELL_SIZE / 2, y1 + CELL_SIZE / 2, text="", font=("Arial", 9, "bold")
                )
                self.rectangles[r][c] = rect_id
                self.texts[r][c] = text_id

        for r in range(ROWS):
            for c in range(COLS):
                self.redraw_cell(r, c)

    def redraw_cell(self, row: int, col: int):
        pos = (row, col)
        if pos == START:
            fill = "#2e7d32"
            text = "A"
            text_color = "white"
        elif pos == GOAL:
            fill = "#c62828"
            text = "B"
            text_color = "white"
        else:
            terrain_key = self.grid_data[row][col]
            fill = TERRAINS[terrain_key]["color"]
            text = ""
            text_color = "black"

            if pos in self.path_cells:
                fill = "#ffd54f"
                cell_cost = self.path_costs.get(pos)
                if cell_cost is not None:
                    text = str(cell_cost)

        self.canvas.itemconfig(self.rectangles[row][col], fill=fill)
        self.canvas.itemconfig(self.texts[row][col], text=text, fill=text_color)

    def on_left_click(self, event):
        if self.animating:
            return
        row, col = event.y // CELL_SIZE, event.x // CELL_SIZE
        if not self._inside(row, col):
            return
        if (row, col) in (START, GOAL):
            return
        self.grid_data[row][col] = self.selected_terrain.get()
        self.clear_path_visualization()
        self.redraw_cell(row, col)

    def on_right_click(self, event):
        if self.animating:
            return
        row, col = event.y // CELL_SIZE, event.x // CELL_SIZE
        if not self._inside(row, col):
            return
        if (row, col) in (START, GOAL):
            return
        self.grid_data[row][col] = "free"
        self.clear_path_visualization()
        self.redraw_cell(row, col)

    def clear_map(self):
        if self.animating:
            return
        self.grid_data = [["free" for _ in range(COLS)] for _ in range(ROWS)]
        self.clear_path_visualization()
        for r in range(ROWS):
            for c in range(COLS):
                self.redraw_cell(r, c)
        self.status_text.set("Mapa bola vymazana. Nastav teren a klikni na Start.")

    def clear_path_visualization(self):
        self.path_cells.clear()
        self.path_costs.clear()
        for r in range(ROWS):
            for c in range(COLS):
                if (r, c) not in (START, GOAL):
                    self.redraw_cell(r, c)

    def start_pathfinding(self):
        if self.animating:
            return

        self.clear_path_visualization()
        path, total_cost = self.find_best_path_dijkstra()
        if not path:
            self.status_text.set("Cesta neexistuje. Skus upravit prekazky.")
            return

        self.status_text.set(f"Najdena cesta. Celkova cena: {total_cost}. Vizualizujem trasu...")
        self.animate_path(path)

    def find_best_path_dijkstra(self):
        inf = float("inf")
        distances = [[inf for _ in range(COLS)] for _ in range(ROWS)]
        previous = {}

        start_r, start_c = START
        goal_r, goal_c = GOAL
        distances[start_r][start_c] = 0

        pq = [(0, start_r, start_c)]
        visited = set()

        while pq:
            current_cost, row, col = heapq.heappop(pq)
            if (row, col) in visited:
                continue
            visited.add((row, col))

            if (row, col) == (goal_r, goal_c):
                break

            for nr, nc in self.neighbors(row, col):
                if (nr, nc) in visited:
                    continue
                terrain = self.grid_data[nr][nc]
                if not TERRAINS[terrain]["passable"]:
                    continue

                next_cost = current_cost + TERRAINS[terrain]["cost"]
                if next_cost < distances[nr][nc]:
                    distances[nr][nc] = next_cost
                    previous[(nr, nc)] = (row, col)
                    heapq.heappush(pq, (next_cost, nr, nc))

        if distances[goal_r][goal_c] == inf:
            return None, None

        path = []
        node = (goal_r, goal_c)
        while node in previous or node == START:
            path.append(node)
            if node == START:
                break
            node = previous[node]
        path.reverse()
        return path, distances[goal_r][goal_c]

    def animate_path(self, path):
        self.animating = True

        cumulative_cost = 0
        cumulative_by_cell = {}
        for idx, (r, c) in enumerate(path):
            if idx == 0:
                cumulative_by_cell[(r, c)] = 0
                continue
            terrain = self.grid_data[r][c]
            cumulative_cost += TERRAINS[terrain]["cost"]
            cumulative_by_cell[(r, c)] = cumulative_cost

        path_without_ends = [pos for pos in path if pos not in (START, GOAL)]

        def step(index: int):
            if index >= len(path_without_ends):
                self.animating = False
                self.status_text.set(
                    f"Hotovo. Najlacnejsia trasa ma cenu {cumulative_cost}."
                )
                return

            pos = path_without_ends[index]
            self.path_cells.add(pos)
            self.path_costs[pos] = cumulative_by_cell[pos]
            self.redraw_cell(*pos)
            self.root.after(70, lambda: step(index + 1))

        step(0)

    def neighbors(self, row: int, col: int):
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = row + dr, col + dc
            if self._inside(nr, nc):
                yield nr, nc

    @staticmethod
    def _inside(row: int, col: int):
        return 0 <= row < ROWS and 0 <= col < COLS


def main():
    root = tk.Tk()
    app = PathfindingApp(root)
    root.resizable(False, False)
    root.mainloop()


if __name__ == "__main__":
    main()
