import tkinter as tk
import subprocess
import configparser
import os

INI_PATH = "./ping_logger.ini"
EXE_PATH = "./main.exe"

# ===== 配色（ダークグレー）=====
BG_COLOR = "#2b2b2b"
FG_COLOR = "#ffffff"
ENTRY_BG = "#3c3f41"
BTN_BG = "#F5AC0E"
STOP_BG = "#aa4444"

ui_font = ("Segoe UI", 10)

# ===== GUIスキーマ =====
GUI_SCHEMA = {
    "temp_path": {"type": "str", "label": "temp_path"},
    "flg": {"type": "bool", "label": "flg"},
    "temp_str": {
        "type": "str",
        "label": "temp_str",
        "visible_if": "flg",
    },
}

vars_map = {}
containers_map = {}
row_frames = {}

process = None  # ★ 実行中プロセス保持


# ===== ini 操作 =====
def load_ini():
    config = configparser.ConfigParser()
    if os.path.exists(INI_PATH):
        config.read(INI_PATH, encoding="utf-8")
    return config


def save_ini(config):
    with open(INI_PATH, "w", encoding="utf-8") as f:
        config.write(f)


# ===== 表示制御 =====
def on_visibility_update():
    for key, meta in GUI_SCHEMA.items():
        if "visible_if" not in meta:
            continue

        controller = meta["visible_if"]
        container = containers_map[key]

        if vars_map[controller].get():
            container.grid(row=0, column=1, padx=10, sticky="w")
        else:
            container.grid_remove()


# ===== Run =====
def update_ini_and_run():
    global process

    # 二重起動防止
    if process is not None and process.poll() is None:
        return

    config = load_ini()
    if "GUI" not in config:
        config["GUI"] = {}

    for key, meta in GUI_SCHEMA.items():
        if meta["type"] == "bool":
            config["GUI"][key] = str(vars_map[key].get()).lower()
        else:
            if meta.get("visible_if") and not vars_map[meta["visible_if"]].get():
                continue
            config["GUI"][key] = vars_map[key].get()

    save_ini(config)

    # ★ PowerShell 経由で exe 起動（PIDを保持）
    process = subprocess.Popen(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            f"& '{EXE_PATH}'",
        ],
        shell=False,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
    )


# ===== Stop =====
def stop_process():
    global process

    if process is None:
        return

    if process.poll() is None:
        # ★ プロセスツリーごと確実に終了
        subprocess.run(
            [
                "taskkill",
                "/PID",
                str(process.pid),
                "/T",  # 子プロセス含む
                "/F",  # 強制終了
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    process = None


# ===== GUI =====
root = tk.Tk()
root.title("GUI << ping logger >>")
root.geometry("560x220")
root.configure(bg=BG_COLOR)

main_frame = tk.Frame(root, bg=BG_COLOR)
main_frame.pack(anchor="w", padx=20, pady=15)

current_row = 0

# ===== GUI生成 =====
for key, meta in GUI_SCHEMA.items():

    # --- bool（行の起点）---
    if meta["type"] == "bool":
        var = tk.BooleanVar()
        vars_map[key] = var

        row_frame = tk.Frame(main_frame, bg=BG_COLOR)
        row_frame.grid(row=current_row, column=0, sticky="w", pady=5)
        row_frames[key] = row_frame

        tk.Checkbutton(
            row_frame,
            text=meta["label"],
            variable=var,
            font=ui_font,
            command=on_visibility_update,
            bg=BG_COLOR,
            fg=FG_COLOR,
            activebackground=BG_COLOR,
            activeforeground=FG_COLOR,
            selectcolor=BG_COLOR,
        ).grid(row=0, column=0, sticky="w")

        current_row += 1

    # --- str ---
    else:
        var = tk.StringVar()
        vars_map[key] = var

        # visible_if がある場合 → 対応する bool 行の右側
        if "visible_if" in meta:
            parent = row_frames[meta["visible_if"]]
        else:
            parent = tk.Frame(main_frame, bg=BG_COLOR)
            parent.grid(row=current_row, column=0, sticky="w", pady=5)
            current_row += 1

        container = tk.Frame(parent, bg=BG_COLOR)
        container.grid(row=0, column=1, padx=10, sticky="w")

        tk.Label(
            container,
            text=f"{meta['label']}:",
            font=ui_font,
            bg=BG_COLOR,
            fg=FG_COLOR,
        ).pack(side=tk.LEFT)

        tk.Entry(
            container,
            width=40 if key == "temp_path" else 25,
            font=ui_font,
            textvariable=var,
            bg=ENTRY_BG,
            fg=FG_COLOR,
            insertbackground=FG_COLOR,
        ).pack(side=tk.LEFT, padx=5)

        containers_map[key] = container


# ===== Run / Stop ボタン（横並び）=====
btn_frame = tk.Frame(root, bg=BG_COLOR)
btn_frame.pack(pady=10)

tk.Button(
    btn_frame,
    text="RUN",
    command=update_ini_and_run,
    width=12,
    height=2,
    bg=BTN_BG,
    fg=FG_COLOR,
    activebackground="#555555",
    activeforeground=FG_COLOR,
).pack(side=tk.LEFT, padx=10)

tk.Button(
    btn_frame,
    text="STOP",
    command=stop_process,
    width=12,
    height=2,
    bg=STOP_BG,
    fg=FG_COLOR,
    activebackground="#cc5555",
    activeforeground=FG_COLOR,
).pack(side=tk.LEFT)


# ===== 初期値反映 =====
config = load_ini()

for key, meta in GUI_SCHEMA.items():
    if meta["type"] == "bool":
        vars_map[key].set(config.getboolean("GUI", key, fallback=False))
    else:
        vars_map[key].set(config.get("GUI", key, fallback=""))

on_visibility_update()

root.mainloop()
