import os
import shutil
import tempfile
import ctypes

def system_maintenance(parameters=None, player=None) -> str:
    if player: player.write_log("SYS: 🧹 Sistem Bakım Protokolü devrede...")
    
    try:
        cleared_size = 0
        temp_dir = tempfile.gettempdir()
        
        # Temp klasörünü temizleme
        for item in os.listdir(temp_dir):
            item_path = os.path.join(temp_dir, item)
            try:
                if os.path.isfile(item_path) or os.path.islink(item_path):
                    size = os.path.getsize(item_path)
                    os.unlink(item_path)
                    cleared_size += size
                elif os.path.isdir(item_path):
                    # Klasör boyutunu yaklaşık hesaplamak zor olduğu için sadece siliyoruz
                    shutil.rmtree(item_path, ignore_errors=True)
            except Exception:
                pass # Kullanımda olan dosyalar silinmez, atla.
                
        # Geri Dönüşüm Kutusunu Boşaltma (Windows API - Sessiz Mod: 7)
        # SHERB_NOCONFIRMATION = 1 | SHERB_NOPROGRESSUI = 2 | SHERB_NOSOUND = 4  (Toplam 7)
        try:
            ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 7)
        except Exception as e:
            if player: player.write_log(f"SYS: Çöp kutusu temizlenemedi: {e}")

        # Byte'ı MB'a çevir
        mb_cleared = cleared_size / (1024 * 1024)
        
        return f"Sistem bakımı tamamlandı. Geçici bellekten yaklaşık {mb_cleared:.1f} MB veri temizlendi ve Geri Dönüşüm Kutusu boşaltıldı."
        
    except Exception as exc:
        if player: player.write_log(f"SYS: Sistem bakım hatası: {exc}")
        return "Sistem bakımı sırasında bazı dosyalara erişim engellendi."