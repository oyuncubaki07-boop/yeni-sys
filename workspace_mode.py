import os
import tkinter as tk
import winsound

def workspace_mode(parameters=None, player=None, root=None):
    if player: player.write_log("SYS: 🚀 Çalışma İstasyonu hazırlanıyor...")
    
    # Hızlı ve güvenli ana tarayıcıyı başlat
    os.system("start opera")
    
    if root:
        hud = tk.Toplevel(root)
        hud.overrideredirect(True)
        hud.attributes("-topmost", True, "-alpha", 0.9)
        hud.geometry("350x80+10+10")
        hud.configure(bg="#002b36") 
        
        tk.Label(hud, text="🚀 ÇALIŞMA İSTASYONU AKTİF", font=("Courier", 11, "bold"), fg="#2aa198", bg="#002b36").pack(pady=(10,0))
        tk.Label(hud, text="Opera başlatıldı. Sistem tasarımı için hazır.", font=("Courier", 9), fg="white", bg="#002b36").pack()
        
        winsound.Beep(900, 150); winsound.Beep(1200, 200)
        root.after(4000, hud.destroy)
        
    return "Çalışma ortamınız hazırlandı patron. Opera tarayıcısı kullanımınıza sunuldu, projeleriniz için hazırsınız."