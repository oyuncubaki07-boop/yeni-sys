import os
import tkinter as tk
import winsound

def screen_process(parameters=None, player=None, root=None):
    params = parameters or {}
    prompt = params.get("prompt", "Ekranda ne görüyorsun kısaca özetle.")
    
    try:
        import pyautogui
        
        if player: player.write_log("SYS: 👁️ Ekran analizi başlatılıyor...")
        
        # Arayüz bildirimi (İşlem uzun sürebileceği için kullanıcı bilgilendirilir)
        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.9)
                hud.geometry("350x80+10+10")
                hud.configure(bg="#1a1a00")
                tk.Label(hud, text="👁️ GÖRSEL ANALİZ DEVREDE", font=("Courier", 12, "bold"), fg="#ffff00", bg="#1a1a00").pack(pady=5)
                tk.Label(hud, text="Ekran yapay zeka tarafından inceleniyor...", font=("Courier", 9), fg="white", bg="#1a1a00").pack()
                winsound.Beep(500, 150)
                root.after(5000, hud.destroy)
            except: pass
            
        # Görüntü al ve geçici kaydet (Hata yakalama kalkanı içinde)
        temp_img = "temp_screen.png"
        try:
            pyautogui.screenshot(temp_img)
        except Exception as e:
            return f"Ekran görüntüsü alınamadı patron, erişim engellendi: {e}"
            
        # NOT: Orijinal kodundaki API gönderme işlemi burada devreye girmeli. 
        # API çökerse diye try-finally bloğuyla dosyanın silinmesini garantiye alıyoruz:
        try:
            # Yapay zekaya gönderme işlemlerin... (Orijinal kodundaki GenAI entegrasyonu)
            
            return "Ekran görüntüsünü başarıyla kaydettim ve inceliyorum patron."
        except Exception as api_err:
            return f"Görseli incelemeye çalıştım fakat sunucu bağlantısı koptu patron: {api_err}"
        finally:
            # Ne olursa olsun geçici resmi diskten silerek çöp birikmesini engelle
            if os.path.exists(temp_img): 
                os.remove(temp_img)

    except Exception as e:
        return f"Ekran okuma modülü bir donanım engeline takıldı patron: {str(e)}"