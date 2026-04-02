import pyautogui
import time
import threading

def _clicker_thread(clicks, player):
    if player: player.write_log(f"SYS: 🤖 Makro devrede, {clicks} kez tıklanıyor...")
    time.sleep(2) # Patronun fareyi doğru yere götürmesi için 2 saniye süre veriyoruz
    for _ in range(clicks):
        pyautogui.click()
        time.sleep(0.05)
    if player: player.write_log("SYS: 🤖 Makro işlemi tamamlandı.")

def macro_master(parameters=None, player=None, root=None):
    params = parameters or {}
    clicks = params.get("clicks", 50)
    
    # Arayüz donmasın diye arka planda çalıştırıyoruz
    threading.Thread(target=_clicker_thread, args=(clicks, player), daemon=True).start()
    
    return f"Makro ustası devrede patron. Fareyi istediğiniz yere götürün, 2 saniye içinde {clicks} kez ardışık tıklama başlatılacak."