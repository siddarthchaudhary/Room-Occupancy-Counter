
# ==========================================
# SECTION 01 - IMPORT LIBRARIES
# ==========================================

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path
import csv
import json


# ==========================================
# SECTION 02 - MAIN WINDOW
# ==========================================

root = tk.Tk()
root.title("Room Occupancy Counter V2.0")
root.geometry("1100x700")
root.state("zoomed")
root.configure(bg="#111827")


# ==========================================
# SECTION 03 - COLORS AND VARIABLES
# ==========================================

BG = "#111827"
CARD = "#1F2937"
WHITE = "#FFFFFF"
GREEN = "#10B981"
BLUE = "#3B82F6"
RED = "#EF4444"
GRAY = "#9CA3AF"
PURPLE = "#7C3AED"
YELLOW = "#F59E0B"

capacity = 15
people_count = 0

first_sensor = None
sensor_timer = None

BASE_DIR = Path(__file__).resolve().parent

HISTORY_FILE = BASE_DIR / "activity_history.csv"
DATA_FILE = BASE_DIR / "room_data.json"


# ==========================================
# SECTION 04 - PERMANENT DATA STORAGE
# ==========================================

def save_data():

    data = {
        "capacity": capacity,
        "people_count": people_count
    }

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


def load_data():

    global capacity, people_count

    if DATA_FILE.exists():

        try:
            with open(DATA_FILE, "r") as file:
                data = json.load(file)

            capacity = max(
                1, min(15, int(data["capacity"]))
            )

            people_count = max(
                0, min(capacity, int(data["people_count"]))
            )

        except (OSError, ValueError, KeyError, TypeError):
            capacity = 15
            people_count = 0


load_data()


# ==========================================
# SECTION 05 - CREATE CSV FILE
# ==========================================

if not HISTORY_FILE.exists() or HISTORY_FILE.stat().st_size == 0:

    with open(HISTORY_FILE, "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Time",
            "Activity",
            "Occupancy"
        ])


# ==========================================
# SECTION 06 - SAVE ACTIVITY HISTORY
# ==========================================

def save_activity(activity):

    current_time = datetime.now().strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )

    with open(HISTORY_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            current_time,
            activity,
            people_count
        ])

    history_table.insert(
        "",
        0,
        values=(
            current_time,
            activity,
            people_count
        )
    )

    save_data()


# ==========================================
# SECTION 07 - UPDATE DASHBOARD
# ==========================================

def update_dashboard():

    available = capacity - people_count

    percentage = (people_count / capacity) * 100

    current_label.config(
        text=str(people_count)
    )

    capacity_label.config(
        text=str(capacity)
    )

    available_label.config(
        text=str(available)
    )

    occupancy_bar["value"] = percentage

    percentage_label.config(
        text=f"Room Occupancy: {percentage:.1f}%"
    )

    if people_count >= capacity:

        status_label.config(
            text="ROOM FULL",
            fg=RED
        )

        current_label.config(fg=RED)
        available_label.config(fg=RED)

        style.configure(
            "Occupancy.Horizontal.TProgressbar",
            background=RED
        )

        door_canvas.itemconfig(
            room_indicator,
            fill=RED
        )

    elif percentage >= 80:

        status_label.config(
            text="ALMOST FULL",
            fg=YELLOW
        )

        current_label.config(fg=YELLOW)
        available_label.config(fg=YELLOW)

        style.configure(
            "Occupancy.Horizontal.TProgressbar",
            background=YELLOW
        )

        door_canvas.itemconfig(
            room_indicator,
            fill=YELLOW
        )

    else:

        status_label.config(
            text="SPACE AVAILABLE",
            fg=GREEN
        )

        current_label.config(fg=GREEN)
        available_label.config(fg=GREEN)

        style.configure(
            "Occupancy.Horizontal.TProgressbar",
            background=GREEN
        )

        door_canvas.itemconfig(
            room_indicator,
            fill=GREEN
        )

    door_canvas.itemconfig(
        room_count_text,
        text=f"{people_count}/{capacity} PEOPLE"
    )


# ==========================================
# SECTION 08 - ENTRY FUNCTION
# ==========================================

def person_entry():

    global people_count

    if people_count < capacity:

        people_count += 1

        save_activity("ENTRY")
        update_dashboard()

        return True

    update_dashboard()

    return False


# ==========================================
# SECTION 09 - EXIT FUNCTION
# ==========================================

def person_exit():

    global people_count

    if people_count > 0:

        people_count -= 1

        save_activity("EXIT")
        update_dashboard()

        return True

    status_label.config(
        text="ROOM IS EMPTY",
        fg=GRAY
    )

    return False


