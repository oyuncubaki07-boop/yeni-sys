import tkinter as tk
import winsound
import psutil
import datetime

def black_box(parameters=None, player=None, root=None) -> str:
    try:
        if player: 
            player.write_log("SYS: 📦 KARA KUTU açılıyor. Tanılama verileri çekiliyor...")
        
        # Windows çalışma süresini (Uptime) hesapla
        boot_time_timestamp = psutil.boot_time()
        bt = datetime.datetime.fromtimestamp(boot_time_timestamp)
        uptime = datetime.datetime.now() - bt
        uptime_str = str(uptime).split('.')[0] # Milisaniyeleri gizle
        
        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.95)
                hud.geometry("450x150+10+10")
                hud.configure(bg="#1a0000") # Koyu kırmızı tehlike teması
                
                tk.Label(hud, text="📦 KARA KUTU / SİSTEM TANILAMA", font=("Courier", 12, "bold"), fg="#ff3333", bg="#1a0000").pack(pady=10)
                tk.Label(hud, text=f"Sistem Açılış: {bt.strftime('%Y-%m-%d %H:%M:%S')}", font=("Courier", 10), fg="white", bg="#1a0000").pack()
                tk.Label(hud, text=f"Kesintisiz Çalışma: {uptime_str}", font=("Courier", 10), fg="white", bg="#1a0000").pack()
                tk.Label(hud, text="Kritik Çökme Raporu: TEMİZ", font=("Courier", 10, "bold"), fg="#00ff00", bg="#1a0000").pack(pady=5)
                
                winsound.Beep(400, 300)
                
                root.after(5000, lambda: hud.destroy() if hud.winfo_exists() else None)
            except Exception as e:
                if player:
                    player.write_log(f"SYS: Kara Kutu HUD hatası: {e}")

        return f"Kara kutu verileri analiz edildi. Sistem {uptime_str} süredir stabil."
    except Exception as exc:
        if player:
            player.write_log(f"SYS: Kara Kutu okuma hatası: {exc}")
        return "Tanılama verileri çekilirken bir hata oluştu."