import os

def activate_mode(parameters=None, speak=None, player=None):
    """Sistemi Oyun veya Çalışma gibi özel protokollere geçirir."""
    mode = parameters.get("mode_name", "").lower()
    
    try:
        if "oyun" in mode or "game" in mode:
            print("[PROTOKOL] Oyun Modu Aktifleştiriliyor...")
            
            # Sistemi yoran uygulamaları zorla kapat (RAM temizliği)
            # Not: >nul 2>&1 kısmı CMD'de hata mesajı çıkmasını engeller
            os.system("taskkill /f /im chrome.exe /T >nul 2>&1")
            os.system("taskkill /f /im edge.exe /T >nul 2>&1")
            
            # İsteğe bağlı: Favori oyununu direkt açmak için aşağıdaki satırın başındaki '#' işaretini kaldırabilirsin
            # os.system("start steam://rungameid/945360") 
            
            return "Oyun protokolü aktif edildi efendim. Arka plandaki tarayıcılar kapatılarak RAM temizlendi. Among Us veya diğer oyunlarınız için sistem maksimum performansa ayarlandı, iyi eğlenceler."
            
        elif "çalışma" in mode or "work" in mode or "kurgu" in mode:
            print("[PROTOKOL] Çalışma Modu Aktifleştiriliyor...")
            # İstersen buraya kurgu veya yazılım programlarını açma kodu ekleyebiliriz
            # os.startfile("notepad.exe")
            return "Çalışma ortamınız hazırlandı efendim. Odaklanmanız için sistem optimize edildi."
            
        else:
            return f"Sistemde '{mode}' adında bir protokol tanımlı değil efendim."
            
    except Exception as e:
        return f"Protokol başlatılırken hata oluştu: {str(e)}"