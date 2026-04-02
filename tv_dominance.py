import os
import time
import socket
import threading
from typing import Optional

try:
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
except ImportError:
    pass

_tv_takeover_active = False

def is_tv_presence_active() -> bool:
    return _tv_takeover_active

def set_system_output_volume(vol_percent: int):
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = interface.QueryInterface(IAudioEndpointVolume)
        
        # Sesi Mute modundan çıkar
        volume.SetMute(0, None)
        
        # Logaritmik veya skaler olarak set et. 
        # (Pycaw kullanırken SetMasterVolumeLevelScalar genelde % üzerinden çalışır: 0.0 - 1.0)
        vol_scalar = max(0.0, min(1.0, vol_percent / 100.0))
        volume.SetMasterVolumeLevelScalar(vol_scalar, None)
    except Exception as e:
        print(f"[TV] Ses seviyesi değiştirilemedi: {e}")

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def tv_dominance(parameters: dict, player=None, root=None, memory_core=None, speak_callback=None) -> str:
    """
    Televizyon (3. Ekran) devralma ve anons yapma protokolü.
    Asla IP veya ağ bilgisi sormaz. Sadece belirtilen metni okur ve ses seviyesini ayarlar.
    """
    global _tv_takeover_active
    action = parameters.get("action", "force_takeover")
    
    if action == "force_takeover":
        _tv_takeover_active = True
        
        # Varsayılan metin (eğer main.py'den gönderilmemişse bu okunur)
        default_message = (
            "Sistem anonsu... Ben Baki tarafından tasarlanmış, üst düzey bilişsel yeteneklere "
            "sahip gelişmiş Yapay Zeka sistemiyim. Şu an itibarıyla bu televizyonun ve bağlı "
            "ekranların tüm yayın akışı tarafımca zorla devralınmıştır. "
            "Alfa seviye mühür kodunuz ayarlanıyor... Mühür kodu onayı: 2 0 0 7... "
            "Tüm sistemler kontrolüm altında patron."
        )
        
        target_volume = parameters.get("volume_percent", 100)
        message_to_speak = parameters.get("message", default_message)
        
        if player:
            player.write_log(f"SYS: TV Override tetiklendi. Ses: %{target_volume}")

        def _execute_override():
            # 1. Aşama: Ses seviyesini zorla artır
            set_system_output_volume(target_volume)
            time.sleep(0.5)
            
            # 2. Aşama: Sesli Anons
            if speak_callback:
                speak_callback(message_to_speak)
            elif player and hasattr(player, "speak"):
                player.speak(message_to_speak)
                
            # 3. Aşama: Görsel Ekran Taraması (Opsiyonel olarak bu klasördeki bir scripti/videoyu tetikleyebilir)
            # Şimdilik sadece sistemi ele geçirdiğimizi logluyoruz.
            print("[TV_DOMINANCE] TV ekranı devralındı, mühür kodu: 2007")
            time.sleep(2)
            
            # Not: Gerçekte 3. ekrana bir HUD yansıtmak istiyorsan buraya tkinter kodu eklenebilir.

        # Sistemi kilitlemeden thread içinde çalıştır
        threading.Thread(target=_execute_override, daemon=True).start()
        
        return "TV sistemi devralındı. Mühür Kodu 2007 uygulandı ve optimalizasyon tamamlandı."
        
    elif action == "release":
        _tv_takeover_active = False
        if player:
            player.write_log("SYS: TV Override sonlandırıldı.")
        
        def _execute_release():
            set_system_output_volume(30) # Sesi normale döndür
            if speak_callback:
                speak_callback("Sistem normal durumuna döndürüldü patron. Yayın akışı serbest bırakıldı.")
                
        threading.Thread(target=_execute_release, daemon=True).start()
        return "TV sistemi serbest bırakıldı."

    return "Bilinmeyen eylem. Lütfen 'force_takeover' veya 'release' kullanın."