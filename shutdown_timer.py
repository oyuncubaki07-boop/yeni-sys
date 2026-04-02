import os
import subprocess
import tkinter as tk
import winsound

def shutdown_timer(parameters=None, player=None, root=None) -> str:
    params = parameters or {}
    minutes = params.get("minutes", 0)
    action = params.get("action", "set").lower()
    
    if player: 
        player.write_log(f"SYS: ⏱️ Kapanma Zamanlayıcısı -> {action}")

    try:
        if action == "cancel" or action == "iptal":
            # Kapanmayı iptal et
            result = subprocess.run("shutdown /a", shell=True, capture_output=True, text=True)
            if "iptal edildi" in result.stdout.lower() or result.returncode == 0:
                return "Sistem kapanma zamanlayıcısı başarıyla iptal edildi patron."
            else:
                return "Şu anda aktif bir kapanma zamanlayıcısı bulunmuyor."

        if minutes > 0:
            seconds = int(minutes * 60)
            # Windows native shutdown timer
            os.system(f"shutdown /s /t {seconds}")
            
            if root:
                try:
                    hud = tk.Toplevel(root)
                    hud.overrideredirect(True)
                    hud.attributes("-topmost", True, "-alpha", 0.95)
                    hud.geometry("350x80+10+10")
                    hud.configure(bg="#330000")
                    
                    tk.Label(hud, text="⚠️ SİSTEM KAPANMA AYARLANDI", font=("Courier", 11, "bold"), fg="#ff3333", bg="#330000").pack(pady=5)
                    tk.Label(hud, text=f"Bilgisayar {minutes} dakika sonra kapanacak.", font=("Courier", 9), fg="white", bg="#330000").pack()
                    
                    winsound.Beep(700, 300)
                    root.after(5000, lambda: hud.destroy() if hud.winfo_exists() else None)
                except Exception as e:
                    if player: player.write_log(f"SYS: Shutdown HUD hatası: {e}")
                    
            return f"Sistem {minutes} dakika sonra tamamen kapatılacak şekilde programlandı."
        else:
            return "Geçerli bir süre belirtilmedi. Lütfen kaç dakika sonra kapanacağını söyleyin."

    except Exception as exc:
        if player: player.write_log(f"SYS: Kapanma zamanlayıcı hatası: {exc}")
        return "Bilgisayarı kapatma protokolü ayarlanırken bir hata oluştu."