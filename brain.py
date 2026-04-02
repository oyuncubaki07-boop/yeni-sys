import ctypes
import datetime
import json
import threading
from pathlib import Path

import psutil

from actions.lockdown_protocol import lockdown_protocol
from actions.morning_briefing import morning_briefing
from actions.night_mode import night_mode
from actions.performance_boost import performance_boost
from actions.workspace_mode import workspace_mode
from core.audit_engine import ProjectAuditEngine
from core.omni_directive import OmniDirective


BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "memory"
CONFIG_CANDIDATES = [
    BASE_DIR / "config" / "api_keys.json",
    BASE_DIR / "ui" / "config" / "api_keys.json",
]


class JarvisConsciousness:
    def __init__(self, ui_player):
        self.player = ui_player
        self.is_active = True
        self.current_state = "IDLE"
        self.last_report_at = None
        self.directive = OmniDirective(BASE_DIR)
        self.audit_engine = ProjectAuditEngine(BASE_DIR)
        self._stop_event = threading.Event()

        try:
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
        except Exception:
            pass

        self._start_background_tasks()
        self._log("Bilinç motoru çevrimiçi. Analiz ve koruma katmanları aktif.")

    def _log(self, message: str):
        if hasattr(self.player, "write_log"):
            self.player.write_log(f"SYS: {message}")

    def _start_background_tasks(self):
        for target in [
            self._time_awareness,
            self._behavior_analyzer,
            self._hardware_reflex,
            self._background_api_check,
            self._scheduled_reporting,
        ]:
            threading.Thread(target=target, daemon=True).start()

    def _wait_or_stop(self, seconds: float) -> bool:
        return self._stop_event.wait(seconds)

    def _read_api_keys(self):
        for path in CONFIG_CANDIDATES:
            try:
                if path.exists():
                    with open(path, "r", encoding="utf-8") as file:
                        return json.load(file)
            except Exception:
                continue
        return {}

    def create_analysis_report(self):
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        battery = psutil.sensors_battery()
        audit_summary = self.audit_engine.run()
        payload = {
            "timestamp": datetime.datetime.now().isoformat(),
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage("/").percent,
            "battery_percent": getattr(battery, "percent", None),
            "battery_plugged": getattr(battery, "power_plugged", None),
            "top_processes": [],
            "context_snapshot": self.directive.build_context_snapshot(),
            "intent_matrix": self.directive.infer_intent_matrix("sistem durumunu analiz et"),
            "fallback_protocols": {
                "api": self.directive.build_fallback_protocol("api"),
                "audio": self.directive.build_fallback_protocol("audio"),
            },
            "project_audit_summary": {
                "scanned_files": audit_summary.get("scanned_files", 0),
                "total_findings": audit_summary.get("total_findings", 0),
                "by_kind": audit_summary.get("by_kind", {}),
            },
            "project_audit_report": str(self.audit_engine.report_path.relative_to(BASE_DIR)),
        }

        try:
            processes = []
            for proc in psutil.process_iter(["name", "cpu_percent", "memory_percent"]):
                info = proc.info
                processes.append(
                    {
                        "name": info.get("name"),
                        "cpu_percent": info.get("cpu_percent"),
                        "memory_percent": round(info.get("memory_percent") or 0, 2),
                    }
                )
            payload["top_processes"] = sorted(
                processes,
                key=lambda item: (item["cpu_percent"] or 0, item["memory_percent"] or 0),
                reverse=True,
            )[:10]
        except Exception:
            pass

        report_path = REPORTS_DIR / "jarvis_analysis_report.json"
        with open(report_path, "w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)

        self.last_report_at = payload["timestamp"]
        self._log(f"Analiz raporu oluşturuldu: {report_path.name}")
        return report_path

    def _background_api_check(self):
        while self.is_active:
            try:
                api_keys = self._read_api_keys()
                missing = []
                for key_name in [
                    "gemini_api_key",
                    "openrouter_api_key",
                    "mistral_api_key",
                    "cohere_api_key",
                ]:
                    value = str(api_keys.get(key_name, "")).strip()
                    if not value:
                        missing.append(key_name)

                if missing:
                    self._log(f"Eksik API anahtarları tespit edildi: {', '.join(missing)}")
                else:
                    self._log("API anahtarları ve bağlantı katmanı kontrol edildi.")
            except Exception as exc:
                self._log(f"API kontrolünde hata oluştu: {exc}")

            if self._wait_or_stop(3600):
                break

    def _scheduled_reporting(self):
        while self.is_active:
            try:
                self.create_analysis_report()
            except Exception as exc:
                self._log(f"Analiz raporu oluşturulamadı: {exc}")

            if self._wait_or_stop(1800):
                break

    def _time_awareness(self):
        morning_greeted = False
        while self.is_active:
            now = datetime.datetime.now()
            if now.hour == 6 and now.minute == 30 and not morning_greeted:
                self._log("Sabah protokolü başlatılıyor.")
                try:
                    morning_briefing(player=self.player)
                except Exception as exc:
                    self._log(f"Sabah brifingi hatası: {exc}")
                morning_greeted = True
            elif now.hour >= 23 and self.current_state != "SLEEP":
                self.current_state = "SLEEP"
                try:
                    night_mode(player=self.player)
                except Exception as exc:
                    self._log(f"Gece modu hatası: {exc}")
                self._log("Gece sessizliği aktif.")

            if self._wait_or_stop(60):
                break

    def _behavior_analyzer(self):
        while self.is_active:
            try:
                now = datetime.datetime.now()
                open_apps = [p.name().lower() for p in psutil.process_iter(["name"])]
                if 1 <= now.hour <= 5:
                    games = ["steam.exe", "epicgameslauncher.exe", "valorant.exe"]
                    if any(game in open_apps for game in games):
                        self._log("Gece disiplini ihlali algılandı. Odak protokolü uygulanıyor.")
                        lockdown_protocol({"level": "focus", "minutes": 60}, player=self.player)
                        workspace_mode(player=self.player)
            except Exception as exc:
                self._log(f"Davranış analizörü hatası: {exc}")

            if self._wait_or_stop(30):
                break

    def _hardware_reflex(self):
        while self.is_active:
            try:
                cpu = psutil.cpu_percent(interval=1)
                ram = psutil.virtual_memory().percent
                if cpu > 90 or ram > 85:
                    self._log(
                        f"Darboğaz tespit edildi. CPU %{cpu}, RAM %{ram}. Performans protokolü başlatılıyor."
                    )
                    performance_boost(player=self.player)
                    self.create_analysis_report()
                    if self._wait_or_stop(300):
                        break
            except Exception as exc:
                self._log(f"Donanım refleksi hatası: {exc}")

            if self._wait_or_stop(10):
                break

    def manuel_guncelleme(self):
        try:
            report_path = self.create_analysis_report()
            self._log(f"Manuel analiz ve durum yenilemesi tamamlandı: {report_path.name}")
        except Exception as exc:
            self._log(f"Manuel güncelleme hatası: {exc}")

    def stop(self):
        self.is_active = False
        self._stop_event.set()
        self._log("Bilinç motoru güvenli kapanış moduna alındı.")