# ==========================================
# SECTION 10 - RESET COUNTER
# ==========================================

def reset_counter():

    global people_count

    answer = messagebox.askyesno(
        "Reset Counter",
        "Are you sure you want to reset occupancy?"
    )

    if answer:

        people_count = 0

        clear_sensor()
        save_activity("RESET")
        update_dashboard()


# ==========================================
# SECTION 11 - ADJUSTABLE CAPACITY
# ==========================================

def change_capacity():

    global capacity

    try:

        new_capacity = int(capacity_input.get())

        if new_capacity < 1 or new_capacity > 15:

            messagebox.showerror(
                "Invalid Capacity",
                "Capacity must be between 1 and 15."
            )

            return

        if new_capacity < people_count:

            messagebox.showwarning(
                "Capacity Warning",
                "Capacity cannot be less than current occupancy."
            )

            return

        capacity = new_capacity

        save_activity(
            f"CAPACITY SET TO {capacity}"
        )

        update_dashboard()

        messagebox.showinfo(
            "Success",
            "Room capacity updated successfully."
        )

    except ValueError:

        messagebox.showerror(
            "Invalid Input",
            "Please enter a valid number."
        )


# ==========================================
# SECTION 12 - CLEAR SENSOR FUNCTION
# ==========================================

def clear_sensor(message="Waiting for sensor input..."):

    global first_sensor, sensor_timer

    if sensor_timer is not None:

        root.after_cancel(sensor_timer)

    first_sensor = None
    sensor_timer = None

    sensor_a_button.config(bg=BLUE)
    sensor_b_button.config(bg=PURPLE)

    door_canvas.itemconfig(
        sensor_a_light,
        fill=BLUE
    )

    door_canvas.itemconfig(
        sensor_b_light,
        fill=PURPLE
    )

    sensor_status.config(
        text=message,
        fg=GRAY
    )


# ==========================================
# SECTION 13 - SENSOR TIMEOUT
# ==========================================

def sensor_timeout():

    global sensor_timer

    sensor_timer = None

    clear_sensor(
        "Sensor timeout - Try again"
    )


# ==========================================
# SECTION 14 - SENSOR DIRECTION DETECTION
# ==========================================

def detect_sensor(sensor):

    global first_sensor, sensor_timer

    if first_sensor is None:

        first_sensor = sensor

        sensor_status.config(
            text=f"Sensor {sensor} triggered. Waiting for second sensor...",
            fg=BLUE
        )

        if sensor == "A":

            sensor_a_button.config(bg=GREEN)

            door_canvas.itemconfig(
                sensor_a_light,
                fill=GREEN
            )

        else:

            sensor_b_button.config(bg=GREEN)

            door_canvas.itemconfig(
                sensor_b_light,
                fill=GREEN
            )

        sensor_timer = root.after(
            3000,
            sensor_timeout
        )

    elif first_sensor == sensor:

        sensor_status.config(
            text="Same sensor triggered. Waiting for other sensor.",
            fg=YELLOW
        )

    else:

        if first_sensor == "A":

            if person_entry():

                message = "ENTRY DETECTED: A -> B (+1)"

            else:

                message = "ROOM FULL - Entry limit reached"

        else:

            if person_exit():

                message = "EXIT DETECTED: B -> A (-1)"

            else:

                message = "ROOM EMPTY - Exit ignored"

        clear_sensor(message)


# ==========================================
# SECTION 15 - MAIN HEADING
# ==========================================

tk.Label(
    root,
    text="ROOM OCCUPANCY COUNTER",
    font=("Arial", 23, "bold"),
    bg=BG,
    fg=WHITE
).pack(pady=(8, 2))

tk.Label(
    root,
    text="Smart Room Monitoring System | Version 2.0",
    font=("Arial", 11),
    bg=BG,
    fg=GRAY
).pack(pady=(0, 6))


# ==========================================
# SECTION 16 - DASHBOARD CARDS
# ==========================================

cards_frame = tk.Frame(root, bg=BG)

cards_frame.pack(
    fill="x",
    padx=30,
    pady=5
)

for i in range(3):

    cards_frame.columnconfigure(
        i,
        weight=1
    )


def create_card(title, value, color, column):

    card = tk.Frame(
        cards_frame,
        bg=CARD,
        height=100
    )

    card.grid(
        row=0,
        column=column,
        padx=8,
        sticky="nsew"
    )

    card.pack_propagate(False)

    tk.Label(
        card,
        text=title,
        font=("Arial", 11, "bold"),
        bg=CARD,
        fg=GRAY
    ).pack(pady=(10, 3))

    value_label = tk.Label(
        card,
        text=value,
        font=("Arial", 30, "bold"),
        bg=CARD,
        fg=color
    )

    value_label.pack()

    return value_label


