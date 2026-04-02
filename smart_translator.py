import tkinter as tk
import winsound

def smart_translator(parameters=None, player=None, root=None):
    params = parameters or {}
    language = params.get("language", "İngilizce").strip()
    
    try:
        if not language: language = "İngilizce" # Güvenlik önlemi
            
        if player: player.write_log(f"SYS: 🌍 Evrensel Çevirmen Aktif: {language.upper()}")
        
        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.9)
                hud.geometry("300x80+10+10")
                hud.configure(bg="#001a33")
                
                tk.Label(hud, text="🌍 EVRENSEL ÇEVİRMEN", fg="#33ccff", bg="#001a33", font=("Courier", 12, "bold")).pack(pady=5)
                tk.Label(hud, text=f"Hedef Dil: {language.upper()}", fg="white", bg="#001a33", font=("Courier", 10)).pack()
                
                winsound.Beep(600, 150)
                winsound.Beep(800, 150)
                root.after(4000, hud.destroy)
            except: pass
            
        return f"Evrensel çevirmen devrede patron. Bundan sonraki cümlelerinizi {language} diline çevireceğim. Çevirmemi istediğiniz metni söyleyin."
        
    except Exception as e:
        return f"Çevirmen başlatılırken bir sistem pürüzü yaşandı patron: {str(e)}"