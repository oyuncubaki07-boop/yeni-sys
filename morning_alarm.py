import threading
import time
import tkinter as tk
import winsound
import datetime

def _alarm_thread(target_time_str: str, root, player):
    """Hedeflenen saat/dakika gelene kadar uyuyan iş parçacığı. Format: HH:MM"""
    while True:
        now = datetime.datetime.now().strftime("%H:%M")
        if now == target_time_str:
            break
        time.sleep(30) # Her 30 saniyede bir saati kontrol et
        
    if player: player.write_log("SYS: 🌅 ALARM ÇALIYOR!")
    
    if root:
        try:
            root.after(0, lambda: _play_alarm(root))
        except Exception:
            pass

def _play_alarm(root):
    try:
        hud = tk.Toplevel(root)
        hud.overrideredirect(True)
        hud.attributes("-topmost", True, "-alpha", 0.95)
        hud.geometry("400x150+10+10")
        hud.configure(bg="#e65c00") # Gün doğumu rengi
        
        tk.Label(hud, text="🌅 GÜNAYDIN PATRON", font=("Courier", 16, "bold"), fg="white", bg="#e65c00").pack(pady=10)
        tk.Label(hud, text="Sabah alarmınız çalıyor.\nYeni bir güne hazırız.", font=("Courier", 11), fg="white", bg="#e65c00").pack()
        
        # Alarm Sesi Döngüsü
        def beep_loop(count):
            if count > 0 and hud.winfo_exists():
                winsound.Beep(900, 400)
                hud.after(600, lambda: beep_loop(count - 1))
            elif hud.winfo_exists():
                hud.destroy()
                
        beep_loop(10) # 10 kez çal ve kapat
        
    except Exception:
        pass

def morning_alarm(parameters=None, player=None, root=None) -> str:
    params = parameters or {}
    target_time = params.get("time", "").strip()
    
    if not target_time or ":" not in target_time:
        return "Alarm kurabilmem için lütfen saati (Örneğin 07:30) şeklinde belirtin."
        
    if player: player.write_log(f"SYS: 🌅 Sabah alarmı kuruluyor -> {target_time}")
    
    try:
        # Alarm thread'ini başlat (Daemon olduğu için ana program kapanırsa bu da kapanır)
        threading.Thread(target=_alarm_thread, args=(target_time, root, player), daemon=True).start()
        return f"Sabah alarmı {target_time} için başarıyla kuruldu patron. İyi uykular dilerim."
        
    except Exception as exc:
        if player: player.write_log(f"SYS: Alarm kurma hatası: {exc}")
        return "Sabah alarmını kurarken bir arıza meydana geldi."