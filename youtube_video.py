import pywhatkit
import tkinter as tk
import winsound

def youtube_video(parameters=None, player=None, root=None, speak=None):
    params = parameters or {}
    query = params.get("query", "")
    
    try:
        if not query:
            return "Patron, YouTube'da ne açmamı istediğinizi belirtmediniz."
            
        if player: player.write_log(f"SYS: 🎵 YouTube'da aranıyor: {query}")
        
        # Fütüristik YouTube Bildirim Paneli
        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.9)
                hud.geometry("350x80+10+10")
                hud.configure(bg="#280000")
                tk.Label(hud, text="▶️ YOUTUBE BAĞLANTISI", font=("Courier", 12, "bold"), fg="#ff3333", bg="#280000").pack(pady=5)
                tk.Label(hud, text=f"Aranıyor: {query[:25]}...", font=("Courier", 10), fg="white", bg="#280000").pack()
                winsound.Beep(500, 200)
                root.after(4000, hud.destroy)
            except: pass
            
        # pywhatkit ile videoyu aç (Hata yakalama kalkanı içinde)
        pywhatkit.playonyt(query)
        return f"YouTube'da {query} açılıyor patron. İyi seyirler."
        
    except Exception as e:
        return f"YouTube modülünde bir sorun oluştu, bağlantı kurulamadı patron: {str(e)}"