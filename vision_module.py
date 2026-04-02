import cv2
import os
import json
import time
from pathlib import Path
from google import genai
from google.genai import types

def get_base_dir():
    return Path(__file__).resolve().parent.parent

BASE_DIR = get_base_dir()
API_CONFIG_PATH = BASE_DIR / "config" / "api_keys.json"

def _get_api_key():
    with open(API_CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)["gemini_api_key"]

def vision_scan(parameters=None, speak=None, player=None):
    print("[VİZYON] 2. Ekran (Kamera) başlatılıyor...")
    
    # Windows'ta donmaları engellemek için CAP_DSHOW eklendi
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) 
    
    if not cap.isOpened():
        return "Kameraya erişemedim efendim. Bağlantıyı kontrol eder misiniz?"
        
    print("[VİZYON] Canlı akış açıldı. Hedef taranıyor...")
    
    start_time = time.time()
    captured_frame = None
    
    # Canlı Kamera Döngüsü
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        # 2. Ekranı Aç ve Göster
        cv2.imshow("J.A.R.V.I.S. Vision HUD", frame)
        
        # 3 saniye boyunca canlı yayın yap, sonra görüntüyü yakala
        if time.time() - start_time > 3:
            captured_frame = frame
            break
            
        # Veya beklemek istemezsen 'q' tuşuna basarak anında çekebilirsin
        if cv2.waitKey(1) & 0xFF == ord('q'):
            captured_frame = frame
            break
            
    # Görüntü alındıktan sonra 2. ekranı kapat
    cap.release()
    cv2.destroyAllWindows()
    
    if captured_frame is None:
        return "Görüntü yakalanamadı efendim."
        
    # Resmi Kaydet
    img_path = str(BASE_DIR / "temp_vision.jpg")
    cv2.imwrite(img_path, captured_frame)
    
    # Gemini 2.0 API'sine Gönder
    print("[VİZYON] Görüntü merkeze iletiliyor, analiz ediliyor...")
    try:
        client = genai.Client(api_key=_get_api_key())
        with open(img_path, "rb") as f:
            image_data = f.read()
            
        prompt = (parameters or {}).get("prompt", "Bu görüntüde ne görüyorsun? Bir yapay zeka asistanı gibi kısa ve net analiz et.")
        
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=[
                prompt,
                types.Part.from_bytes(data=image_data, mime_type="image/jpeg")
            ]
        )
        
        # Temizlik
        if os.path.exists(img_path): 
            os.remove(img_path)
            
        return response.text
    except Exception as e:
        return f"Analiz sırasında bir ağ hatası oluştu efendim: {str(e)}"