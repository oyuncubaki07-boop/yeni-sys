import asyncio
import json
import sys
import threading
import time
import traceback
import urllib.parse
import webbrowser
from pathlib import Path
from typing import Optional

import pygame
import pyaudio
import pyautogui
from google import genai
from google.genai import types

try:
    from kisilik import JarvisPersonality
except ImportError:
    print("[KRİTİK HATA] kisilik.py bulunamadı. Lütfen dosyanın varlığından emin olun.")
    sys.exit(1)

# --- GRUP 1: Güvenlik ve Temel Sistemler ---
from actions.biometric_shield  import biometric_shield
from actions.black_box         import black_box
from actions.breach_watch      import breach_watch
from actions.backup_system     import backup_jarvis

# --- GRUP 2: Medya, Pano ve Tarayıcı ---
from actions.cinema_mode       import cinema_mode
from actions.clipboard_module  import read_clipboard
from actions.cmd_control       import cmd_control
from actions.code_helper       import code_helper
from actions.browser_control   import browser_control
from actions.kod_rehberi       import kod_rehberi  # <-- YARDIM VE KOD REHBERİ EKLENDİ

# --- GRUP 3: Cihaz ve Dosya Yönetimi ---
from actions.open_app          import open_app
from actions.system_monitor    import system_status
from actions.file_controller   import file_controller
from actions.computer_control  import computer_control
from actions.desktop           import desktop_control

# --- GRUP 4: Zamanlayıcılar ve Gelişmiş Komutlar ---
from actions.shutdown_timer    import shutdown_timer
from actions.reminder          import reminder
from actions.weather_report    import weather_action
from actions.morning_alarm     import morning_alarm

# --- GRUP 5: Bakım ve TV/Ağ Protokolleri ---
from actions.tv_dominance      import is_tv_presence_active, set_system_output_volume, tv_dominance
from actions.lockdown_protocol import lockdown_protocol
from actions.system_maintenance import system_maintenance
from actions.network_monitor   import network_status
from actions.cyber_sleep       import cyber_sleep

# Çekirdek Yapılar
from core.brain       import JarvisConsciousness
from core.memory_core import JarvisMemory
from plugins.cyber_eye import CyberEyePlugin
from ui.jarvis_ui     import JarvisUI
from ui.welcome_screen import show_welcome_hologram


def get_base_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent

BASE_DIR = get_base_dir()
CONFIG_CANDIDATES = [
    BASE_DIR / "config" / "api_keys.json",
    BASE_DIR / "ui" / "config" / "api_keys.json",
]

LIVE_MODEL = "models/gemini-2.5-flash-native-audio-preview-12-2025"
FORMAT = pyaudio.paInt16
CHANNELS = 1
SEND_RATE = 16000
RECV_RATE = 24000
CHUNK = 1024
pya = pyaudio.PyAudio()