current_label = create_card(
    "CURRENT OCCUPANCY",
    str(people_count),
    GREEN,
    0
)

capacity_label = create_card(
    "MAXIMUM CAPACITY",
    str(capacity),
    BLUE,
    1
)

available_label = create_card(
    "AVAILABLE SPACES",
    str(capacity - people_count),
    GREEN,
    2
)


# ==========================================
# SECTION 17 - PROGRESS BAR STYLING
# ==========================================

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "Occupancy.Horizontal.TProgressbar",
    troughcolor=CARD,
    background=GREEN,
    bordercolor=CARD,
    lightcolor=GREEN,
    darkcolor=GREEN,
    thickness=15
)


# ==========================================
# SECTION 18 - LIVE OCCUPANCY PROGRESS BAR
# ==========================================

percentage_label = tk.Label(
    root,
    text="Room Occupancy: 0%",
    font=("Arial", 11, "bold"),
    bg=BG,
    fg=WHITE
)

percentage_label.pack(pady=(5, 2))

occupancy_bar = ttk.Progressbar(
    root,
    style="Occupancy.Horizontal.TProgressbar",
    orient="horizontal",
    mode="determinate",
    maximum=100
)

occupancy_bar.pack(
    fill="x",
    padx=100,
    pady=3
)


# ==========================================
# SECTION 19 - ROOM STATUS
# ==========================================

status_label = tk.Label(
    root,
    text="SPACE AVAILABLE",
    font=("Arial", 16, "bold"),
    bg=BG,
    fg=GREEN
)

status_label.pack(pady=4)


# ==========================================
# SECTION 20 - MANUAL CONTROL BUTTONS
# ==========================================

button_frame = tk.Frame(root, bg=BG)

button_frame.pack(pady=4)


def create_button(parent, text, color, command, column):

    button = tk.Button(
        parent,
        text=text,
        font=("Arial", 11, "bold"),
        bg=color,
        fg=WHITE,
        width=15,
        cursor="hand2",
        relief="flat",
        command=command
    )

    button.grid(
        row=0,
        column=column,
        padx=8,
        ipady=3
    )

    return button


create_button(
    button_frame,
    "+ ENTRY",
    GREEN,
    person_entry,
    0
)

create_button(
    button_frame,
    "- EXIT",
    RED,
    person_exit,
    1
)

create_button(
    button_frame,
    "RESET",
    BLUE,
    reset_counter,
    2
)


# ==========================================
# SECTION 21 - CAPACITY SETTINGS INTERFACE
# ==========================================

settings_frame = tk.Frame(root, bg=BG)

settings_frame.pack(pady=5)

tk.Label(
    settings_frame,
    text="Set Room Capacity:",
    font=("Arial", 11, "bold"),
    bg=BG,
    fg=WHITE
).grid(row=0, column=0, padx=5)

capacity_input = tk.Spinbox(
    settings_frame,
    from_=1,
    to=15,
    width=5,
    font=("Arial", 12),
    justify="center"
)

capacity_input.delete(0, tk.END)
capacity_input.insert(0, str(capacity))

capacity_input.grid(
    row=0,
    column=1,
    padx=5
)

tk.Button(
    settings_frame,
    text="APPLY",
    bg=PURPLE,
    fg=WHITE,
    font=("Arial", 10, "bold"),
    cursor="hand2",
    command=change_capacity
).grid(row=0, column=2, padx=5)


# ==========================================
# SECTION 22 - VISUAL DOOR SIMULATION
# ==========================================

tk.Label(
    root,
    text="VIRTUAL DOOR & SENSOR SIMULATION",
    font=("Arial", 12, "bold"),
    bg=BG,
    fg=WHITE
).pack(pady=(5, 2))

door_canvas = tk.Canvas(
    root,
    width=600,
    height=105,
    bg=CARD,
    highlightthickness=0
)

door_canvas.pack(pady=3)

# Outside area

door_canvas.create_text(
    85, 25,
    text="OUTSIDE",
    fill=WHITE,
    font=("Arial", 11, "bold")
)

# Room area

door_canvas.create_rectangle(
    360, 5, 590, 100,
    fill="#374151",
    outline=GRAY
)

door_canvas.create_text(
    475, 22,
    text="INSIDE ROOM",
    fill=WHITE,
    font=("Arial", 11, "bold")
)

# Door frame

door_canvas.create_line(
    350, 5, 350, 30,
    fill=WHITE,
    width=5
)

