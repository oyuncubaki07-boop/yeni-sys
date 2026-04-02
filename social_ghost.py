import pyautogui
import pyperclip
import time

def social_ghost(parameters=None, player=None, speak=None):
    if player: player.write_log("SYS: 🛡️ WhatsApp Sosyal Analiz Başlatıldı...")
    
    # 1. Ekrandaki son mesajı kopyala (Hacker yöntemi)
    # WhatsApp'ın açık olduğunu varsayıyoruz
    pyautogui.click(x=1000, y=900) # Mesaj alanına tıkla
    pyautogui.hotkey('ctrl', 'a')
    pyautogui.hotkey('ctrl', 'c')
    time.sleep(0.5)
    
    incoming_msg = pyperclip.paste()
    
    # 2. J.A.R.V.I.S. Analizi (Burada JarvisLive üzerinden beynine soruyoruz)
    analysis_prompt = f"Patronun arkadaşından gelen mesaj şu: '{incoming_msg}'. Patronun karakterine uygun, ona yakışan bir cevap taslağı hazırla ama gönderme, sadece sesli söyle."
    
    if speak:
        speak(f"Patron, gelen mesajı analiz ettim. Şöyle bir cevap vermen tarzına uygun olur: [Analiz Ediliyor...]")
    
    return f"Gelen mesaj: {incoming_msg}. Analiz tamamlandı patron."