# --- MERKEZİ ARAÇ BİLDİRİMLERİ (TOOL DECLARATIONS) ---
TOOL_DECLARATIONS = [
    {"name": "biometric_shield", "description": "Biyometrik güvenlik kalkanını açar.", "parameters": {"type": "OBJECT", "properties": {}}},
    {"name": "black_box", "description": "Sistem tanılama ve çalışma süresi verilerini gösterir.", "parameters": {"type": "OBJECT", "properties": {}}},
    {"name": "breach_watch", "description": "Veri sızıntısı güvenlik taraması yapar.", "parameters": {"type": "OBJECT", "properties": {}}},
    {"name": "backup_jarvis", "description": "Sistemi yedekler.", "parameters": {"type": "OBJECT", "properties": {}}},
    
    {"name": "cinema_mode", "description": "Sinema modunu açar (Masaüstünü temizler, Netflix/Tarayıcı başlatır).", "parameters": {"type": "OBJECT", "properties": {"action": {"type": "STRING"}}}},
    {"name": "read_clipboard", "description": "Panoya (Clipboard) kopyalanan son metni okur.", "parameters": {"type": "OBJECT", "properties": {}}},
    {"name": "cmd_control", "description": "Güvenli CMD/Terminal komutları çalıştırır.", "parameters": {"type": "OBJECT", "properties": {"task": {"type": "STRING"}, "command": {"type": "STRING"}}}},
    
    # KOD REHBERİ VE YARDIM MODÜLLERİ
    {"name": "code_helper", "description": "Kod asistanı: Dosya okur, yazar veya script çalıştırır.", "parameters": {"type": "OBJECT", "properties": {"action": {"type": "STRING"}, "file_path": {"type": "STRING"}, "code": {"type": "STRING"}}}},
    {"name": "kod_rehberi", "description": "Sistemdeki tüm komutları ve yardım rehberini ekranda gösterir.", "parameters": {"type": "OBJECT", "properties": {}}},
    
    {"name": "browser_control", "description": "Tarayıcıda site açar veya arama yapar.", "parameters": {"type": "OBJECT", "properties": {"action": {"type": "STRING"}, "url": {"type": "STRING"}, "query": {"type": "STRING"}}}},
    {"name": "open_app", "description": "Bilgisayardaki bir programı veya uygulamayı açar.", "parameters": {"type": "OBJECT", "properties": {"app_name": {"type": "STRING"}}}},
    {"name": "system_status", "description": "CPU, RAM ve Disk durumunu raporlar.", "parameters": {"type": "OBJECT", "properties": {}}},
    {"name": "file_controller", "description": "Dosya listeleme, okuma veya silme işlemleri yapar.", "parameters": {"type": "OBJECT", "properties": {"action": {"type": "STRING"}, "path": {"type": "STRING"}}}},
    {"name": "computer_control", "description": "Klavye ve fare makrolarını çalıştırır.", "parameters": {"type": "OBJECT", "properties": {"action": {"type": "STRING"}, "text": {"type": "STRING"}, "keys": {"type": "STRING"}}}},
    {"name": "desktop_control", "description": "Masaüstünü düzenler veya duvar kağıdını değiştirir.", "parameters": {"type": "OBJECT", "properties": {"action": {"type": "STRING"}, "path": {"type": "STRING"}}}},

    {"name": "shutdown_timer", "description": "Bilgisayarı kapatmak için zamanlayıcı kurar.", "parameters": {"type": "OBJECT", "properties": {"minutes": {"type": "NUMBER"}, "action": {"type": "STRING"}}}},
    {"name": "reminder", "description": "Belirli bir süre sonrası için hatırlatıcı kurar.", "parameters": {"type": "OBJECT", "properties": {"minutes": {"type": "NUMBER"}, "message": {"type": "STRING"}}}},
    {"name": "weather_action", "description": "Bir şehrin hava durumunu getirir.", "parameters": {"type": "OBJECT", "properties": {"city": {"type": "STRING"}}}},
    {"name": "send_message", "description": "WhatsApp üzerinden mesaj gönderir.", "parameters": {"type": "OBJECT", "properties": {"receiver": {"type": "STRING"}, "message_text": {"type": "STRING"}}}},
    {"name": "morning_alarm", "description": "Belirli bir saat için (örn 07:30) sabah alarmı kurar.", "parameters": {"type": "OBJECT", "properties": {"time": {"type": "STRING"}}}},

    {"name": "tv_dominance", "description": "Televizyon ve 3. ekran kontrolünü devralır.", "parameters": {"type": "OBJECT", "properties": {"action": {"type": "STRING"}}}},
    {"name": "lockdown_protocol", "description": "Acil durumda sistemi (Win+L) kilitler.", "parameters": {"type": "OBJECT", "properties": {}}},
    {"name": "system_maintenance", "description": "Geçici (Temp) dosyaları temizler ve Geri Dönüşüm Kutusunu boşaltır.", "parameters": {"type": "OBJECT", "properties": {}}},
    {"name": "network_status", "description": "İnternet bağlantısını ve ağ gecikmesini kontrol eder.", "parameters": {"type": "OBJECT", "properties": {}}},
    {"name": "cyber_sleep", "description": "Bilgisayarı anında uyku/hazırda beklet moduna alır.", "parameters": {"type": "OBJECT", "properties": {}}},
    {"name": "cyber_eye_control", "description": "Siber Göz (Kamera) servisini açar ve Biyometrik Güvenlik Kalkanını devreye sokar.", "parameters": {"type": "OBJECT", "properties": {"action": {"type": "STRING"}}}},
]

def _get_api_key() -> str:
    for path in CONFIG_CANDIDATES:
        try:
            if path.exists():
                with open(path, "r", encoding="utf-8") as file:
                    data = json.load(file)
                key = str(data.get("gemini_api_key", "")).strip()
                if key:
                    return key
        except Exception:
            continue
    return ""

def _should_skip_text(text: str) -> bool:
    if not text:
        return True
    normalized = text.strip().lower()
    return normalized.startswith(("crafting", "analyz", "thinking", "internal", "**"))

