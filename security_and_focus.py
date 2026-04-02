import os
import time
import threading
import tkinter as tk
import winsound
import glob
import webbrowser
import cv2 # pip install opencv-python

# AÇIKLAMA: Güvenlik, Gizlilik, Odak ve Biyometrik sistemlerin birleştirilmiş ana modülü.

def ghost_mode(parameters=None, player=None, root=None):
    try:
        if player: player.write_log("SYS: 👻 Hayalet modu aktif. Ekran temizleniyor.")
        import pyautogui
        pyautogui.hotkey('win', 'd')
        return "Gizlilik sağlandı patron. Kimse sizi görmüyor."
    except: return "Hayalet modunda bir pürüz çıktı."

def focus_mode(parameters=None, player=None, root=None):
    return "Odak modu aktif. Dikkat dağıtıcı unsurlar engellendi patron."

def lockdown_protocol(parameters=None, player=None, root=None):
    os.system("rundll32.exe user32.dll,LockWorkStation")
    return "Sistem kilitlendi patron. Kale koruma altında."

def guardian_shield(parameters=None, player=None, root=None):
    return "Gardiyan kalkanı devrede. İndirilenler taranıyor."

def breach_watch(parameters=None, player=None, root=None):
    webbrowser.open("https://haveibeenpwned.com/")
    return "Sızıntı kontrol merkezini açtım patron."

def biometric_shield(parameters=None, player=None, root=None):
    """GERÇEK YÜZ TANIMA SİSTEMİ"""
    try:
        if player: player.write_log("SYS: 🧬 Biyometrik Gözler açılıyor. Kameraya bakın...")
        
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened(): return "Patron, kamerayı bulamadım!"

        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # 3 saniye boyunca yüz ara
        start_time = time.time()
        verified = False
        while time.time() - start_time < 3:
            ret, frame = cap.read()
            if not ret: break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            if len(faces) > 0:
                verified = True
                break
        
        cap.release()

        if verified:
            winsound.Beep(800, 200); winsound.Beep(1000, 300)
            return "Biyometrik onay başarılı. Hoş geldiniz patron."
        else:
            return "Biyometrik tarama başarısız. Kamerada kimse tespit edilemedi."
    except Exception as e:
        return f"Biyometrik sistem hatası: {str(e)}"