import tkinter as tk
import winsound

def read_aloud(parameters=None, player=None, root=None):
    try:
        if not root:
            return "Arayüz bağlantısı bulunamadığı için panoyu okuyamıyorum patron."
            
        if player: player.write_log("SYS: 🗣️ Dış ses ve diktasyon başlatılıyor...")
        
        # Panodan veriyi güvenli çekme kalkanı
        try:
            metin = root.clipboard_get()
        except tk.TclError:
            return "Patron, panoda okunacak bir metin bulamadım. Kopyaladığınız şey bir dosya veya resim olabilir."
            
        if not metin.strip():
            return "Panodaki metin tamamen boş."
            
        # Şık Okuma Paneli
        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.9)
                hud.geometry("350x80+10+10")
                hud.configure(bg="#331a00") # Koyu turuncu/kahverengi tema
                tk.Label(hud, text="🗣️ DİKTASYON DEVREDE", fg="#ff9933", bg="#331a00", font=("Courier", 12, "bold")).pack(pady=5)
                tk.Label(hud, text="Panodaki metin seslendiriliyor...", fg="white", bg="#331a00", font=("Courier", 9)).pack()
                winsound.Beep(500, 200)
                root.after(4000, hud.destroy)
            except: pass
            
        # Çok uzun metinlerin yapay zekayı kitlemesini engelleme (Sınır: 500 Karakter)
        okunacak = metin[:500]
        if len(metin) > 500:
            okunacak += "... (Metnin devamı çok uzun olduğu için burada kesiyorum patron.)"
            
        return f"Panodaki metni okuyorum: {okunacak}"
        
    except Exception as e:
        return f"Diktasyon modülünde beklenmedik bir sistem hatası: {str(e)}"