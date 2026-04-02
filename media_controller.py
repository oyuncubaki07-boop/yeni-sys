import pyautogui
import tkinter as tk
import winsound

def media_controller(parameters=None, player=None, root=None):
    params = parameters or {}
    command = params.get("command", "").lower()
    
    try:
        if player: player.write_log(f"SYS: 🎵 Medya Komutu Alındı: {command}")
        
        # Kelime yelpazesini genişlettik (Hangi dilde söylenirse söylensin anlar)
        actions = {
            "play": "playpause", "oynat": "playpause", "durdur": "playpause", "pause": "playpause",
            "next": "nexttrack", "geç": "nexttrack", "ileri": "nexttrack",
            "previous": "prevtrack", "geri": "prevtrack", "önceki": "prevtrack",
            "up": "volumeup", "aç": "volumeup", "arttır": "volumeup",
            "down": "volumedown", "kıs": "volumedown", "azalt": "volumedown",
            "mute": "volumemute", "sustur": "volumemute"
        }
        
        # Varsayılan tuş
        key = "playpause" 
        for k, v in actions.items():
            if k in command:
                key = v
                break
                
        # Sesi aç/kıs deniyorsa etkisi hissedilsin diye 5 kademe (10 birim) birden değiştirir
        try:
            if key in ["volumeup", "volumedown"]:
                for _ in range(5): pyautogui.press(key)
            else:
                pyautogui.press(key)
        except:
            pass # İşletim sistemi tuşa basmaya izin vermezse (örn. UAC ekranı) çökmeyi atla
        
        # Şık Medya Bildirim Paneli
        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.85)
                hud.geometry("250x60+10+10")
                hud.configure(bg="#2b002b") # Koyu mor medya teması
                tk.Label(hud, text="🎵 MEDYA KONTROLÜ", font=("Courier", 11, "bold"), fg="#ff33cc", bg="#2b002b").pack(pady=5)
                tk.Label(hud, text=f"Komut: {key.upper()}", font=("Courier", 9), fg="white", bg="#2b002b").pack()
                winsound.Beep(500, 150)
                root.after(2000, hud.destroy)
            except: pass
            
        return f"Medya kontrolü sağlandı patron. {command} işlemi uygulandı."
        
    except Exception as e:
        return f"Ses sürücülerine veya klavye donanımına ulaşılamadı patron: {str(e)}"