import psutil
import tkinter as tk

def system_status(parameters=None, player=None, speak=None) -> str:
    if player: 
        player.write_log("SYS: 📊 Sistem monitörü analiz yapıyor...")

    try:
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        report = f"CPU: %{cpu} | RAM: %{ram.percent} | Disk: %{disk.percent}"

        # Arayüz açıkken çalışan, şık ve geçici bilgilendirme panosu
        if player and hasattr(player, "root") and player.root:
            try:
                hud = tk.Toplevel(player.root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.9)
                hud.geometry("350x90+10+10")
                hud.configure(bg="#001133")

                tk.Label(hud, text="📊 SİSTEM DURUMU", font=("Courier", 12, "bold"), fg="#00ccff", bg="#001133").pack(pady=5)
                tk.Label(hud, text=report, font=("Courier", 10), fg="white", bg="#001133").pack()

                player.root.after(4000, lambda: hud.destroy() if hud.winfo_exists() else None)
            except Exception as e:
                player.write_log(f"SYS: Monitör HUD hatası: {e}")

        return f"Sistem Durumu Raporu: İşlemci kullanımı yüzde {cpu}, RAM kullanımı yüzde {ram.percent}. Tüm çekirdekler stabil durumda patron."
    except Exception as e:
        if player: player.write_log(f"SYS: Sistem durum hatası: {e}")
        return "Sensörlerden sistem verilerini okurken bir hata oluştu."