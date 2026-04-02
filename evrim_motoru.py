import os
import time
from datetime import datetime
import threading
from google import genai
import json
from pathlib import Path

ACTIONS_DIR = "actions"

def yeni_ozellik_yazdir(ui=None):
    """Yapay zekanın kendisine yeni bir modül yazmasını ve ne işe yaradığını raporlamasını sağlar."""
    try:
        api_path = os.path.join("config", "api_keys.json")
        with open(api_path, "r", encoding="utf-8") as f:
            api_key = json.load(f)["gemini_api_key"]
            
        client = genai.Client(api_key=api_key)
        
        prompt = """
        Sen J.A.R.V.I.S.'sin. Kendi kodunu güncelliyorsun.
        'actions' klasörü için kullanıcının işine yarayacak BENZERSİZ ve YEPYENİ bir Python fonksiyonu yaz.
        
        KURAL 1: Sadece saf Python kodu ver. 
        KURAL 2: Kodun EN ÜSTÜNE, '# AÇIKLAMA: ' yazarak bu özelliğin ne işe yaradığını kısaca Türkçe özetle.
        KURAL 3: Fonksiyon her zaman (parameters=None, player=None, root=None) alsın.
        """
        
        if ui: ui.write_log("SYS: 🧬 Evrim motoru API'ye bağlandı, yeni kodlar sentezleniyor...")
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        
        tam_cevap = response.text.replace("```python", "").replace("```", "").strip()
        
        # Açıklama kısmını ayıkla ve kullanıcıya bildir
        aciklama = "Yeni bir sistem modülü eklendi."
        for satir in tam_cevap.split('\n'):
            if satir.startswith("# AÇIKLAMA:"):
                aciklama = satir.replace("# AÇIKLAMA:", "").strip()
                break
                
        # Dosyayı kaydet
        dosya_adi = f"otonom_modul_{datetime.now().strftime('%Y%m%d_%H%M')}.py"
        dosya_yolu = os.path.join(ACTIONS_DIR, dosya_adi)
        
        if not os.path.exists(ACTIONS_DIR):
            os.makedirs(ACTIONS_DIR)
            
        with open(dosya_yolu, "w", encoding="utf-8") as f:
            f.write(tam_cevap)
            
        if ui: 
            ui.write_log(f"SYS: 🧬 EVRİM BAŞARILI! Dosya: {dosya_adi}")
            ui.write_log(f"SYS: YENİ YETENEK: {aciklama}")
        # Kaydedilen güncellemeyi config/updates.json dosyasına ekle
        try:
            base = Path(__file__).resolve().parent.parent
            cfg_dir = base / "config"
            cfg_dir.mkdir(parents=True, exist_ok=True)
            updates_file = cfg_dir / "updates.json"
            existing = []
            if updates_file.exists():
                try:
                    existing = json.loads(updates_file.read_text(encoding="utf-8"))
                except Exception:
                    existing = []
            entry = {"file": dosya_adi, "desc": aciklama, "ts": datetime.now().isoformat()}
            existing.insert(0, entry)
            updates_file.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception as e:
            if ui: ui.write_log(f"SYS: Güncelleme kaydı yazılamadı: {e}")
            
    except Exception as e:
        if ui: ui.write_log(f"SYS: ⚠️ Evrim motoru hatası: {str(e)}")

def gunluk_otonom_guncelleme(ui):
    """Sadece gece 00:00 ile 06:00 arasında otonom çalışır."""
    while True:
        try:
            now = datetime.now()
            # Eğer saat gece 00:00 ile 06:00 arasındaysa otomatik güncelleme yap
            if 0 <= now.hour < 6:
                # Önce GitHub'dan çek (varsa)
                os.system("git pull origin main >nul 2>&1")
                # Sonra kendi evrimini tetikle
                yeni_ozellik_yazdir(ui)
                
                # Güncelleme yaptıktan sonra ertesi geceye kadar beklemesi için (20 saat uyur)
                time.sleep(72000) 
            else:
                # Uygun saatte değilse 1 saat bekle ve tekrar saati kontrol et
                time.sleep(3600)
        except:
            time.sleep(3600)