door_canvas.create_line(
    350, 75, 350, 100,
    fill=WHITE,
    width=5
)

# Sensor A

sensor_a_light = door_canvas.create_oval(
    195, 30, 225, 60,
    fill=BLUE,
    outline=WHITE
)

door_canvas.create_text(
    210, 80,
    text="Sensor A",
    fill=WHITE,
    font=("Arial", 10)
)

# Sensor B

sensor_b_light = door_canvas.create_oval(
    285, 30, 315, 60,
    fill=PURPLE,
    outline=WHITE
)

door_canvas.create_text(
    300, 80,
    text="Sensor B",
    fill=WHITE,
    font=("Arial", 10)
)

# Entry and exit direction

door_canvas.create_line(
    80, 45, 180, 45,
    fill=GREEN,
    width=2,
    arrow=tk.LAST
)

door_canvas.create_line(
    180, 65, 80, 65,
    fill=RED,
    width=2,
    arrow=tk.LAST
)

# Room indicator light

room_indicator = door_canvas.create_oval(
    460, 35, 490, 65,
    fill=GREEN,
    outline=WHITE
)

room_count_text = door_canvas.create_text(
    475, 82,
    text="0/15 PEOPLE",
    fill=WHITE,
    font=("Arial", 11, "bold")
)


# ==========================================
# SECTION 23 - VIRTUAL SENSOR BUTTONS
# ==========================================

sensor_frame = tk.Frame(root, bg=BG)

sensor_frame.pack(pady=3)

sensor_a_button = create_button(
    sensor_frame,
    "SENSOR A",
    BLUE,
    lambda: detect_sensor("A"),
    0
)

sensor_b_button = create_button(
    sensor_frame,
    "SENSOR B",
    PURPLE,
    lambda: detect_sensor("B"),
    1
)

sensor_status = tk.Label(
    root,
    text="Waiting for sensor input...",
    font=("Arial", 10),
    bg=BG,
    fg=GRAY
)

sensor_status.pack(pady=3)


# ==========================================
# SECTION 24 - ACTIVITY HISTORY HEADING
# ==========================================

tk.Label(
    root,
    text="RECENT ACTIVITY HISTORY",
    font=("Arial", 12, "bold"),
    bg=BG,
    fg=WHITE
).pack(pady=(5, 3))


# ==========================================
# SECTION 25 - ACTIVITY TABLE STYLING
# ==========================================

style.configure(
    "Treeview",
    background=CARD,
    foreground=WHITE,
    fieldbackground=CARD,
    rowheight=24,
    font=("Arial", 10)
)

style.configure(
    "Treeview.Heading",
    background="#374151",
    foreground=WHITE,
    font=("Arial", 10, "bold")
)

style.map(
    "Treeview",
    background=[("selected", BLUE)]
)


# ==========================================
# SECTION 26 - CREATE ACTIVITY TABLE
# ==========================================

table_frame = tk.Frame(root, bg=CARD)

table_frame.pack(
    fill="both",
    expand=True,
    padx=40,
    pady=(0, 8)
)

history_table = ttk.Treeview(
    table_frame,
    columns=("Time", "Activity", "Occupancy"),
    show="headings",
    height=3
)

history_table.heading(
    "Time",
    text="DATE & TIME"
)

history_table.heading(
    "Activity",
    text="ACTIVITY"
)

history_table.heading(
    "Occupancy",
    text="PEOPLE INSIDE"
)

history_table.column(
    "Time",
    width=300,
    anchor="center"
)

history_table.column(
    "Activity",
    width=250,
    anchor="center"
)

history_table.column(
    "Occupancy",
    width=150,
    anchor="center"
)


# ==========================================
# SECTION 27 - TABLE SCROLLBAR
# ==========================================

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=history_table.yview
)

history_table.configure(
    yscrollcommand=scrollbar.set
)

scrollbar.pack(
    side="right",
    fill="y"
)

history_table.pack(
    side="left",
    fill="both",
    expand=True
)


# ==========================================
# SECTION 28 - LOAD PREVIOUS HISTORY
# ==========================================

with open(HISTORY_FILE, "r", newline="") as file:

    reader = csv.DictReader(file)

    for row in reader:

        history_table.insert(
            "",
            0,
            values=(
                row["Time"],
                row["Activity"],
                row["Occupancy"]
            )
        )


# ==========================================
# SECTION 29 - SAFE APPLICATION CLOSING
# ==========================================

def close_application():

    save_data()

    root.destroy()


root.protocol(
    "WM_DELETE_WINDOW",
    close_application
)


# ==========================================
# SECTION 30 - START APPLICATION
# ==========================================

update_dashboard()

save_data()

root.mainloop()
