
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import threading
import sys
import os

root = tk.Tk()
root.title("anoll ide")
root.geometry("900x600")

interpreter = None
process = None
current_file = None


toolbar = ttk.Frame(root, padding=5)
toolbar.pack(fill="x")


editor_frame = ttk.LabelFrame(root, text="A-Noll Code")
editor_frame.pack(fill="both", expand=True, padx=8, pady=5)

editor = tk.Text(
    editor_frame,
    font=("Consolas", 12),
    undo=True,
    wrap="none"
)
editor.pack(fill="both", expand=True)


output_frame = ttk.LabelFrame(root, text="Output / Log")
output_frame.pack(fill="both", expand=True, padx=8, pady=5)

output = tk.Text(
    output_frame,
    height=10,
    font=("Consolas", 10),
    state="disabled"
)
output.pack(fill="both", expand=True)


def log(text):
    output.config(state="normal")
    output.insert("end", str(text) + "\n")
    output.see("end")
    output.config(state="disabled")


def open_file():
    global current_file

    path = filedialog.askopenfilename(
        filetypes=[("A-Noll files", "*.anoll *.atl"),
                   ("All files", "*.*")]
    )

    if path:
        current_file = path

        with open(path, "r", encoding="utf-8") as f:
            editor.delete("1.0", "end")
            editor.insert("1.0", f.read())


def save_file():
    global current_file

    if not current_file:
        current_file = filedialog.asksaveasfilename(
            defaultextension=".anoll",
            filetypes=[("A-Noll files", "*.anoll")]
        )

    if current_file:
        with open(current_file, "w", encoding="utf-8") as f:
            f.write(editor.get("1.0", "end-1c"))

        log("File saved: " + current_file)


def choose_interpreter():
    global interpreter

    interpreter = filedialog.askopenfilename(
        filetypes=[("Python files", "*.py")]
    )

    if interpreter:
        log("Interpreter selected: " + interpreter)


def read_output(p):
    for line in p.stdout:
        root.after(0, log, line.rstrip())

    code = p.wait()
    root.after(0, log, f"Program finished. Exit code: {code}")
    root.after(0, run_button.config, {"state": "normal"})
    root.after(0, stop_button.config, {"state": "disabled"})


def run_program():
    global process

    if process and process.poll() is None:
        log("Program is already running.")
        return

    if not interpreter:
        messagebox.showwarning(
            "A-Noll",
            "Select your A-Noll interpreter first."
        )
        return

    save_file()

    if not current_file:
        return

    output.config(state="normal")
    output.delete("1.0", "end")
    output.config(state="disabled")

    log("Starting A-Noll...")

    try:
        process = subprocess.Popen(
            [sys.executable, interpreter, current_file],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        run_button.config(state="disabled")
        stop_button.config(state="normal")

        threading.Thread(
            target=read_output,
            args=(process,),
            daemon=True
        ).start()

    except Exception as e:
        log("ERROR: " + str(e))


def stop_program():
    if process and process.poll() is None:
        process.terminate()
        log("Stopping program...")



ttk.Button(
    toolbar, text="Open",
    command=open_file
).pack(side="left", padx=3)

ttk.Button(
    toolbar, text="Save",
    command=save_file
).pack(side="left", padx=3)

ttk.Button(
    toolbar, text="Select Interpreter",
    command=choose_interpreter
).pack(side="left", padx=3)

run_button = ttk.Button(
    toolbar, text="Run",
    command=run_program
)
run_button.pack(side="left", padx=3)

stop_button = ttk.Button(
    toolbar, text="Stop",
    command=stop_program,
    state="disabled"
)
stop_button.pack(side="left", padx=3)

root.mainloop()
