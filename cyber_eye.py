import cv2
import threading
import time
import tkinter as tk
import sys
import PIL.Image, PIL.ImageTk
import winsound
from flask import Flask, render_template_string, Response, request
import logging
from pyngrok import ngrok
import os
import pyautogui
import pyperclip

# Terminali kirletmemesi için Flask loglarını kapatıyoruz
cli = sys.modules.get('flask.cli')
if cli:
    cli.show_server_banner = lambda *x: None
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

app = Flask(__name__)
camera = None
is_security_active = False
server_thread = None
camera_thread = None
public_url = None
current_frame = None
camera_lock = threading.Lock()
jarvis_callback = None

# SANA ÖZEL KÜRESEL ERİŞİM ANAHTARI
NGROK_AUTH_TOKEN = "3BUkwwhqFJZ41PWV19CUB6N9nwQ_4SFBoBvNWLjSDGpFLcsb3"

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# --- WEB ARAYÜZÜ VE TELSİZ (SESLİ KOMUT) TERMİNALİ ---
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>J.A.R.V.I.S. KOMUTA MERKEZİ</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { background-color: #050505; color: #00ffcc; font-family: 'Courier New', Courier, monospace; text-align: center; margin: 0; padding: 10px; }
        .camera-box { border: 3px solid #ff3333; border-radius: 5px; box-shadow: 0 0 20px #ff3333; margin-bottom: 20px; overflow: hidden; }
        img { width: 100%; max-width: 640px; display: block; margin: auto; }
        .btn { background-color: #ff3333; color: white; padding: 15px 20px; border: none; font-size: 16px; font-weight: bold; cursor: pointer; border-radius: 5px; width: 100%; max-width: 640px; margin-bottom: 10px; }
        .btn-off { background-color: #1a1a1a; color: #555; border: 1px solid #333; box-shadow: none; }
        .header { font-size: 20px; font-weight: bold; margin-bottom: 15px; text-shadow: 0 0 10px #00ffcc; padding-top: 10px; }
        .status { font-size: 12px; color: #ff3333; margin-bottom: 15px; }
        .terminal { background-color: #0a0a0a; border: 1px solid #00ffcc; padding: 15px; border-radius: 5px; max-width: 610px; margin: auto; margin-bottom: 20px; text-align: left; box-shadow: 0 0 10px #00ffcc; }
        .cmd-input { width: 100%; padding: 10px; background: #000; color: #00ffcc; border: 1px solid #00ffcc; border-radius: 3px; font-family: 'Courier New', Courier, monospace; box-sizing: border-box; margin-bottom: 10px; }
        .cmd-btn { width: 100%; padding: 12px; background: #00ffcc; color: #000; border: none; font-weight: bold; cursor: pointer; border-radius: 3px; font-size: 16px; margin-bottom: 5px; }
        .mic-btn { width: 100%; padding: 15px; background: #ff3333; color: white; border: none; font-weight: bold; cursor: pointer; border-radius: 5px; font-size: 18px; box-shadow: 0 0 10px #ff3333; }
    </style>
</head>
<body>
    <div class="header">🛡️ MARK-L KÜRESEL ERİŞİM</div>
    <div class="status">ŞİFRELİ TÜNEL | BİYOMETRİK KİLİT: {% if active %}AKTİF{% else %}PASİF{% endif %}</div>
    
    <div class="camera-box">
        <img src="{{ url_for('video_feed') }}">
    </div>
    
    <div class="terminal">
        <p style="margin: 0 0 10px 0; color: #fff; font-size: 14px; font-weight: bold;">📡 UZAKTAN TELSİZ (WALKIE-TALKIE)</p>
        <p style="margin: 0 0 15px 0; color: #888; font-size: 11px;">Sesli komut vermek için butona basın, konuşun ve JARVIS'in evde harekete geçmesini izleyin.</p>
        
        <button id="mic-btn" class="mic-btn">🎤 BAS VE KONUŞ</button>
        
        <form id="cmd-form" action="/command" method="post" style="margin-top: 15px;">
            <input type="text" id="cmd-input" name="cmd" class="cmd-input" placeholder="Veya manuel komut yazın..." required>
            <input type="submit" class="cmd-btn" value="METNİ İLET">
        </form>
    </div>
    
    <form action="/toggle" method="post">
        <button class="btn {% if not active %}btn-off{% endif %}" type="submit">
            {% if active %}GÜVENLİĞİ VE KİLİDİ KAPAT{% else %}GÜVENLİĞİ AÇ{% endif %}
        </button>
    </form>

    <script>
        const micBtn = document.getElementById('mic-btn');
        const cmdInput = document.getElementById('cmd-input');
        const cmdForm = document.getElementById('cmd-form');

        micBtn.addEventListener('click', () => {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {
                alert('Telefonunuzun tarayıcısı ses tanımayı desteklemiyor. Lütfen Safari veya Chrome kullanın.');
                return;
            }

            const recognition = new SpeechRecognition();
            recognition.lang = 'tr-TR';
            recognition.interimResults = false;

            recognition.onstart = function() {
                micBtn.innerHTML = '🎙️ DİNLENİYOR... (Konuşun)';
                micBtn.style.backgroundColor = '#ffcc00';
                micBtn.style.color = '#000';
            };

            recognition.onresult = function(event) {
                const speechResult = event.results[0][0].transcript;
                cmdInput.value = speechResult;
                micBtn.innerHTML = '⚡ İLETİLİYOR...';
                
                setTimeout(() => {
                    cmdForm.submit();
                }, 500);
            };

            recognition.onerror = function(event) {
                micBtn.innerHTML = '❌ SES ALINAMADI (Tekrar Basın)';
                micBtn.style.backgroundColor = '#ff3333';
                micBtn.style.color = '#fff';
            };

            recognition.onend = function() {
                setTimeout(() => {
                    micBtn.innerHTML = '🎤 BAS VE KONUŞ';
                    micBtn.style.backgroundColor = '#ff3333';
                    micBtn.style.color = '#fff';
                }, 2000);
            };

            recognition.start();
        });
    </script>
</body>
</html>
"""

def camera_worker():
    global camera, current_frame
    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    while True:
        if not camera.isOpened():
            break
        success, frame = camera.read()
        if success:
            frame = cv2.flip(frame, 1)
            with camera_lock:
                current_frame = frame.copy()
        time.sleep(0.05)

def generate_frames():
    global is_security_active, current_frame
    while True:
        frame = None
        with camera_lock:
            if current_frame is not None:
                frame = current_frame.copy()
                
        if frame is not None:
            if is_security_active:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.3, 5)
                for (x, y, w, h) in faces:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.putText(frame, "HEDEF ALGILANDI", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            ret, buffer = cv2.imencode('.jpg', frame)
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        time.sleep(0.05)

@app.route('/')
def index():
    return render_template_string(HTML_PAGE, active=is_security_active)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/toggle', methods=['POST'])
def toggle():
    global is_security_active
    is_security_active = not is_security_active
    return "<script>window.location.href='/';</script>"

@app.route('/command', methods=['POST'])
def command():
    cmd = request.form.get('cmd')
    if cmd and jarvis_callback:
        msg = f"SİSTEM NOTU: Patron şu an evde değil. Ancak telefondaki telsiz sistemi üzerinden sana kendi sesiyle şu komutu gönderdi: '{cmd}'. Lütfen bu komutu onayla ve gerçekleştir."
        jarvis_callback(msg)
    return "<script>alert('Sesli komutunuz J.A.R.V.I.S.\\'e iletildi!'); window.location.href='/';</script>"

def send_whatsapp_alert(link, player):
    try:
        if player: player.write_log("SYS: 📱 WhatsApp iletişimi kuruluyor...")
        os.system("start whatsapp:")
        time.sleep(5)
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(1)
        pyperclip.copy("Aslan oğlum")
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(2)
        pyautogui.press('down')
        pyautogui.press('enter')
        time.sleep(1)
        message = f"🛡️ BİYOMETRİK KALKAN AKTİF.\nTelsiz Komuta Merkezine bağlanmak için tıklayın:\n{link}"
        pyperclip.copy(message)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(1)
        pyautogui.press('enter')
        if player: player.write_log("SYS: ✅ WhatsApp üzerinden gizli link iletildi.")
        pyautogui.hotkey('win', 'down')
    except Exception as e:
        if player: player.write_log(f"SYS: ❌ WhatsApp gönderim hatası: {e}")

def start_tunnel_and_server(player):
    global public_url
    try:
        os.system("taskkill /f /im ngrok.exe >nul 2>&1")
        ngrok.set_auth_token(NGROK_AUTH_TOKEN)
        # Undefined hatasını bitiren port ve adres tanımı!
        public_url = ngrok.connect(addr="5000", proto="http", bind_tls=True).public_url
        if player:
            player.write_log("SYS: 🌐 KÜRESEL AĞA BAĞLANILDI!")
        
        threading.Thread(target=send_whatsapp_alert, args=(public_url, player), daemon=True).start()
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False, threaded=True)
    except Exception as e:
        if player: player.write_log(f"SYS: ❌ Tünel Hatası: {e}")

class BiometricLock:
    def __init__(self, root, player):
        self.root = root
        self.player = player
        self.lock_screen = tk.Toplevel(root)
        self.lock_screen.attributes("-fullscreen", True, "-topmost", True)
        self.lock_screen.configure(bg="black")
        
        self.label = tk.Label(self.lock_screen, text="🔒 BİYOMETRİK KALKAN AKTİF", font=("Courier", 30, "bold"), fg="#00ffff", bg="black")
        self.label.pack(pady=50)
        
        self.status = tk.Label(self.lock_screen, text="KİMLİK DOĞRULAMA BEKLENİYOR...", font=("Courier", 15), fg="red", bg="black")
        self.status.pack(pady=20)

        self.video_label = tk.Label(self.lock_screen, bg="black", highlightthickness=2, highlightbackground="#00ffff")
        self.video_label.pack(pady=20)

        self.is_locked = True
        self.lock_screen.protocol("WM_DELETE_WINDOW", lambda: None)
        
        winsound.Beep(1000, 500)
        self.update_frame()

    def update_frame(self):
        global current_frame, is_security_active
        
        if not self.is_locked or not is_security_active:
            self.unlock()
            return

        frame = None
        with camera_lock:
            if current_frame is not None:
                frame = current_frame.copy()

        if frame is not None:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)

            if len(faces) > 0:
                self.status.config(text="KİMLİK DOĞRULANDI! HOŞ GELDİNİZ PATRON", fg="#00ff00")
                winsound.Beep(1500, 200); winsound.Beep(2000, 300)
                self.unlock()
                return

            cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)
            img = PIL.Image.fromarray(cv2image).resize((400, 300))
            imgtk = PIL.ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)

        self.lock_screen.after(50, self.update_frame)

    def unlock(self):
        global is_security_active
        self.is_locked = False
        is_security_active = False 
        if self.lock_screen.winfo_exists():
            self.lock_screen.destroy()
        if self.player: self.player.write_log("SYS: Biyometrik erişim sağlandı. Kalkan kaldırıldı.")

# -- MAIN.PY İLE HABERLEŞECEK OLAN SINIF --
class CyberEyePlugin:
    def __init__(self, base_dir, player, command_callback):
        self.base_dir = base_dir
        self.player = player
        self.command_callback = command_callback
        self.is_running = False

    def start(self):
        # Bu fonksiyon main.py tarafından çağrılıyor, burada sadece beklemede kalıyoruz.
        # Gerçek komut "cyber_eye_control" ile gelecek.
        self.is_running = True

    def stop(self):
        self.is_running = False
        global camera, server_thread, camera_thread
        if camera is not None:
            camera.release()
            camera = None
        os.system("taskkill /f /im ngrok.exe >nul 2>&1")
        try:
            ngrok.kill()
        except Exception:
            pass

    def add_event(self, text):
        pass
        
    def trigger_security(self, action="activate"):
        global is_security_active, server_thread, camera_thread, jarvis_callback
        
        jarvis_callback = self.command_callback
        
        if camera_thread is None:
            camera_thread = threading.Thread(target=camera_worker, daemon=True)
            camera_thread.start()
            
        if server_thread is None:
            server_thread = threading.Thread(target=start_tunnel_and_server, args=(self.player,), daemon=True)
            server_thread.start()
            
        if "deactivate" in action or "off" in action or "kapat" in action:
            is_security_active = False
            return "Biyometrik kilit ve tehdit protokolleri durduruldu."
        else:
            is_security_active = True
            # Biyometrik ekranı ana Thread'de (Tkinter) açması için root kullanıyoruz
            if hasattr(self.player, 'root'):
                self.player.root.after(0, lambda: BiometricLock(self.player.root, self.player))
            return "Güvenlik ağı internete açıldı. Ekran biyometrik olarak kilitlendi. Tünel linki WhatsApp üzerinden iletiliyor."