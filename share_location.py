import time
import urllib.parse

import pyautogui
import pyperclip

from actions.action_protocol import JarvisActionProtocol


def share_location(parameters=None, player=None, root=None):
    params = parameters or {}
    protocol = JarvisActionProtocol(player=player)
    contact_name = params.get("contact_name", "Aslan oğlum")
    home_address = "Konya Karatay"
    maps_link = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(home_address)}"
    message = (
        "📍 J.A.R.V.I.S. PROTOKOLÜ: Patronun Ana Üs Koordinatları\n\n"
        f"Adres: {home_address}\nHarita: {maps_link}"
    )

    def primary():
        protocol.log(f"WhatsApp üzerinden {contact_name} hedefine konum iletiliyor...")
        protocol.ensure_app_running("start whatsapp:", warmup_seconds=1.0)
        pyautogui.hotkey("ctrl", "f")
        time.sleep(0.2)
        pyperclip.copy(contact_name)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.3)
        pyautogui.press("down")
        pyautogui.press("enter")
        time.sleep(0.2)
        pyperclip.copy(message)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.2)
        pyautogui.press("enter")
        pyautogui.hotkey("win", "down")
        return f"Ana üs koordinatları {contact_name} kişisine WhatsApp üzerinden iletildi patron."

    return protocol.execute_with_fallback(
        "Konum paylaşımı",
        primary=primary,
        success_message=f"Konum iletimi tamamlandı: {contact_name}",
        failure_message="Konum gönderilirken WhatsApp protokolünde bir sorun oluştu.",
    )
