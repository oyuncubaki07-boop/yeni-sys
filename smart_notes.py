import os
import datetime
import tkinter as tk
import winsound

def take_note(parameters=None, player=None, root=None):
    params = parameters or {}
    note_text = params.get("note_text", "")
    
    try:
        if not note_text:
            return "Patron, neyi not almam gerektiğini söylemediniz."
            
        if player: player.write_log("SYS: 📝 Akıllı not kaydediliyor...")
        
        # Güvenli kayıt klasörü oluştur (Eğer yoksa kendi kendine açar)
        notes_dir = "hafiza_notlar"
        if not os.path.exists(notes_dir):
            os.makedirs(notes_dir)
            
        # Benzersiz tarih-saat isimli dosya oluştur
        filename = f"not_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = os.path.join(notes_dir, filename)
        
        # UTF-8 ile Türkçe karakter destekli kayıt
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(note_text)
            
        # Yeşil onay HUD paneli
        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.9)
                hud.geometry("350x80+10+10")
                hud.configure(bg="#002b00")
                tk.Label(hud, text="📝 NOT KAYDEDİLDİ", font=("Courier", 12, "bold"), fg="#00ff00", bg="#002b00").pack(pady=5)
                tk.Label(hud, text=f"Dosya: {filename}", font=("Courier", 9), fg="white", bg="#002b00").pack()
                winsound.Beep(700, 150)
                root.after(4000, hud.destroy)
            except: pass
            
        return "Söylediklerinizi güvenli hafızama kalıcı olarak not aldım patron."
        
    except Exception as e:
        return f"Not alma işleminde beklenmedik bir hata oluştu: {str(e)}"