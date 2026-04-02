import threading
import time
import tkinter as tk
import winsound
import datetime

def _reminder_thread(delay_seconds: int, message: str, root, player):
    """Arka planda uyuyan ve zamanı gelince tetiklenen iş parçacığı"""
    time.sleep(delay_seconds)
    
    if player: 
        player.write_log(f"SYS: ⏰ HATIRLATMA: {message}")
        
    if root:
        try:
            # Güvenli thread-safe UI tetiklemesi
            root.after(0, lambda: _show_reminder_hud(message, root))
        except Exception:
            pass

def _show_reminder_hud(message: str, root):
    try:
        hud = tk.Toplevel(root)
        hud.overrideredirect(True)
        hud.attributes("-topmost", True, "-alpha", 0.95)
        hud.geometry("400x100+10+10")
        hud.configure(bg="#001a33")
        
        tk.Label(hud, text="⏰ HATIRLATICI", font=("Courier", 12, "bold"), fg="#00ccff", bg="#001a33").pack(pady=5)
        tk.Label(hud, text=message, font=("Courier", 10), fg="white", bg="#001a33", wraplength=380).pack()
        
        # Dikkat çekici alarm sesi
        for _ in range(3):
            winsound.Beep(800, 200)
            time.sleep(0.1)
            
        root.after(8000, lambda: hud.destroy() if hud.winfo_exists() else None)
    except Exception:
        pass

def reminder(parameters=None, response=None, player=None, root=None) -> str:
    params = parameters or {}
    message = params.get("message", "Süresi dolmuş hatırlatıcı.")
    minutes = params.get("minutes", 0)
    
    if player: player.write_log("SYS: ⏰ Yeni hatırlatıcı ayarlanıyor...")
    
    try:
        # Eğer spesifik saat verilmemiş sadece dakika verilmişse
        if minutes > 0:
            delay = int(minutes * 60)
            threading.Thread(target=_reminder_thread, args=(delay, message, root, player), daemon=True).start()
            return f"Tamamdır patron, {minutes} dakika sonra size '{message}' konusunu hatırlatacağım."
        
        return "Hatırlatıcı için geçerli bir süre (dakika) belirtmelisiniz."
        
    except Exception as exc:
        if player: player.write_log(f"SYS: Hatırlatıcı hatası: {exc}")
        return "Hatırlatıcı kurulamadı."