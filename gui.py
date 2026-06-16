import serial
import json
import threading
import tkinter as tk
from tkinter import ttk
from collections import deque
from datetime import datetime

PORT = "COM3"
BAUD = 115200

LOG_MAXLEN = 200

latest_data = {
    "t_dht": "--",
    "hum": "--",
    "t_bmp": "--",
    "pressure": "--",
    "t_lm": "--",
    "time": "--",
}

logs = deque(maxlen=LOG_MAXLEN)

root = tk.Tk()
root.title("Environment Monitor")
root.geometry("720x360")
root.resizable(False, False)

main_frame = ttk.Frame(root, padding=12)
main_frame.pack(fill="both", expand=True)

title_label = ttk.Label(main_frame, text="Панель мониторинга", font=("Arial", 16, "bold"))
title_label.pack(pady=(0, 10))

cells_frame = ttk.Frame(main_frame)
cells_frame.pack(fill="x", pady=10)

cell_vars = {}

def create_cell(parent, row, col, title, key):
    frame = ttk.LabelFrame(parent, text=title, padding=10)
    frame.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
    var = tk.StringVar(value="--")
    label = ttk.Label(frame, textvariable=var, font=("Arial", 14, "bold"))
    label.pack()
    cell_vars[key] = var

cells_frame.columnconfigure(0, weight=1)
cells_frame.columnconfigure(1, weight=1)
cells_frame.columnconfigure(2, weight=1)

create_cell(cells_frame, 0, 0, "DHT22 Temp", "t_dht")
create_cell(cells_frame, 0, 1, "Humidity", "hum")
create_cell(cells_frame, 0, 2, "BMP280 Temp", "t_bmp")
create_cell(cells_frame, 1, 0, "Pressure", "pressure")
create_cell(cells_frame, 1, 1, "LM75A Temp", "t_lm")
create_cell(cells_frame, 1, 2, "Last update", "time")

button_frame = ttk.Frame(main_frame)
button_frame.pack(pady=12)

logs_window = None
logs_tree = None

def open_logs_window():
    global logs_window, logs_tree

    if logs_window is not None and logs_window.winfo_exists():
        logs_window.lift()
        logs_window.focus_force()
        return

    logs_window = tk.Toplevel(root)
    logs_window.title("Логи")
    logs_window.geometry("900x420")

    frame = ttk.Frame(logs_window, padding=10)
    frame.pack(fill="both", expand=True)

    columns = ("time", "t_dht", "hum", "t_bmp", "pressure", "t_lm")
    logs_tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)

    logs_tree.heading("time", text="Время")
    logs_tree.heading("t_dht", text="DHT22 Temp (°C)")
    logs_tree.heading("hum", text="Humidity (%)")
    logs_tree.heading("t_bmp", text="BMP280 Temp (°C)")
    logs_tree.heading("pressure", text="Pressure (hPa)")
    logs_tree.heading("t_lm", text="LM75A Temp (°C)")

    logs_tree.column("time", width=140, anchor="center")
    logs_tree.column("t_dht", width=140, anchor="center")
    logs_tree.column("hum", width=120, anchor="center")
    logs_tree.column("t_bmp", width=140, anchor="center")
    logs_tree.column("pressure", width=130, anchor="center")
    logs_tree.column("t_lm", width=140, anchor="center")

    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=logs_tree.yview)
    logs_tree.configure(yscrollcommand=scrollbar.set)

    logs_tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    refresh_logs_table()

logs_btn = ttk.Button(button_frame, text="Открыть логи", command=open_logs_window)
logs_btn.pack()

status_var = tk.StringVar(value="Подключение...")
status_label = ttk.Label(main_frame, textvariable=status_var)
status_label.pack(pady=(10, 0))

def read_serial():
    try:
        ser = serial.Serial(PORT, BAUD, timeout=1)
        status_var.set(f"Подключено к {PORT}")
    except Exception as e:
        status_var.set(f"Ошибка подключения: {e}")
        return

    while True:
        try:
            line = ser.readline().decode(errors="ignore").strip()
            if not line:
                continue

            data = json.loads(line)

            now_str = datetime.now().strftime("%H:%M:%S")

            t_dht = data.get("t_dht", "--")
            hum = data.get("hum", "--")
            t_bmp = data.get("t_bmp", "--")
            pressure = data.get("pressure", "--")
            t_lm = data.get("t_lm", "--")

            latest_data["t_dht"] = t_dht
            latest_data["hum"] = hum
            latest_data["t_bmp"] = t_bmp
            latest_data["pressure"] = pressure
            latest_data["t_lm"] = t_lm
            latest_data["time"] = now_str

            logs.append({
                "time": now_str,
                "t_dht": t_dht,
                "hum": hum,
                "t_bmp": t_bmp,
                "pressure": pressure,
                "t_lm": t_lm,
            })

        except Exception:
            continue

def update_gui():
    cell_vars["t_dht"].set(f'{latest_data["t_dht"]}')
    cell_vars["hum"].set(f'{latest_data["hum"]}')
    cell_vars["t_bmp"].set(f'{latest_data["t_bmp"]}')
    cell_vars["pressure"].set(f'{latest_data["pressure"]}')
    cell_vars["t_lm"].set(f'{latest_data["t_lm"]}')
    cell_vars["time"].set(f'{latest_data["time"]}')

    root.after(300, update_gui)

def refresh_logs_table():
    global logs_tree

    if logs_tree is not None and logs_tree.winfo_exists():
        for item in logs_tree.get_children():
            logs_tree.delete(item)

        for row in list(logs):
            logs_tree.insert(
                "",
                "end",
                values=(
                    row["time"],
                    row["t_dht"],
                    row["hum"],
                    row["t_bmp"],
                    row["pressure"],
                    row["t_lm"],
                ),
            )

    root.after(1000, refresh_logs_table)

thread = threading.Thread(target=read_serial, daemon=True)
thread.start()

update_gui()
refresh_logs_table()
root.mainloop()