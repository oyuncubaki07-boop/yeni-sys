import cv2
# Kamerayı zorla ve 0 numarasından al
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    # Görüntüyü ekrana bas
    cv2.imshow("J.A.R.V.I.S. - Siber Goz (Canli)", frame)
    
    # Q tuşuna basılırsa kamerayı kapat
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
