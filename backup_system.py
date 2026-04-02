import os
import shutil
import datetime
import tkinter as tk
import winsound
import threading

def _do_backup(player, root):
    try:
        source_dir = os.getcwd() # J.A.R.V.I.S.'in çalıştığı ana klasör
        backup_dir = os.path.join(os.environ.get('USERPROFILE', 'C:\\'), 'Desktop', 'JARVIS_Yedekler')
        
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
            
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = os.path.join(backup_dir, f"JARVIS_Core_Backup_{timestamp}")
        
        # Tüm sistemi .zip olarak sıkıştır (Masaüstüne kaydeder, böylece döngüye girmez)
        shutil.make_archive(archive_name, 'zip', source_dir)
        
        if player: 
            player.write_log(f"SYS: 💾 Sistem başarıyla yedeklendi: {archive_name}.zip")
        
        if root:
            # İşlem bittiğinde güvenli yoldan ana thread'e bildirim yolla
            root.after(0, lambda: _show_backup_success(root))
            
    except Exception as e:
        if player: 
            player.write_log(f"SYS: Yedekleme Hatası: {e}")

def _show_backup_success(root):
    try:
        hud = tk.Toplevel(root)
        hud.overrideredirect(True)
        hud.attributes("-topmost", True, "-alpha", 0.9)
        hud.geometry("350x80+10+10")
        hud.configure(bg="#002b00") # Güvenli yeşil tema
        
        tk.Label(hud, text="💾 SİSTEM YEDEKLENDİ", font=("Courier", 12, "bold"), fg="#00ff00", bg="#002b00").pack(pady=5)
        tk.Label(hud, text="Hedef: Masaüstü/JARVIS_Yedekler", font=("Courier", 9), fg="white", bg="#002b00").pack()
        
        winsound.Beep(600, 150)
        winsound.Beep(800, 200)
        
        root.after(5000, lambda: hud.destroy() if hud.winfo_exists() else None)
    except Exception:
        pass

def backup_jarvis(parameters=None, player=None, root=None) -> str:
    try:
        if player: 
            player.write_log("SYS: 💾 Sistem yedekleme protokolü arka planda başlatılıyor...")
        winsound.Beep(500, 200)
        
        # Ana sistemi dondurmamak için yedeklemeyi arka planda yap
        backup_thread = threading.Thread(target=_do_backup, args=(player, root), daemon=True)
        backup_thread.start()
        
        return "Sistem yedekleme protokolü arka planda başlatıldı. Tamamlandığında bildireceğim patron."
    except Exception as exc:
        if player:
            player.write_log(f"SYS: Yedekleme başlatılamadı: {exc}")
        return "Yedekleme başlatılırken bir hata oluştu."