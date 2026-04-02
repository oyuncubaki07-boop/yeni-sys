import hashlib
import json
from copy import deepcopy
from pathlib import Path
from tkinter import simpledialog


DEFAULT_PROFILE = {
    "identity": {
        "full_name": "Baki",
        "preferred_title": "Efendim",
        "birthday": "",
    },
    "contact": {
        "email": "",
        "phone": "",
    },
    "environment": {
        "city": "Konya",
        "setup": "3-Monitors / Opera GX",
        "productive_hours": "20:00-02:00",
        "music": "",
    },
    "projects": [],
    "devices": {
        "tv": {
            "preferred_ip": "",
            "last_status": "unknown",
            "preferred_audio_device": "ONVO_42OV6000F",
        }
    },
    "behavior": {
        "blacklisted_methods": [],
    },
    "learned_knowledge": [],
    "security": {
        "shutdown_pin_hash": "",
    },
}

MOJIBAKE_REPLACEMENTS = {
    "Ä°": "İ",
    "Ä±": "ı",
    "Ã¼": "ü",
    "Ãœ": "Ü",
    "Ã¶": "ö",
    "Ã–": "Ö",
    "Ã§": "ç",
    "Ã‡": "Ç",
    "ÄŸ": "ğ",
    "Äž": "Ğ",
    "ÅŸ": "ş",
    "Åž": "Ş",
    "â€”": "-",
    "â€“": "-",
    "â€™": "'",
    "â€œ": '"',
    "â€": '"',
}


def _repair_text(value):
    if isinstance(value, str):
        fixed = value
        for broken, clean in MOJIBAKE_REPLACEMENTS.items():
            fixed = fixed.replace(broken, clean)
        return fixed
    if isinstance(value, list):
        return [_repair_text(item) for item in value]
    if isinstance(value, dict):
        return {key: _repair_text(item) for key, item in value.items()}
    return value


def _deep_merge(base: dict, incoming: dict) -> dict:
    result = deepcopy(base)
    for key, value in incoming.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


