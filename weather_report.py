import requests

def weather_action(parameters=None, player=None) -> str:
    params = parameters or {}
    city = params.get("city", "Konya").strip() # Varsayılan konum
    
    if player: 
        player.write_log(f"SYS: 🌤️ Hava durumu çekiliyor -> {city}")
        
    try:
        # Hızlı ve API Key gerektirmeyen wttr.in servisi (Türkçe formatında)
        url = f"https://wttr.in/{city}?format=%t+%C+%w"
        
        # Sistemin donmasını engellemek için 5 saniyelik timeout eklendi
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            weather_data = response.text.strip()
            # Örn Çıktı: +15°C Clear 11km/h
            return f"{city} için anlık hava durumu: {weather_data}. Başka bir arzunuz var mı patron?"
        else:
            return f"{city} şehri için hava durumu sunucusuna ulaşılamadı. (Hata kodu: {response.status_code})"
            
    except requests.exceptions.Timeout:
        if player: player.write_log("SYS: Hava durumu sunucusu zaman aşımına uğradı.")
        return "Hava durumu verisine ulaşmak çok uzun sürdü, ağ bağlantınızı kontrol edin."
    except Exception as exc:
        if player: player.write_log(f"SYS: Hava durumu modülü hatası: {exc}")
        return f"Hava durumu çekilirken beklenmedik bir hata oluştu: {exc}"