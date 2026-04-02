import cv2

print("Kamera aranıyor...")
# Sadece 0'ı değil, ilk 3 ihtimali deniyoruz
for i in range(3):
    cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
    if cap.isOpened():
        print(f"BAŞARILI! Kamera {i} numarasında bulundu!")
        while True:
            ret, frame = cap.read()
            cv2.imshow(f"Kamera Test - Numara {i}", frame)
            # Çıkmak için 'q' tuşuna bas
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        cap.release()
        cv2.destroyAllWindows()
        exit()

print("HATA: Hiçbir kamera bulunamadı! Kabloyu veya başka bir uygulamanın kullanıp kullanmadığını kontrol et.")