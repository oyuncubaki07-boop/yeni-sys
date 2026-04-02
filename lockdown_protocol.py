import ctypes
import tkinter as tk
import winsound

def lockdown_protocol(parameters=None, player=None, root=None) -> str:
    params = parameters or {}
    level = params.get("level", "max").lower()
    
    if player: player.write_log("SYS: 🔒 KİLİT PROTOKOLÜ (LOCKDOWN) BAŞLATILIYOR!")
    
    try:
        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.95)
                hud.geometry("400x100+10+10")
                hud.configure(bg="#660000")
                
                tk.Label(hud, text="🛑 LOCKDOWN PROTOKOLÜ AKTİF", font=("Courier", 14, "bold"), fg="white", bg="#660000").pack(pady=10)
                tk.Label(hud, text="Sistem kilitleniyor...", font=("Courier", 10), fg="#ffcccc", bg="#660000").pack()
                
                winsound.Beep(1200, 300)
                winsound.Beep(1000, 300)
                winsound.Beep(800, 500)
                
                root.after(3000, lambda: hud.destroy() if hud.winfo_exists() else None)
            except Exception:
                pass
                
        # Windows Workstation Kilitleme API'si (Win + L)
        # Bu işlem bilgisayarı parola ekranına atar, verilerini korur.
        ctypes.windll.user32.LockWorkStation()
        
        return "Sistem başarıyla kilitlendi. Güvenlik maksimum seviyede patron."
        
    except Exception as exc:
        if player: player.write_log(f"SYS: Kilitlenme hatası: {exc}")
        return "Sistemi kilitlerken bir hata ile karşılaştım."