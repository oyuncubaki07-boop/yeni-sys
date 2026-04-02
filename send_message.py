import webbrowser
import urllib.parse
import time

def send_message(parameters=None, response=None, player=None, session_memory=None) -> str:
    params = parameters or {}
    receiver = params.get("receiver", "").strip()
    message_text = params.get("message_text", "").strip()
    platform = params.get("platform", "whatsapp").lower()
    
    if not receiver or not message_text:
        return "Lütfen kime ve ne mesaj göndereceğimi açıkça belirtin."

    if player: 
        player.write_log(f"SYS: 💬 Mesaj hazırlanıyor -> {receiver} ({platform})")

    try:
        encoded_message = urllib.parse.quote(message_text)
        
        if "whatsapp" in platform:
            # Telefon numarası veya isim (Kişi listesinde numarası tam belli değilse wa.me işe yarar)
            # Eğer receiver saf bir numaraysa (örn: 905551234567) direkt açar, değilse arama menüsüne atar.
            is_number = receiver.replace("+", "").isdigit()
            
            if is_number:
                url = f"https://wa.me/{receiver}?text={encoded_message}"
            else:
                # İsim girilmişse WhatsApp Web arayüzünü açar
                url = f"https://web.whatsapp.com/send?text={encoded_message}"
                
            webbrowser.open(url)
            return f"WhatsApp açıldı patron. '{receiver}' adlı kişiye göndermek için lütfen enter tuşuna basın veya ekrandan onaylayın."
            
        elif "telegram" in platform:
            url = f"https://t.me/share/url?url={encoded_message}"
            webbrowser.open(url)
            return "Telegram bağlantısı açıldı, lütfen hedef kişiyi seçin."
            
        else:
            return f"{platform} platformu üzerinden doğrudan mesajlaşma protokolüm henüz hazır değil."
            
    except Exception as exc:
        if player: player.write_log(f"SYS: Mesaj gönderim hatası: {exc}")
        return "Mesajı iletmeye çalışırken bir hata ile karşılaştım."