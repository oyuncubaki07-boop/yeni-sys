import os
import time
import threading
import tkinter as tk
import winsound

def _record_sequence(player, root):
    try:
        import pyautogui
        save_dir = "hafiza_kayitlar"
        
        # Klasör yoksa J.A.R.V.I.S. kendi kendine oluşturur
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
            
        for i in range(3): # 1 saniye arayla 3 seri görüntü yakala
            filename = os.path.join(save_dir, f"kayit_{int(time.time())}_{i}.png")
            pyautogui.screenshot(filename)
            winsound.Beep(900, 100) # Deklanşör hissi
            time.sleep(1)
            
        if player: player.write_log("SYS: 🎥 Gölge Kayıt başarıyla tamamlandı.")
        
        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.9)
                hud.geometry("300x80+10+10")
                hud.configure(bg="#001a33")
                tk.Label(hud, text="🎥 GÖLGE KAYIT TAMAM", font=("Courier", 12, "bold"), fg="#00ccff", bg="#001a33").pack(pady=5)
                tk.Label(hud, text="Seri görüntüler hafızaya alındı.", font=("Courier", 9), fg="white", bg="#001a33").pack()
                winsound.Beep(600, 300)
                root.after(4000, hud.destroy)
            except: pass
            
    except Exception as e:
        if player: player.write_log(f"SYS: Gölge Kayıt Hatası: {str(e)}")

def shadow_record(parameters=None, player=None, root=None):
    try:
        if player: player.write_log("SYS: 🎥 Gölge Kayıt başlatılıyor...")
        winsound.Beep(400, 150)
        
        # Sistemi dondurmamak için ekran görüntüsü alma işlemini Thread'e atıyoruz
        threading.Thread(target=_record_sequence, args=(player, root), daemon=True).start()
        
        return "Gölge kayıt protokolü devrede patron. Ekranın seri fotoğraflarını çekip güvenli klasöre kilitliyorum."
        
    except Exception as e:
        return f"Gölge kayıt başlatılamadı: {str(e)}"