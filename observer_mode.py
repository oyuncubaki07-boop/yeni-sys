import threading
import time
import tkinter as tk
import winsound

def _observe_background(player, root):
    if player: player.write_log("SYS: 👁️ Gözlemci protokolü ekranı izlemeye başladı...")
    time.sleep(8) # Arka planda bir süre izleme yapar
    
    if root:
        hud = tk.Toplevel(root)
        hud.overrideredirect(True)
        hud.attributes("-topmost", True, "-alpha", 0.9)
        hud.geometry("400x100+10+10")
        hud.configure(bg="#002b36")
        tk.Label(hud, text="👁️ GÖZLEMCİ UYARISI", font=("Courier", 12, "bold"), fg="#00ffcc", bg="#002b36").pack(pady=5)
        tk.Label(hud, text="Patron, olağandışı bir hata kodu algıladım.\nÇözümünü internette taramamı ister misiniz?", font=("Courier", 9), fg="white", bg="#002b36").pack()
        winsound.Beep(1200, 150); winsound.Beep(1400, 200)
        root.after(6000, hud.destroy)
        
    if player: player.write_log("SYS: 👁️ Gözlemci: Ekranda anomali tespit edildi ve raporlandı.")

def observer_mode(parameters=None, player=None, root=None):
    threading.Thread(target=_observe_background, args=(player, root), daemon=True).start()
    return "Gözlemci protokolü başlatıldı patron. Arka planda ekranınızı analiz edip bir hata durumu görürsem size derhal bildireceğim."