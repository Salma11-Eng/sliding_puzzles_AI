
import tkinter as tk
from tkinter import messagebox
from collections import deque
import random
import heapq
import time
from itertools import count


# ==========================================
# 1. INITIALIZATION
# ==========================================

GOAL = (
    1, 2, 3, 4,
    5, 6, 7, 8,
    9, 10, 11, 0
)

initial_state = GOAL

solution_path = []
current_step = 0

# Store BFS and A* results
results = {}


# ==========================================
# 2. GET POSSIBLE MOVEMENTS
# ==========================================

def get_neighbors(state):

    neighbors = []

    empty = state.index(0)

    row = empty // 4
    col = empty % 4

    moves = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    for dr, dc in moves:

        new_row = row + dr
        new_col = col + dc

        if 0 <= new_row < 3 and 0 <= new_col < 4:

            new_empty = new_row * 4 + new_col

            new_state = list(state)

            new_state[empty], new_state[new_empty] = (
                new_state[new_empty],
                new_state[empty]
            )

            neighbors.append(tuple(new_state))

    return neighbors


# ==========================================
# 3. BFS ALGORITHM
# ==========================================

def bfs(start):

    queue = deque([start])

    parent = {start: None}

    explored = 0

    while queue:

        current = queue.popleft()

        explored += 1

        if current == GOAL:

            path = []

            while current is not None:

                path.append(current)

                current = parent[current]

            return path[::-1], explored

        for neighbor in get_neighbors(current):

            if neighbor not in parent:

                parent[neighbor] = current

                queue.append(neighbor)

    return None, explored


# ==========================================
# 4. MANHATTAN DISTANCE
# ==========================================

def manhattan_distance(state):

    distance = 0

    for i in range(12):

        number = state[i]

        if number != 0:

            goal_index = number - 1

            current_row = i // 4
            current_col = i % 4

            goal_row = goal_index // 4
            goal_col = goal_index % 4

            distance += (
                abs(current_row - goal_row)
                + abs(current_col - goal_col)
            )

    return distance


# ==========================================
# 5. A* ALGORITHM
# ==========================================

def a_star(start):

    counter = count()

    priority_queue = []

    heapq.heappush(
        priority_queue,
        (
            manhattan_distance(start),
            0,
            next(counter),
            start
        )
    )

    parent = {start: None}

    g_score = {start: 0}

    explored = 0

    while priority_queue:

        f, g, _, current = heapq.heappop(priority_queue)

        if g != g_score[current]:
            continue

        explored += 1

        if current == GOAL:

            path = []

            while current is not None:

                path.append(current)

                current = parent[current]

            return path[::-1], explored

        for neighbor in get_neighbors(current):

            new_g = g + 1

            if (
                neighbor not in g_score
                or new_g < g_score[neighbor]
            ):

                g_score[neighbor] = new_g

                parent[neighbor] = current

                h = manhattan_distance(neighbor)

                f = new_g + h

                heapq.heappush(
                    priority_queue,
                    (
                        f,
                        new_g,
                        next(counter),
                        neighbor
                    )
                )

    return None, explored


# ==========================================
# 6. COMPARISON DASHBOARD
# ==========================================

def update_comparison():

    algorithms = ["BFS", "A*"]

    for algorithm in algorithms:

        if algorithm in results:

            data = results[algorithm]

            moves_labels[algorithm].config(
                text=str(data["moves"])
            )

            explored_labels[algorithm].config(
                text=str(data["explored"])
            )

            time_labels[algorithm].config(
                text=str(data["time"]) + " s"
            )

        else:

            moves_labels[algorithm].config(text="-")

            explored_labels[algorithm].config(text="-")

            time_labels[algorithm].config(text="-")


# ==========================================
# 7. SHUFFLE PUZZLE
# ==========================================

def shuffle_puzzle():

    global initial_state
    global solution_path
    global current_step
    global results

    state = GOAL

    previous = None

    for _ in range(8):

        neighbors = get_neighbors(state)

        if previous in neighbors:

            neighbors.remove(previous)

        new_state = random.choice(neighbors)

        previous = state

        state = new_state

    initial_state = state

    solution_path = []

    current_step = 0

    # Clear old results
    results = {}

    update_comparison()

    draw_board(initial_state)

    status_label.config(
        text="Puzzle shuffled! Ready to solve."
    )


