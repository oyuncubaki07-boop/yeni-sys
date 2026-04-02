import subprocess
import time
from typing import Any, Callable, Optional

class JarvisActionProtocol:
    def __init__(self, player: Any = None):
        self.player = player
        self.sovereignty = "Practical"
        self.evolution_rate = "Continuous"
        self.nexus_linked = False

    def log(self, message: str) -> None:
        """Sistem günlüğüne mesaj yazar."""
        if self.player and hasattr(self.player, "write_log"):
            self.player.write_log(f"SYS: {message}")

    def ensure_app_running(self, command: str, warmup_seconds: float = 0.6) -> bool:
        """Belirtilen komutu güvenli bir alt süreç olarak çalıştırır."""
        try:
            subprocess.Popen(
                command, 
                shell=True, 
                stdout=subprocess.DEVNULL, 
                stderr=subprocess.DEVNULL
            )
            time.sleep(warmup_seconds)
            return True
        except Exception as exc:
            self.log(f"Uygulama hazırlığı başarısız oldu: {exc}")
            return False

    def execute_with_fallback(
        self, 
        action_name: str, 
        primary: Callable, 
        fallback: Optional[Callable] = None, 
        success_message: str = "", 
        failure_message: str = ""
    ) -> Any:
        """Öncelikli işlevi dener, başarısız olursa yedek (fallback) işlevi çalıştırır."""
        try:
            result = primary()
            if success_message:
                self.log(success_message)
            return result
        except Exception as primary_exc:
            self.log(f"'{action_name}' bir engelle karşılaştı: {primary_exc}")
            if fallback is not None:
                try:
                    result = fallback()
                    if success_message:
                        self.log(f"'{action_name}' alternatif protokolle tamamlandı.")
                    return result
                except Exception as fallback_exc:
                    self.log(f"'{action_name}' alternatif protokolü de başarısız oldu: {fallback_exc}")
            
            return failure_message or f"'{action_name}' şu an tamamlanamadı."