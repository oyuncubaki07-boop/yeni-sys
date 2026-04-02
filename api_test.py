from google import genai
import json

print("1. Şifre dosyasından okunuyor...")
with open("config/api_keys.json", "r", encoding="utf-8") as f:
    key = json.load(f)["gemini_api_key"]

# Şifrenin ilk 15 harfini yazdırarak gerçekten yeni şifre mi anlıyoruz
print(f"🔍 OKUNAN ANAHTAR: {key[:15]}... (Lütfen Google'dan aldığınız yeni anahtarla başlıyor mu kontrol edin!)")

client = genai.Client(api_key=key)

print("2. Sistem 1.5 Flash modeliyle test ediliyor (Kısıtlamasız versiyon)...")
try:
    response = client.models.generate_content(
        model='gemini-1.5-flash',
        contents='Sadece "Sistem 1.5 Başarılı!" yaz.'
    )
    print("✅ BAŞARILI! Cevap:", response.text)
except Exception as e:
    print("❌ HATA:", e)