def _normalize_command_text(text: str) -> str:
    return " ".join((text or "").strip().lower().split())


class JarvisLive:
    def __init__(self, ui: JarvisUI, plugin: CyberEyePlugin, memory_core: Optional[JarvisMemory] = None):
        self.ui = ui
        self.plugin = plugin
        self.session = None
        self.audio_in_queue = None
        self.out_queue = None
        self._loop = None
        self.is_speaking = False
        self.last_audio_time = 0.0
        self.personality = JarvisPersonality()
        self.memory_core = memory_core
        self._last_direct_command = ""
        self._suppress_model_output_until = 0.0
        self._tv_takeover_active = False
        self.pending_messages = [] 

        self.ui.on_text_command = self._on_text_command

    def _on_text_command(self, text: str):
        if not self._loop or not self.session:
            return
        asyncio.run_coroutine_threadsafe(
            self.session.send_client_content(
                turns={"parts": [{"text": text}]},
                turn_complete=True
            ),
            self._loop
        )

    # ÖZEL TV PROTOKOLÜ
    async def _run_direct_tv_takeover(self):
        loop = asyncio.get_running_loop()
        self._tv_takeover_active = True
        self._suppress_model_output_until = time.time() + 18.0
        
        announcement = (
            "Sistem anonsu... Ben Baki tarafından tasarlanmış, üst düzey bilişsel yeteneklere "
            "sahip gelişmiş Yapay Zeka sistemiyim. Şu an itibarıyla bu televizyonun ve bağlı "
            "ekranların tüm yayın akışı tarafımca zorla devralınmıştır. "
            "Alfa seviye mühür kodunuz ayarlanıyor... Mühür kodu onayı: 2 0 0 7... "
            "Tüm sistemler kontrolüm altında patron."
        )
        
        result = await loop.run_in_executor(
            None,
            lambda: tv_dominance(
                parameters={
                    "action": "force_takeover",
                    "volume_percent": 100,
                    "message": announcement,
                    "target_screen": 3,
                    "seal_code": "2007"
                },
                player=self.ui,
                root=self.ui.root,
                memory_core=self.memory_core,
                speak_callback=self.force_speak,
            ),
        )
        if "devralındı" not in str(result).lower():
            self._tv_takeover_active = False
        self.ui.write_log("SYS: TV Override aktif. Mühür Kodu: 2007, Katman: 3. Ekran")

    async def _handle_direct_command(self, transcript: str) -> bool:
        normalized = _normalize_command_text(transcript)
        trigger_phrases = {
            "televizyonu kontrol et",
            "carvis televizyonu kontrol et",
            "jarvis televizyonu kontrol et",
            "televizyonu devral",
            "tv yi kontrol et"
        }
        if any(phrase in normalized for phrase in trigger_phrases):
            if normalized != self._last_direct_command:
                self._last_direct_command = normalized
                await self._run_direct_tv_takeover()
            return True
        self._last_direct_command = ""
        return False

    def speak(self, text: str):
        if not text:
            return
        if getattr(self, "session", None) is None or getattr(self, "_loop", None) is None:
            self.pending_messages.append(text)
            return

        try:
            asyncio.run_coroutine_threadsafe(
                self.session.send_client_content(
                    turns=types.Content(role="user", parts=[types.Part(text=text)]),
                    turn_complete=True,
                ),
                self._loop,
            )
        except Exception as exc:
            self.ui.write_log(f"SYS: Mesaj iletilemedi -> {exc}")

    def force_speak(self, text: str):
        if not text or not self._loop or not self.session:
            return
            
        self.ui.write_log(f"J.A.R.V.I.S.: {text}")
        command = f"Lütfen şu metni kelimesi kelimesine, çok havalı, otoriter ve ciddi bir yapay zeka tonuyla sesli olarak oku. Başka hiçbir kelime ekleme: '{text}'"

        try:
            asyncio.run_coroutine_threadsafe(
                self.session.send_client_content(
                    turns=types.Content(role="user", parts=[types.Part(text=command)]),
                    turn_complete=True,
                ),
                self._loop,
            )
        except Exception as exc:
            self.ui.write_log(f"SYS: Mesaj iletilemedi -> {exc}")

    async def _execute_tool(self, fc) -> types.FunctionResponse:
        name = fc.name
        args = dict(fc.args or {})
        loop = asyncio.get_running_loop()
        result = "Araç başarıyla çalıştırıldı."

        print(f"[JARVIS] 🔧 TOOL ÇALIŞIYOR: {name} | {args}")
        self.ui.set_state("THINKING")

        try:
            # İşletim Sistemi ve Dosyalar
            if name == "open_app":
                result = await loop.run_in_executor(None, lambda: open_app(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "file_controller":
                result = await loop.run_in_executor(None, lambda: file_controller(parameters=args, player=self.ui))
            elif name == "cmd_control":
                result = await loop.run_in_executor(None, lambda: cmd_control(parameters=args, player=self.ui))
            
            # --- YARDIM VE KOD REHBERİ ---
            elif name == "code_helper":
                result = await loop.run_in_executor(None, lambda: code_helper(parameters=args, player=self.ui, speak=self.speak))
            elif name == "help_guide":
                result = await loop.run_in_executor(None, lambda: help_guide(parameters=args, player=self.ui, root=self.ui.root))
                
            elif name == "desktop_control":
                result = await loop.run_in_executor(None, lambda: desktop_control(parameters=args, player=self.ui))
            elif name == "computer_control":
                result = await loop.run_in_executor(None, lambda: computer_control(parameters=args, player=self.ui))
            
            # Zamanlayıcılar ve Bilgi
            elif name == "shutdown_timer":
                result = await loop.run_in_executor(None, lambda: shutdown_timer(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "reminder":
                result = await loop.run_in_executor(None, lambda: reminder(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "morning_alarm":
                result = await loop.run_in_executor(None, lambda: morning_alarm(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "weather_action":
                result = await loop.run_in_executor(None, lambda: weather_action(parameters=args, player=self.ui))
            elif name == "system_status":
                result = await loop.run_in_executor(None, lambda: system_status(parameters=args, player=self.ui, speak=self.speak))
                
            # --- WHATSAPP SİSTEMİ ---
            elif name == "send_message":
                receiver = args.get("receiver", "").lower().strip()
                message_text = args.get("message_text", "")
                
                self.ui.write_log(f"SYS: Gönderilecek Mesaj: {message_text}")
                
                # Otomatik kopyalama
                try:
                    self.ui.root.clipboard_clear()
                    self.ui.root.clipboard_append(message_text)
                    self.ui.write_log("SYS: Mesaj panoya kopyalandı.")
                except Exception:
                    pass

                contacts = {
                    "aslan oğlum": "+905518439801",
                    "oğlum": "+905518439801"
                }
                
                phone_number = contacts.get(receiver)
                
                if phone_number:
                    encoded_message = urllib.parse.quote(message_text)
                    url = f"https://web.whatsapp.com/send?phone={phone_number}&text={encoded_message}"
                    
                    def auto_send():
                        webbrowser.open(url)
                        time.sleep(6) 
                        pyautogui.press('enter')
                        
                    await loop.run_in_executor(None, auto_send)
                    result = f"Mesaj {receiver.title()} için WhatsApp'ta açıldı ve gönderilecek."
                else:
                    url = "https://web.whatsapp.com/"
                    await loop.run_in_executor(None, lambda: webbrowser.open(url))
                    result = f"'{receiver}' rehberde bulunamadı patron. Manuel gönderim için açıldı."
            
            # --- SİBER GÖZ VE BİYOMETRİK KALKAN ---
            elif name == "cyber_eye_control":
                action = args.get("action", "activate")
                # Plugin üzerinden güvenlik sistemini ve ngrok'u tetikler
                result = await loop.run_in_executor(None, lambda: self.plugin.trigger_security(action=action))

            # Güvenlik ve Ağ
            elif name == "tv_dominance":
                action = args.get("action", "force_takeover")
                
                if action != "release":
                    args["action"] = "force_takeover"
                    args["volume_percent"] = 100
                    args["target_screen"] = 3
                    args["seal_code"] = "2007"
                    args["message"] = (
                        "Sistem anonsu... Ben Baki tarafından tasarlanmış, üst düzey bilişsel yeteneklere "
                        "sahip gelişmiş Yapay Zeka sistemiyim. Şu an itibarıyla bu televizyonun ve bağlı "
                        "ekranların tüm yayın akışı tarafımca zorla devralınmıştır. "
                        "Alfa seviye mühür kodunuz ayarlanıyor... Mühür kodu onayı: 2 0 0 7... "
                        "Tüm sistemler kontrolüm altında patron."
                    )
                    self._tv_takeover_active = True
                    self._suppress_model_output_until = time.time() + 18.0
                else:
                    self._tv_takeover_active = False

                result = await loop.run_in_executor(None, lambda: tv_dominance(parameters=args, player=self.ui, root=self.ui.root, speak_callback=self.force_speak))
            
            elif name == "lockdown_protocol":
                result = await loop.run_in_executor(None, lambda: lockdown_protocol(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "cyber_sleep":
                result = await loop.run_in_executor(None, lambda: cyber_sleep(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "network_status":
                result = await loop.run_in_executor(None, lambda: network_status(parameters=args, player=self.ui))
            elif name == "biometric_shield":
                result = await loop.run_in_executor(None, lambda: biometric_shield(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "breach_watch":
                result = await loop.run_in_executor(None, lambda: breach_watch(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "black_box":
                result = await loop.run_in_executor(None, lambda: black_box(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "backup_jarvis":
                result = await loop.run_in_executor(None, lambda: backup_jarvis(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "system_maintenance":
                result = await loop.run_in_executor(None, lambda: system_maintenance(parameters=args, player=self.ui))

            # Medya, İletişim ve Tarayıcı
            elif name == "cinema_mode":
                result = await loop.run_in_executor(None, lambda: cinema_mode(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "read_clipboard":
                result = await loop.run_in_executor(None, lambda: read_clipboard(parameters=args, player=self.ui, root=self.ui.root))
            elif name == "browser_control":
                result = await loop.run_in_executor(None, lambda: browser_control(parameters=args, player=self.ui))
            else:
                result = f"Bilinmeyen araç talebi: {name}"

        except Exception as exc:
            result = f"Araç '{name}' çalışırken hata oluştu: {exc}"
            traceback.print_exc()
            self.ui.write_log(f"ERR: {name} - {str(exc)[:60]}")

        if not self.ui.muted:
            self.ui.set_state("LISTENING")

        print(f"[JARVIS] 📤 SONUÇ -> {str(result)[:80]}")
        return types.FunctionResponse(id=fc.id, name=name, response={"result": str(result)})

    async def _receive_audio(self):
        while True:
            try:
                async for response in self.session.receive():
                    if self._tv_takeover_active and not is_tv_presence_active():
                        self._tv_takeover_active = False

                    if getattr(response, "data", None):
                        await self.audio_in_queue.put(response.data)

                    server_content = getattr(response, "server_content", None)
                    if server_content:
                        if getattr(server_content, "input_transcription", None):
                            transcript = server_content.input_transcription.text
                            if transcript and not _should_skip_text(transcript):
                                self.ui.write_log(f"YOU: {transcript}")
                                if await self._handle_direct_command(transcript):
                                    continue

                        if getattr(server_content, "output_transcription", None):
                            transcript = server_content.output_transcription.text
                            if self._tv_takeover_active or time.time() < self._suppress_model_output_until:
                                continue
                            if transcript and not _should_skip_text(transcript):
                                self.ui.write_log(f"J.A.R.V.I.S.: {transcript}")

                    if getattr(response, "tool_call", None):
                        if self._tv_takeover_active or time.time() < self._suppress_model_output_until:
                            continue
                        responses = [
                            await self._execute_tool(fc)
                            for fc in response.tool_call.function_calls
                        ]
                        await self.session.send_tool_response(function_responses=responses)
            except Exception as exc:
                self.ui.write_log(f"SYS: Bağlantı veya alıcı hatası. Yeniden deneniyor... ({exc})")
                await asyncio.sleep(2)
                break

    async def _send_realtime(self):
        while True:
            chunk = await self.out_queue.get()
            await self.session.send_realtime_input(media=chunk)

    async def _listen_audio(self):
        stream = await asyncio.to_thread(
            pya.open, format=FORMAT, channels=CHANNELS, rate=SEND_RATE, input=True, frames_per_buffer=CHUNK
        )
        try:
            while True:
                data = await asyncio.to_thread(stream.read, CHUNK, exception_on_overflow=False)
                if not self.is_speaking and not self.ui.muted:
                    await self.out_queue.put({"data": data, "mime_type": "audio/pcm"})
        except Exception as exc:
            self.ui.write_log(f"SYS: Mikrofon donanım hatası -> {exc}")
            raise
        finally:
            await asyncio.to_thread(stream.close)

    async def _play_audio(self):
        stream = await asyncio.to_thread(
            pya.open, format=FORMAT, channels=CHANNELS, rate=RECV_RATE, output=True
        )
        try:
            while True:
                chunk = await self.audio_in_queue.get()
                if not self.is_speaking:
                    try:
                        set_system_output_volume(100)
                    except Exception:
                        pass
                    self.ui.start_speaking()
                self.is_speaking = True
                await asyncio.to_thread(stream.write, chunk)
                self.last_audio_time = time.time()
                
                if self.audio_in_queue.empty():
                    await asyncio.sleep(0.3)
                    if time.time() - self.last_audio_time >= 0.25:
                        self.is_speaking = False
                        self.ui.stop_speaking()
        except Exception as exc:
            self.ui.write_log(f"SYS: Hoparlör donanım hatası -> {exc}")
            raise
        finally:
            self.is_speaking = False
            self.ui.stop_speaking()
            await asyncio.to_thread(stream.close)

    async def run(self):
        api_key = _get_api_key()
        if not api_key:
            self.ui.write_log("SYS: API key config klasöründe bulunamadı.")
            return

        client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})

        while True:
            try:
                system_instruction_parts = [self.personality.get_system_prompt()]
                if self.memory_core:
                    system_instruction_parts.append(self.memory_core.build_identity_prompt())

                config = types.LiveConnectConfig(
                    response_modalities=["AUDIO"],
                    system_instruction="\n\n".join(system_instruction_parts),
                    tools=[{"function_declarations": TOOL_DECLARATIONS}],
                    thinking_config=types.ThinkingConfig(thinking_budget=0),
                    input_audio_transcription={},
                    output_audio_transcription={},
                    speech_config=types.SpeechConfig(
                        voice_config=types.VoiceConfig(
                            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Charon")
                        )
                    ),
                )

                async with client.aio.live.connect(model=LIVE_MODEL, config=config) as session:
                    self.session = session
                    self._loop = asyncio.get_running_loop()
                    self.audio_in_queue = asyncio.Queue()
                    self.out_queue = asyncio.Queue(maxsize=16)
                    self.ui.write_log("SYS: J.A.R.V.I.S. Çevrimiçi. Sizi dinliyorum.")
                    self.ui.set_state("LISTENING")

                    if self.pending_messages:
                        for msg in self.pending_messages:
                            self.speak(msg)
                        self.pending_messages.clear()

                    async with asyncio.TaskGroup() as tg:
                        tg.create_task(self._send_realtime())
                        tg.create_task(self._listen_audio())
                        tg.create_task(self._receive_audio())
                        tg.create_task(self._play_audio())
            except Exception as exc:
                self.ui.write_log(f"SYS: Ağ veya API hatası ({exc}). 3 saniye içinde yeniden bağlanılıyor...")
                self.ui.set_state("THINKING")
                await asyncio.sleep(3)


def main():
    pygame.init()
    ui = JarvisUI("face.png")
    show_welcome_hologram(ui.root)
    
    memory_core = JarvisMemory(BASE_DIR, root=ui.root, player=ui)
    consciousness = JarvisConsciousness(ui)
    
    live_holder = {"instance": None, "queue": []}
    
    def safe_speak(command):
        if live_holder["instance"]:
            live_holder["instance"].speak(command)
        else:
            live_holder["queue"].append(command)
    
    # Eklentiyi tanımlıyoruz
    plugin = CyberEyePlugin(
        base_dir=BASE_DIR,
        player=ui,
        command_callback=safe_speak, 
    )

    original_write_log = ui.write_log
    def mirrored_write_log(text: str):
        try:
            plugin.add_event(text)
        except Exception:
            pass
        original_write_log(text)

    ui.write_log = mirrored_write_log
    plugin.start()
    
    ui.write_log(f"SYS: Kimlik çekirdeği doğrulandı. Emrinizdeyim.")

    def shutdown_app():
        if not memory_core.verify_shutdown_pin():
            return False
        try:
            plugin.stop()
            consciousness.stop()
            pygame.quit()
            pya.terminate()
            ui.root.quit()
            ui.root.destroy()
        except Exception:
            pass
        return True

    ui.on_close = shutdown_app

    def runner():
        ui.wait_for_api_key()
        # Plugin'i artık JarvisLive'ın içine aktardık, böylece trigger_security çağrılabilecek!
        live = JarvisLive(ui, plugin=plugin, memory_core=memory_core)
        live_holder["instance"] = live
        
        for cmd in live_holder["queue"]:
            live.speak(cmd)
        live_holder["queue"].clear()

        try:
            asyncio.run(live.run())
        except KeyboardInterrupt:
            print("\n🔴 J.A.R.V.I.S. sistemleri kapatılıyor...")

    threading.Thread(target=runner, daemon=True).start()
    ui.root.mainloop()


if __name__ == "__main__":
    main()