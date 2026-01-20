import tkinter as tk
from tkinter.scrolledtext import ScrolledText
import threading
import datetime
import sys
import requests
from io import BytesIO
from PIL import Image, ImageTk, ImageSequence

from Jarvis import JarvisAssistant

# ================= CONFIG =================
CREATOR = "Shiva Abhigna"
GIF_BG_URL = "https://raw.githubusercontent.com/Gladiator07/JARVIS/master/Jarvis/utils/images/initiating.gif"

# ================= INIT =================
assistant = JarvisAssistant()
running_event = threading.Event()
mic_thread = None

# ================= IMAGE =================
def load_gif_frames(url, size):
    frames = []
    r = requests.get(url, timeout=10)
    gif = Image.open(BytesIO(r.content))
    for frame in ImageSequence.Iterator(gif):
        frame = frame.resize(size)
        frames.append(ImageTk.PhotoImage(frame))
    return frames

# ================= VOICE =================
def speak(text):
    if running_event.is_set():
        assistant.tts(text)
    log(f"Jarvis: {text}")

def log(text):
    console.insert(tk.END, text + "\n")
    console.see(tk.END)

def clean(cmd):
    for w in ("hey jarvis", "jarvis"):
        cmd = cmd.lower().replace(w, "")
    return cmd.strip()

# ================= CORE LOOP =================
def jarvis_loop():
    speak("Jarvis is online")

    while running_event.is_set():

        # 🔑 Short listen cycle — STOP works
        try:
            command = assistant.mic_input()
        except Exception:
            continue

        # STOP immediately after listen
        if not running_event.is_set():
            break

        if not isinstance(command, str):
            continue

        command = clean(command)
        if not command:
            continue

        log(f"You: {command}")

        if "time" in command:
            speak(assistant.tell_time())

        elif "date" in command:
            speak(assistant.tell_me_date())

        elif "open" in command:
            target = command.replace("open", "").strip()
            speak(f"Opening {target}")
            assistant.website_opener(target)

        elif "joke" in command:
            speak(assistant.tell_me_joke())

        elif "bye" in command or "offline" in command:
            speak("Going offline")
            stop_jarvis()
            break

# ================= CONTROLS =================
def start_jarvis():
    global mic_thread
    if running_event.is_set():
        return

    running_event.set()
    status_lbl.config(text="Status: Online", fg="lime")

    mic_thread = threading.Thread(target=jarvis_loop, daemon=True)
    mic_thread.start()

def stop_jarvis():
    running_event.clear()
    status_lbl.config(text="Status: Offline", fg="red")

# ================= GUI =================
root = tk.Tk()
root.title("JARVIS AI ASSISTANT")
root.geometry("900x600")
root.configure(bg="black")

# ----- BACKGROUND GIF -----
frames = load_gif_frames(GIF_BG_URL, (900, 600))
bg_label = tk.Label(root, bg="black")
bg_label.place(x=0, y=0, relwidth=1, relheight=1)
bg_index = 0

def animate_bg():
    global bg_index
    bg_label.config(image=frames[bg_index])
    bg_index = (bg_index + 1) % len(frames)
    root.after(90, animate_bg)

animate_bg()

# ----- OVERLAY -----
overlay = tk.Frame(root, bg="black")
overlay.place(relwidth=1, relheight=1)

tk.Label(
    overlay, text="J.A.R.V.I.S",
    font=("Arial", 26, "bold"),
    fg="cyan", bg="black"
).pack(pady=(20, 0))

tk.Label(
    overlay, text=f"Created by {CREATOR}",
    font=("Arial", 11),
    fg="white", bg="black"
).pack()

status_lbl = tk.Label(
    overlay, text="Status: Offline",
    font=("Arial", 12),
    fg="red", bg="black"
)
status_lbl.pack(pady=5)

time_lbl = tk.Label(
    overlay, font=("Consolas", 14),
    fg="cyan", bg="black"
)
time_lbl.pack()

def update_time():
    time_lbl.config(text=datetime.datetime.now().strftime("%Y-%m-%d   %H:%M:%S"))
    root.after(1000, update_time)

update_time()

console = ScrolledText(
    overlay, width=110, height=14,
    bg="black", fg="white",
    insertbackground="white",
    font=("Consolas", 10)
)
console.pack(padx=15, pady=10)

btns = tk.Frame(overlay, bg="black")
btns.pack()

tk.Button(btns, text="START", width=14,
          bg="green", fg="white",
          command=start_jarvis).grid(row=0, column=0, padx=20)

tk.Button(btns, text="STOP", width=14,
          bg="red", fg="white",
          command=stop_jarvis).grid(row=0, column=1, padx=20)

def on_close():
    stop_jarvis()
    root.destroy()
    sys.exit()

root.protocol("WM_DELETE_WINDOW", on_close)
root.mainloop()
