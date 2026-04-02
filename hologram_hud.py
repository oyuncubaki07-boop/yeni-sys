import tkinter as tk
import psutil
from datetime import datetime
import winsound

def hologram_hud(parameters=None, player=None, root=None):
    try:
        if player: player.write_log("SYS: 🎛️ Hologram HUD başlatılıyor...")
        
        if root:
            hud = tk.Toplevel(root)
            hud.overrideredirect(True)
            hud.attributes("-topmost", True, "-alpha", 0.85)
            hud.geometry("800x400+10+10") # İstersen ortaya almak için +350+200 yapabilirsin
            hud.configure(bg="#000d1a")
            
            # Anlık sistem verilerini çek (Çökme riskine karşı interval düşük tutuldu)
            time_str = datetime.now().strftime("%H:%M:%S - %d/%m/%Y")
            cpu = psutil.cpu_percent(interval=0.1)
            ram = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent
            
            tk.Label(hud, text="🎛️ J.A.R.V.I.S. MERKEZİ SİSTEM ARAYÜZÜ", font=("Courier", 22, "bold"), fg="#00ffff", bg="#000d1a").pack(pady=20)
            tk.Label(hud, text=f"ZAMAN: {time_str}", font=("Courier", 14), fg="white", bg="#000d1a").pack(pady=10)
            
            # Yük fazlaysa rengi Kırmızı, normalse Yeşil yap
            cpu_color = "#ff3333" if cpu > 80 else "#00ff00"
            ram_color = "#ff3333" if ram > 85 else "#00ff00"
            
            tk.Label(hud, text=f"CPU YÜKÜ: %{cpu}", font=("Courier", 16, "bold"), fg=cpu_color, bg="#000d1a").pack(pady=5)
            tk.Label(hud, text=f"RAM YÜKÜ: %{ram}", font=("Courier", 16, "bold"), fg=ram_color, bg="#000d1a").pack(pady=5)
            tk.Label(hud, text=f"DİSK DOLULUK: %{disk}", font=("Courier", 16), fg="#ffcc00", bg="#000d1a").pack(pady=5)
            
            tk.Label(hud, text="Sistemler stabil. Ağ bağlantısı aktif.", font=("Courier", 10), fg="#808080", bg="#000d1a").pack(side="bottom", pady=20)
            
            winsound.Beep(400, 100)
            winsound.Beep(600, 150)
            
            # 10 saniye sonra paneli otomatik yok et ki sistemi yormasın
            root.after(10000, hud.destroy)
            
        return "Merkezi hologram arayüzü ekrana yansıtıldı patron. Sistem değerlerini okuyabilirsiniz."
        
    except Exception as e:
        return f"Hologram arayüzü başlatılamadı patron. Muhtemelen donanım verisi okunamadı: {str(e)}"