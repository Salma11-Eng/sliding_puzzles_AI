import tkinter as tk
from tkinter import messagebox
from collections import deque
import random

# Goal State
GOAL = (1, 2, 3, 4,
        5, 6, 7, 8,
        9, 10, 11, 0)

# Initial State
initial_state = GOAL

# Variables
solution_path = []
current_step = 0


# Get possible movements
def get_neighbors(state):

    neighbors = []

    empty = state.index(0)

    row = empty // 4
    col = empty % 4

    moves = [
        (-1, 0),  # Up
        (1, 0),   # Down
        (0, -1),  # Left
        (0, 1)    # Right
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


# BFS Algorithm
def bfs(start):

    queue = deque([start])

    parent = {start: None}

    while queue:

        current = queue.popleft()

        if current == GOAL:

            path = []

            while current is not None:
                path.append(current)
                current = parent[current]

            return path[::-1]

        for neighbor in get_neighbors(current):

            if neighbor not in parent:

                parent[neighbor] = current
                queue.append(neighbor)

    return None


# Shuffle Puzzle
def shuffle_puzzle():

    global initial_state
    global solution_path
    global current_step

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

    draw_board(initial_state)

    status_label.config(text="Puzzle shuffled! Ready to solve.")


# Draw Board
def draw_board(state):

    for i in range(12):

        number = state[i]

        if number == 0:
            text = ""
        else:
            text = str(number)

        buttons[i].config(text=text)


# Solve Puzzle
def solve_puzzle():

    global solution_path
    global current_step

    status_label.config(text="Searching with BFS...")
    root.update_idletasks()

    solution_path = bfs(initial_state)

    if solution_path is None:
        status_label.config(text="No solution found.")
        return

    current_step = 0

    draw_board(solution_path[0])

    status_label.config(
        text="Solution found! Moves: " + str(len(solution_path) - 1)
    )


# Show Next Step
def next_step():

    global current_step

    if not solution_path:
        messagebox.showinfo("Info", "Press Solve first!")
        return

    if current_step < len(solution_path) - 1:

        current_step += 1

        draw_board(solution_path[current_step])

    else:
        status_label.config(text="Puzzle solved!")


# GUI
root = tk.Tk()

root.title("11 Sliding Puzzle AI Solver")
root.geometry("450x520")
root.resizable(False, False)

title = tk.Label(
    root,
    text="11 Sliding Puzzle AI Solver",
    font=("Arial", 18, "bold")
)

title.pack(pady=15)

board_frame = tk.Frame(root)
board_frame.pack(pady=15)

buttons = []

for i in range(12):

    btn = tk.Button(
        board_frame,
        text="",
        font=("Arial", 18, "bold"),
        width=6,
        height=3,
        state="disabled"
    )

    btn.grid(
        row=i // 4,
        column=i % 4,
        padx=4,
        pady=4
    )

    buttons.append(btn)


shuffle_button = tk.Button(
    root,
    text="Shuffle",
    font=("Arial", 12),
    width=15,
    command=shuffle_puzzle
)

shuffle_button.pack(pady=5)


solve_button = tk.Button(
    root,
    text="Solve with BFS",
    font=("Arial", 12),
    width=15,
    command=solve_puzzle
)

solve_button.pack(pady=5)


next_button = tk.Button(
    root,
    text="Next Step",
    font=("Arial", 12),
    width=15,
    command=next_step
)

next_button.pack(pady=5)


status_label = tk.Label(
    root,
    text="Press Shuffle to start",
    font=("Arial", 11)
)

status_label.pack(pady=15)


draw_board(initial_state)

root.mainloop()