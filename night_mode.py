import pyautogui
import tkinter as tk
import winsound

def night_mode(parameters=None, player=None, root=None):
    if player: player.write_log("SYS: 🦇 Gece Kuşu protokolü başlatılıyor...")
    # Sesi sıfırla ve %12'ye (çok kısık) ayarla
    for _ in range(50): pyautogui.press("volumedown")
    for _ in range(6): pyautogui.press("volumeup")
    
    if root:
        hud = tk.Toplevel(root)
        hud.overrideredirect(True)
        hud.attributes("-topmost", True, "-alpha", 0.85)
        hud.geometry("300x80+10+10")
        hud.configure(bg="#000000") # Tam siyah
        tk.Label(hud, text="🦇 GECE KUŞU PROTOKOLÜ", font=("Courier", 11, "bold"), fg="#6666ff", bg="#000000").pack(pady=5)
        tk.Label(hud, text="Sistem tamamen sessize alındı.", font=("Courier", 9), fg="gray", bg="#000000").pack()
        winsound.Beep(400, 100)
        root.after(4000, hud.destroy)
        
    return "Gece moduna geçildi patron. Çevreyi rahatsız etmemek için minimum ses seviyesindeyim."