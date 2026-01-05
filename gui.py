import tkinter as tk
import subprocess
import configparser
import os

INI_PATH = "./ping_logger.ini"
EXE_PATH = "./main.exe"


def load_ini_values():
    config = configparser.ConfigParser()

    if not os.path.exists(INI_PATH):
        return "", False, ""

    config.read(INI_PATH, encoding="utf-8")

    temp_path = config.get("GUI", "temp_path", fallback="")
    flg = config.getboolean("GUI", "flg", fallback=False)
    temp_str = config.get("GUI", "temp_str", fallback="")

    return temp_path, flg, temp_str


def on_flg_changed():
    if flg_var.get():
        temp_str_container.grid(row=0, column=1, padx=10, sticky="w")
    else:
        temp_str_container.grid_remove()


def update_ini_and_run():
    config = configparser.ConfigParser()
    config.read(INI_PATH, encoding="utf-8")

    if "GUI" not in config:
        config["GUI"] = {}

    config["GUI"]["temp_path"] = temp_path_entry.get().strip()
    config["GUI"]["flg"] = str(flg_var.get()).lower()

    if flg_var.get():
        config["GUI"]["temp_str"] = temp_str_entry.get().strip()

    with open(INI_PATH, "w", encoding="utf-8") as f:
        config.write(f)

    subprocess.Popen(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy", "Bypass",
            "-Command",
            f"& '{EXE_PATH}'"
        ],
        shell=False
    )


# ===== GUI =====
root = tk.Tk()
root.title("INI更新 & EXE実行")
root.geometry("520x220")

# --- 共通フォント（高さ揃え用）---
ui_font = ("Segoe UI", 10)

# ===== temp_path 行 =====
temp_path_row = tk.Frame(root)
temp_path_row.pack(anchor="w", padx=20, pady=(15, 5))

tk.Label(temp_path_row, text="temp_path:", font=ui_font).grid(row=0, column=0, sticky="w")
temp_path_entry = tk.Entry(temp_path_row, width=40, font=ui_font)
temp_path_entry.grid(row=0, column=1, padx=10, sticky="w")

# ===== flg / temp_str 行 =====
flg_row = tk.Frame(root)
flg_row.pack(anchor="w", padx=20, pady=10)

flg_var = tk.BooleanVar()

flg_check = tk.Checkbutton(
    flg_row,
    text="flg",
    variable=flg_var,
    font=ui_font,
    command=on_flg_changed
)
flg_check.grid(row=0, column=0, sticky="w")

# 右側表示エリア（位置固定）
temp_str_container = tk.Frame(flg_row)

tk.Label(temp_str_container, text="temp_str:", font=ui_font).pack(side=tk.LEFT)
temp_str_entry = tk.Entry(temp_str_container, width=25, font=ui_font)
temp_str_entry.pack(side=tk.LEFT, padx=5)

# ===== Run =====
run_button = tk.Button(root, text="Run", command=update_ini_and_run,
                       width=18, height=2)
run_button.pack(pady=10)

# ===== 初期値反映 =====
temp_path, flg, temp_str = load_ini_values()

temp_path_entry.insert(0, temp_path)
flg_var.set(flg)
temp_str_entry.insert(0, temp_str)

on_flg_changed()

root.mainloop()