# ==========================================
# 8. DRAW BOARD
# ==========================================

def draw_board(state):

    for i in range(12):

        number = state[i]

        if number == 0:

            text = ""

        else:

            text = str(number)

        buttons[i].config(text=text)


# ==========================================
# 9. SOLVE PUZZLE
# ==========================================

def solve_puzzle(algorithm):

    global solution_path
    global current_step

    status_label.config(
        text="Searching with " + algorithm + "..."
    )

    root.update_idletasks()

    start_time = time.perf_counter()

    if algorithm == "BFS":

        path, explored = bfs(initial_state)

    else:

        path, explored = a_star(initial_state)

    end_time = time.perf_counter()

    elapsed_time = end_time - start_time

    if path is None:

        status_label.config(
            text=algorithm + ": No solution found."
        )

        return

    # Calculate results
    moves = len(path) - 1

    elapsed_time = round(elapsed_time, 6)

    # Save algorithm results
    results[algorithm] = {
        "moves": moves,
        "explored": explored,
        "time": elapsed_time
    }

    # Update dashboard
    update_comparison()

    # Save selected solution
    solution_path = path

    current_step = 0

    draw_board(solution_path[0])

    status_label.config(
        text=(
            algorithm
            + " completed | Moves: "
            + str(moves)
            + " | Explored: "
            + str(explored)
            + " | Time: "
            + str(elapsed_time)
            + " s"
        )
    )


# ==========================================
# 10. NEXT STEP
# ==========================================

def next_step():

    global current_step

    if not solution_path:

        messagebox.showinfo(
            "Information",
            "Please solve the puzzle first!"
        )

        return

    if current_step < len(solution_path) - 1:

        current_step += 1

        draw_board(solution_path[current_step])

        status_label.config(
            text=(
                "Step "
                + str(current_step)
                + " / "
                + str(len(solution_path) - 1)
            )
        )

    else:

        status_label.config(
            text="Puzzle solved successfully!"
        )


# ==========================================
# 11. MAIN WINDOW
# ==========================================

root = tk.Tk()

root.title("11 Sliding Puzzle AI Solver")

root.geometry("750x750")

root.minsize(400, 500)

root.resizable(True, True)


# ==========================================
# 12. SCROLLABLE WINDOW
# ==========================================

# Create Canvas
canvas = tk.Canvas(
    root,
    highlightthickness=0
)

# Create Vertical Scrollbar
scrollbar = tk.Scrollbar(
    root,
    orient="vertical",
    command=canvas.yview
)

# Create Main Frame
main_frame = tk.Frame(canvas)

# Create frame inside canvas
window_id = canvas.create_window(
    (0, 0),
    window=main_frame,
    anchor="nw"
)

# Update scroll region automatically
def update_scroll_region(event=None):

    canvas.configure(
        scrollregion=canvas.bbox("all")
    )


main_frame.bind(
    "<Configure>",
    update_scroll_region
)


# Make Main Frame fit Canvas width
def update_frame_width(event):

    canvas.itemconfig(
        window_id,
        width=event.width
    )


canvas.bind(
    "<Configure>",
    update_frame_width
)


# Connect scrollbar
canvas.configure(
    yscrollcommand=scrollbar.set
)


# Display Canvas and Scrollbar
canvas.pack(
    side="left",
    fill="both",
    expand=True
)

scrollbar.pack(
    side="right",
    fill="y"
)


# Mouse wheel scrolling (Windows)
def on_mousewheel(event):

    canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )


canvas.bind_all(
    "<MouseWheel>",
    on_mousewheel
)


# ==========================================
# 13. TITLE
# ==========================================

title = tk.Label(
    main_frame,
    text="11 Sliding Puzzle AI Solver",
    font=("Arial", 22, "bold")
)

title.pack(pady=20)


