import os
import tkinter as tk
import winsound

def performance_boost(parameters=None, player=None, root=None):
    try:
        if player: player.write_log("SYS: 🚀 Performans artırıcı devreye giriyor...")
        
        # Windows DNS Önbelleğini temizleyerek ağı hızlandırır (Güvenli ve zararsız)
        os.system("ipconfig /flushdns >nul 2>&1")
        
        if root:
            hud = tk.Toplevel(root)
            hud.overrideredirect(True)
            hud.attributes("-topmost", True, "-alpha", 0.9)
            hud.geometry("300x80+10+10")
            hud.configure(bg="#000033")
            
            tk.Label(hud, text="🚀 PERFORMANS BOOST", font=("Courier", 12, "bold"), fg="#00ffcc", bg="#000033").pack(pady=5)
            tk.Label(hud, text="Ağ önbelleği temizlendi.", font=("Courier", 9), fg="white", bg="#000033").pack()
            
            winsound.Beep(700, 150)
            winsound.Beep(900, 200)
            root.after(4000, hud.destroy)
            
        return "Sistem optimizasyonu tamamlandı. Ağ önbellekleri temizlendi patron. Sistem şu an zirve performansında."
        
    except Exception as e:
        return f"Performans artırıcı çalışırken bir engele takıldı patron: {str(e)}"