class JarvisMemory:
    def __init__(self, base_dir: Path, root=None, player=None):
        self.base_dir = Path(base_dir)
        self.root = root
        self.player = player
        self.profile_path = self.base_dir / "memory" / "user_profile.json"
        self.profile_path.parent.mkdir(parents=True, exist_ok=True)
        self.user_data = self.load_memory()

    def _log(self, message: str):
        if self.player and hasattr(self.player, "write_log"):
            self.player.write_log(f"SYS: {message}")

    def _hash_pin(self, pin: str) -> str:
        return hashlib.sha256(pin.encode("utf-8")).hexdigest()

    def _ask(self, title: str, prompt: str, default: str = "") -> str:
        if self.root is None:
            return default
        try:
            value = simpledialog.askstring(title, prompt, initialvalue=default, parent=self.root)
            return (value or default).strip()
        except Exception:
            return default

    def _normalize_profile(self, data: dict) -> dict:
        normalized = _deep_merge(DEFAULT_PROFILE, _repair_text(data or {}))
        if not isinstance(normalized.get("projects"), list):
            normalized["projects"] = []
        if not isinstance(normalized.get("learned_knowledge"), list):
            normalized["learned_knowledge"] = []
        return normalized

    def load_memory(self):
        if not self.profile_path.exists():
            return self.first_meeting_protocol()

        try:
            with open(self.profile_path, "r", encoding="utf-8") as file:
                raw_data = json.load(file)
        except Exception:
            return self.first_meeting_protocol()

        normalized = self._normalize_profile(raw_data)
        if normalized != raw_data:
            self.save_memory(normalized, log_message=False)
            self._log("Hafiza profili onarildi ve guncellendi.")
        return normalized

    def save_memory(self, data: dict, log_message: bool = False):
        normalized = self._normalize_profile(data)
        with open(self.profile_path, "w", encoding="utf-8") as file:
            json.dump(normalized, file, ensure_ascii=False, indent=2)
        self.user_data = normalized
        if log_message:
            self._log("Kalici hafiza guncellendi.")

    def first_meeting_protocol(self):
        self._log("Ilk tanisma protokolu baslatiliyor.")
        full_name = self._ask("Kimlik", "Tam adinizi nasil kaydedeyim?", "Baki")
        preferred_title = self._ask("Hitap", "Size en sik nasil hitap etmemi istersiniz?", "Efendim")
        birthday = self._ask("Dogum Gunu", "Dogum gununuzu nasil kaydedeyim?", "")
        email = self._ask("E-posta", "Oncelikli e-posta adresiniz nedir?", "")
        phone = self._ask("Telefon", "Telefon numaranizi nasil kaydedeyim?", "")
        city = self._ask("Sehir", "Ana operasyon sehrinizi kaydedeyim.", "Konya")
        setup = self._ask("Kurulum", "Kurulum notu nedir?", "3-Monitors / Opera GX")
        projects = self._ask(
            "Projeler",
            "Ana projelerinizi virgulle ayirarak yazin.",
            "Ertugrul Dugun Yemekleri, Erenler Etli Ekmek",
        )
        productive_hours = self._ask("Ritim", "En uretken oldugunuz saatler?", "20:00-02:00")
        music = self._ask("Muzik", "Calisirken ne dinlemeyi seversiniz?", "")
        pin = self._ask("Muhur Kodu", "4 haneli kapanis muhur kodunu belirleyin.", "2007")
        if not (pin.isdigit() and len(pin) == 4):
            pin = "2007"

        data = _deep_merge(
            DEFAULT_PROFILE,
            {
                "identity": {
                    "full_name": full_name,
                    "preferred_title": preferred_title,
                    "birthday": birthday,
                },
                "contact": {
                    "email": email,
                    "phone": phone,
                },
                "environment": {
                    "city": city,
                    "setup": setup,
                    "productive_hours": productive_hours,
                    "music": music,
                },
                "projects": [item.strip() for item in projects.split(",") if item.strip()],
                "devices": {
                    "tv": {
                        "preferred_ip": "",
                        "last_status": "unknown",
                    }
                },
                "security": {
                    "shutdown_pin_hash": self._hash_pin(pin),
                },
            },
        )
        self.save_memory(data)
        self._log(f"Kimlik hafizasi olusturuldu. Hos geldiniz, {preferred_title}.")
        return self.user_data

    def remember(self, note: str):
        note = _repair_text((note or "").strip())
        if not note:
            return
        knowledge = self.user_data.setdefault("learned_knowledge", [])
        if note not in knowledge:
            knowledge.append(note)
            self.save_memory(self.user_data, log_message=True)
            self._log("Yeni bilgi hafizaya islendi.")

    def remember_project(self, project_name: str):
        project_name = _repair_text((project_name or "").strip())
        if not project_name:
            return
        projects = self.user_data.setdefault("projects", [])
        if project_name not in projects:
            projects.append(project_name)
            self.save_memory(self.user_data, log_message=True)

    def set_preferred_tv_ip(self, ip_address: str):
        ip_address = (ip_address or "").strip()
        self.user_data.setdefault("devices", {}).setdefault("tv", {})["preferred_ip"] = ip_address
        self.save_memory(self.user_data, log_message=True)

    def get_preferred_tv_ip(self) -> str:
        return self.user_data.get("devices", {}).get("tv", {}).get("preferred_ip", "")

    def get_preferred_tv_audio_device(self) -> str:
        return self.user_data.get("devices", {}).get("tv", {}).get("preferred_audio_device", "ONVO_42OV6000F")

    def set_tv_status(self, status: str):
        self.user_data.setdefault("devices", {}).setdefault("tv", {})["last_status"] = status
        self.save_memory(self.user_data, log_message=False)

    def mark_method_failed(self, method_name: str):
        method_name = (method_name or "").strip().lower()
        if not method_name:
            return
        methods = self.user_data.setdefault("behavior", {}).setdefault("blacklisted_methods", [])
        if method_name not in methods:
            methods.append(method_name)
            self.save_memory(self.user_data, log_message=True)

    def is_method_blacklisted(self, method_name: str) -> bool:
        method_name = (method_name or "").strip().lower()
        methods = self.user_data.get("behavior", {}).get("blacklisted_methods", [])
        return method_name in methods

    def get_display_name(self) -> str:
        return self.user_data.get("identity", {}).get("preferred_title", "Efendim")

    def get_contextual_title(self, mode: str = "general") -> str:
        preferred = self.get_display_name()
        mapping = {
            "code": "Mimar",
            "gaming": "Stratejist",
            "route": "Komutan",
            "tv": "Komutan",
            "general": preferred,
        }
        return mapping.get(mode, preferred)

    def build_identity_prompt(self) -> str:
        identity = self.user_data.get("identity", {})
        environment = self.user_data.get("environment", {})
        projects = ", ".join(self.user_data.get("projects", []))
        learned = ", ".join(self.user_data.get("learned_knowledge", [])[:10])
        return (
            f"Kullanicinin adi: {identity.get('full_name', 'Bilinmiyor')}.\n"
            f"Tercih edilen hitap: {identity.get('preferred_title', 'Efendim')}.\n"
            f"Ana sehir: {environment.get('city', 'Konya')}.\n"
            f"Kurulum: {environment.get('setup', '3-Monitors / Opera GX')}.\n"
            f"Ana projeler: {projects or 'Belirtilmedi'}.\n"
            f"Ogrenilmis bilgiler: {learned or 'Henuz yok'}.\n"
            f"Kara listeye alinmis yontemler: {', '.join(self.user_data.get('behavior', {}).get('blacklisted_methods', [])) or 'Yok'}.\n"
            "Hitaplarini baglama gore dinamik sec; genel islerde tercih edilen hitabi kullan."
        )

    def verify_shutdown_pin(self) -> bool:
        if self.root is None:
            return True
        try:
            entered = simpledialog.askstring(
                "Muhur Kodu",
                "Efendim, kapanis icin 4 haneli muhur kodunu onaylayin.",
                show="*",
                parent=self.root,
            )
        except Exception:
            return False

        if not entered:
            self._log("Kapanis protokolu iptal edildi.")
            return False

        expected_hash = self.user_data.get("security", {}).get("shutdown_pin_hash", "")
        if self._hash_pin(entered.strip()) == expected_hash:
            self._log("Muhur dogrulandi. Guvenli kapanis baslatiliyor.")
            return True

        self._log("Hatali muhur kodu. Sistem gorev basinda kaliyor.")
        return False