# ==========================================
# 14. PUZZLE BOARD
# ==========================================

board_frame = tk.Frame(main_frame)

board_frame.pack(pady=15)

buttons = []

for i in range(12):

    btn = tk.Button(
        board_frame,
        text="",
        font=("Arial", 18, "bold"),
        width=6,
        height=3,
        state="disabled",
        bg="#E8E8E8"
    )

    btn.grid(
        row=i // 4,
        column=i % 4,
        padx=4,
        pady=4
    )

    buttons.append(btn)


# ==========================================
# 15. SHUFFLE BUTTON
# ==========================================

shuffle_button = tk.Button(
    main_frame,
    text="Shuffle",
    font=("Arial", 12),
    width=22,
    command=shuffle_puzzle
)

shuffle_button.pack(pady=6)


# ==========================================
# 16. BFS BUTTON
# ==========================================

bfs_button = tk.Button(
    main_frame,
    text="Solve with BFS",
    font=("Arial", 12),
    width=22,
    command=lambda: solve_puzzle("BFS")
)

bfs_button.pack(pady=6)


# ==========================================
# 17. A* BUTTON
# ==========================================

astar_button = tk.Button(
    main_frame,
    text="Solve with A*",
    font=("Arial", 12),
    width=22,
    command=lambda: solve_puzzle("A*")
)

astar_button.pack(pady=6)


# ==========================================
# 18. NEXT STEP BUTTON
# ==========================================

next_button = tk.Button(
    main_frame,
    text="Next Step",
    font=("Arial", 12),
    width=22,
    command=next_step
)

next_button.pack(pady=6)


# ==========================================
# 19. STATUS LABEL
# ==========================================

status_label = tk.Label(
    main_frame,
    text="Press Shuffle to start",
    font=("Arial", 11),
    wraplength=650
)

status_label.pack(pady=15)


# ==========================================
# 20. COMPARISON DASHBOARD
# ==========================================

comparison_frame = tk.LabelFrame(
    main_frame,
    text="BFS vs A* Comparison Dashboard",
    font=("Arial", 14, "bold"),
    padx=15,
    pady=15
)

comparison_frame.pack(
    padx=20,
    pady=20,
    fill="x"
)


# Dashboard Headers

tk.Label(
    comparison_frame,
    text="Metric",
    font=("Arial", 11, "bold")
).grid(
    row=0,
    column=0,
    padx=15,
    pady=10
)


tk.Label(
    comparison_frame,
    text="BFS",
    font=("Arial", 11, "bold"),
    fg="blue"
).grid(
    row=0,
    column=1,
    padx=15
)


tk.Label(
    comparison_frame,
    text="A*",
    font=("Arial", 11, "bold"),
    fg="green"
).grid(
    row=0,
    column=2,
    padx=15
)


# Dashboard Data Labels

moves_labels = {}

explored_labels = {}

time_labels = {}


metrics = [
    ("Moves", moves_labels),
    ("Explored States", explored_labels),
    ("Execution Time", time_labels)
]


for row, (metric, label_dict) in enumerate(metrics, start=1):

    tk.Label(
        comparison_frame,
        text=metric,
        font=("Arial", 11)
    ).grid(
        row=row,
        column=0,
        padx=15,
        pady=10
    )

    for col, algorithm in enumerate(["BFS", "A*"], start=1):

        label = tk.Label(
            comparison_frame,
            text="-",
            font=("Arial", 11, "bold"),
            width=15
        )

        label.grid(
            row=row,
            column=col,
            padx=15,
            pady=10
        )

        label_dict[algorithm] = label


# ==========================================
# 21. COMPARISON EXPLANATION
# ==========================================

comparison_note = tk.Label(
    main_frame,
    text=(
        "Run both algorithms on the same puzzle "
        "to compare their performance.\n"
        "Results include Moves, Explored States "
        "and Execution Time."
    ),
    font=("Arial", 10),
    justify="center",
    wraplength=650
)

comparison_note.pack(pady=15)


# ==========================================
# 22. INITIALIZE APPLICATION
# ==========================================

draw_board(initial_state)

root.mainloop()
