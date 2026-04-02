import tkinter as tk
from datetime import datetime
import winsound

def show_welcome_hologram(parent_root):
    splash = tk.Toplevel(parent_root)
    splash.overrideredirect(True)
    splash.attributes("-topmost", True)
    splash.attributes("-alpha", 0.0)
    splash.configure(bg="#000814")
    
    w, h = 400, 180
    sw, sh = splash.winfo_screenwidth(), splash.winfo_screenheight()
    splash.geometry(f"{w}x{h}+{(sw//2)-(w//2)}+{(sh//2)-(h//2)}")
    
    hour = datetime.now().hour
    if 5 <= hour < 12: greeting = "GÜNAYDIN EFENDİM 👋"
    elif 12 <= hour < 18: greeting = "TÜNAYDIN EFENDİM 👋"
    elif 18 <= hour < 22: greeting = "İYİ AKŞAMLAR EFENDİM 👋"
    else: greeting = "İYİ GECELER EFENDİM 👋"

    tk.Label(splash, text="J.A.R.V.I.S. MARK-XXX", font=("Courier", 10), bg="#000814", fg="gray").pack(pady=(20,0))
    tk.Label(splash, text=greeting, font=("Courier", 16, "bold"), bg="#000814", fg="#00e6e6", pady=20).pack(expand=True)
    
    # Ses Efekti (Dijital uyanış)
    winsound.Beep(2000, 50); winsound.Beep(2500, 50)

    def fade_in():
        alpha = splash.attributes("-alpha")
        if alpha < 0.9:
            alpha += 0.05
            splash.attributes("-alpha", alpha)
            splash.after(20, fade_in)

    fade_in()
    splash.after(5000, splash.destroy)