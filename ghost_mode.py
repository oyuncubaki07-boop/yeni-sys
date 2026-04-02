import pyautogui
import os
import time
import tkinter as tk
import winsound

def ghost_mode(parameters=None, player=None, root=None):
    params = parameters or {}
    action = params.get("action", "activate").lower()
    
    try:
        if action == "activate" or action == "aç" or action == "başlat":
            if player: player.write_log("SYS: 👻 PROTOKOL HAYALET DEVREDE.")
            
            # Ses kontrolü (Hata yakalama eklendi)
            try:
                for _ in range(50): pyautogui.press("volumedown") # Önce sıfırla
                for _ in range(12): pyautogui.press("volumeup")   # Güvenli seviye
            except Exception as e:
                if player: player.write_log(f"SYS: Ses ayarı yapılamadı: {e}")
            
            # Tüm pencereleri anında masaüstüne indir
            pyautogui.hotkey('win', 'd')
            time.sleep(0.5)
            
            # Kamuflaj: Opera'yı aç (Eğer yoksa Chrome dener)
            try:
                if os.system("start opera") != 0:
                    os.system("start chrome")
            except: pass
            
            # Fütüristik onay ekranı
            if root:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.8)
                hud.geometry("250x50+10+10")
                hud.configure(bg="#00050a")
                tk.Label(hud, text="🕵️ GİZLİLİK SAĞLANDI", font=("Courier", 11, "bold"), fg="#00e6e6", bg="#00050a").pack(expand=True)
                winsound.Beep(500, 150)
                root.after(3000, hud.destroy)
                
            return "Hayalet protokolü aktif. Ekran temizlendi, sesler güvenli seviyeye çekildi ve kamuflaj sağlandı patron."

        else:
            return "Hayalet modu devre dışı bırakılıyor."
            
    except Exception as e:
        return f"Hayalet modunda beklenmedik bir hata oluştu patron: {str(e)}"