import os
import webbrowser
import time
import tkinter as tk
import winsound

def auto_pilot(parameters=None, player=None, root=None):
    if player: player.write_log("SYS: 🚀 Otomatik Pilot devrede. İş akışı başlatılıyor...")
    
    # 1. Bildirim Paneli (HUD)
    if root:
        hud = tk.Toplevel(root)
        hud.overrideredirect(True)
        hud.attributes("-topmost", True, "-alpha", 0.9)
        hud.geometry("350x80+10+10")
        hud.configure(bg="#001a00")
        tk.Label(hud, text="🚀 AUTO-PILOT DEVREDE", font=("Courier", 12, "bold"), fg="#00ff00", bg="#001a00").pack(pady=5)
        tk.Label(hud, text="Sistemler hazırlanıyor...", font=("Courier", 9), fg="white", bg="#001a00").pack()
        winsound.Beep(500, 200)
        winsound.Beep(800, 200)
        root.after(4000, hud.destroy)

    # 2. İş Akışı (Tarayıcı ve Programlar)
    try:
        # Opera'yı başlat
        os.system("start opera")
        time.sleep(2)
        
        # Sık kullanılan sekmeleri aç
        webbrowser.open("https://github.com")
        time.sleep(1)
        webbrowser.open("https://chat.openai.com")
        
    except Exception as e:
        if player: player.write_log(f"SYS: Hata: {str(e)}")

    return "Otomatik pilot işlemi tamamlandı patron. Gerekli sistemler ve sekmeler açıldı."