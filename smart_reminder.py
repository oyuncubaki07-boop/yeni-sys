import time
import threading
import tkinter as tk
import winsound

def _reminder_thread(minutes, message, root, player):
    # Arka planda sessizce bekle
    time.sleep(minutes * 60)
    
    if player: player.write_log(f"⏰ HATIRLATMA ZAMANI: {message}")
    
    # Ekrana fırlayan fütüristik alarm HUD'ı
    if root:
        hud = tk.Toplevel(root)
        hud.overrideredirect(True)
        hud.attributes("-topmost", True, "-alpha", 0.95)
        hud.geometry("400x120+10+10")
        hud.configure(bg="#26004d") # Koyu mor / alarm rengi
        
        tk.Label(hud, text="⏰ ZAMAN DOLDU PATRON", font=("Courier", 12, "bold"), fg="#ff99ff", bg="#26004d").pack(pady=10)
        tk.Label(hud, text=message.upper(), font=("Courier", 10), fg="white", bg="#26004d", wraplength=380).pack()
        
        # 3 kere dikkat çekici bip sesi
        for _ in range(3):
            winsound.Beep(1500, 300)
            time.sleep(0.1)
            
        root.after(8000, hud.destroy) # 8 saniye ekranda kalır

def set_reminder(parameters=None, player=None, root=None):
    params = parameters or {}
    minutes = params.get("minutes", 1)
    message = params.get("message", "Bir hatırlatmanız var.")
    
    if player: player.write_log(f"SYS: {minutes} dakika için zamanlayıcı kuruldu.")
    
    # Sistemin donmaması için arka planda (thread) çalıştırıyoruz
    threading.Thread(target=_reminder_thread, args=(minutes, message, root, player), daemon=True).start()
    
    return f"{minutes} dakika sonrasına saatimi kurdum patron. Size '{message}' konusunu hatırlatacağım."