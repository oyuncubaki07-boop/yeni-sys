import subprocess
import time

def network_status(parameters=None, player=None) -> str:
    if player: player.write_log("SYS: 🌐 Ağ bağlantıları denetleniyor...")
    
    try:
        # Google DNS'e 2 kez ping at (Hızlı sonuç için)
        result = subprocess.run("ping -n 2 8.8.8.8", shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            # Gecikme süresini (ms) ayıklama
            output = result.stdout.lower()
            if "average" in output or "ortalama" in output:
                # "Ortalama = 24ms" gibi bir satırı bulup almak için basit parçalama
                lines = output.split('\n')
                for line in lines:
                    if "ms" in line and ("average" in line or "ortalama" in line):
                        return f"Ağ bağlantımız stabil patron. Gecikme süresi: {line.split()[-1]}"
            
            return "İnternet bağlantımız aktif ve stabil durumda."
        else:
            return "Patron, internet bağlantısında sorun tespit ettim. Dış ağlara erişim sağlanamıyor."
            
    except Exception as exc:
        if player: player.write_log(f"SYS: Ağ kontrol hatası: {exc}")
        return "Ağ modülünde bir tanı hatası oluştu."