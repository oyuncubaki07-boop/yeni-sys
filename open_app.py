import subprocess

def open_app(parameters=None, player=None, root=None) -> str:
    params = parameters or {}
    app_name = params.get("app_name", "").strip()

    if not app_name:
        return "Hangi uygulamayı açmamı istediğinizi belirtmediniz patron."

    if player: 
        player.write_log(f"SYS: 🚀 Uygulama başlatılıyor -> {app_name}")

    try:
        # Öncelikli yöntem (Windows Start Komutu)
        result = subprocess.run(f'start {app_name}', shell=True, capture_output=True)
        if result.returncode == 0:
            return f"{app_name} başarıyla başlatıldı."
        
        # Eğer start komutu başarısız olursa, alternatif yöntem (Explorer üzerinden çağırma)
        result2 = subprocess.run(f'explorer {app_name}:', shell=True, capture_output=True)
        if result2.returncode == 0:
            return f"{app_name} başarıyla çalıştırıldı."

        # Her iki yöntem de çalışmazsa
        return f"{app_name} adlı uygulamayı bulamadım. Lütfen yüklü olduğundan veya tam adını söylediğinizden emin olun."
        
    except Exception as e:
        if player: player.write_log(f"SYS: Uygulama açma hatası: {e}")
        return f"{app_name} açılırken bir sistem engeliyle karşılaştık."