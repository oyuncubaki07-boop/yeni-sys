import urllib.request
import xml.etree.ElementTree as ET
import tkinter as tk
import winsound

def get_news():
    try:
        # TRT Haber RSS Son Dakika Ağı
        req = urllib.request.Request("https://www.trthaber.com/manset_articles.rss", headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            xml_data = response.read()
        
        root = ET.fromstring(xml_data)
        news_list = []
        # Sadece en kritik ilk 3 haberi al
        for item in root.findall('.//item')[:3]:
            title = item.find('title').text
            news_list.append(title)
        return news_list
    except Exception as e:
        return ["Haber ağlarına bağlanılamadı efendim."]

def news_briefing(parameters=None, player=None, root=None):
    if player: player.write_log("SYS: Dünya gündemi uydulardan çekiliyor...")
    
    news = get_news()
    
    # Ekrana Çıkan Fütüristik Haber Paneli
    if root:
        hud = tk.Toplevel(root)
        hud.overrideredirect(True)
        hud.attributes("-topmost", True, "-alpha", 0.9)
        hud.geometry("480x200+10+10")
        hud.configure(bg="#00111a") # Koyu Lacivert/Siyah
        
        tk.Label(hud, text="🌍 DÜNYA GÜNDEMİ", font=("Courier", 12, "bold"), fg="#00e6e6", bg="#00111a").pack(pady=10)
        
        for n in news:
            tk.Label(hud, text=f"▪ {n}", font=("Courier", 9), fg="white", bg="#00111a", wraplength=450, justify="left").pack(anchor="w", padx=15, pady=3)
        
        winsound.Beep(600, 150); winsound.Beep(900, 200)
        root.after(12000, hud.destroy) # 12 saniye sonra otomatik kapanır
        
    # J.A.R.V.I.S.'in sesli okuması için metni hazırla
    if len(news) == 1 and "bağlanılamadı" in news[0]:
        return "Bağlantı sorunu var patron, uydulardan gündemi çekemedim."
        
    news_text = "Patron, dünyada şu an ana gündem başlıkları şunlar: " + ". ".join(news) + ". Sizin için başka bir rapor hazırlayayım mı?"
    return news_text