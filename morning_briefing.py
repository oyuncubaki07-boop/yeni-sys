import datetime
import time
import tkinter as tk
import psutil
import winsound

def morning_briefing(parameters=None, player=None, root=None):
    try:
        if player: player.write_log("SYS: 🌅 Sabah protokolü başlatılıyor...")
        
        # Zaman ve Sistem Verileri
        now = datetime.datetime.now()
        saat = now.strftime("%H:%M")
        tarih = now.strftime("%d/%m/%Y")
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        
        # Ekrana Şık Bir Günaydın Paneli (HUD) Çıkar
        if root:
            hud = tk.Toplevel(root)
            hud.overrideredirect(True)
            hud.attributes("-topmost", True, "-alpha", 0.9)
            hud.geometry("400x150+10+10")
            hud.configure(bg="#001a33")
            
            tk.Label(hud, text="🌅 GÜNAYDIN PATRON", font=("Courier", 16, "bold"), fg="#ffcc00", bg="#001a33").pack(pady=10)
            tk.Label(hud, text=f"Saat: {saat} | Tarih: {tarih}", font=("Courier", 11), fg="white", bg="#001a33").pack()
            tk.Label(hud, text=f"Sistem Durumu: CPU %{cpu} | RAM %{ram}", font=("Courier", 10), fg="#00ffff", bg="#001a33").pack(pady=5)
            
            winsound.Beep(500, 300)
            root.after(6000, hud.destroy) # 6 saniye sonra ekrandan kaybolur
            
        return f"Günaydın patron. Saat {saat}. Sistemler aktif ve emrinize amade. İşlemci yükümüz yüzde {cpu}. Bugün sizin için ne yapabilirim?"
        
    except Exception as e:
        return f"Sabah raporu hazırlanırken ufak bir pürüz çıktı patron: {str(e)}"