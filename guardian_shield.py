import os
import glob
import tkinter as tk
import winsound

def guardian_shield(parameters=None, player=None, root=None):
    try:
        if player: player.write_log("SYS: 💽 Gardiyan devrede. İndirilenler taranıyor...")
        
        # Windows sürümünden bağımsız olarak Downloads klasörünü bul
        downloads_folder = os.path.join(os.environ.get('USERPROFILE', 'C:\\'), 'Downloads')
        if not os.path.exists(downloads_folder):
            return "İndirilenler klasörü bulunamadı patron."

        list_of_files = glob.glob(downloads_folder + '\\*')
        
        if not list_of_files:
            return "İndirilenler klasörünüz tamamen temiz patron. Hiç dosya yok."
            
        # En son indirilen dosyayı bul
        latest_file = max(list_of_files, key=os.path.getctime)
        file_name = os.path.basename(latest_file)
        
        # Dosya tehlikeli bir formatta mı?
        is_danger = latest_file.lower().endswith(('.exe', '.bat', '.cmd', '.vbs', '.js', '.msi'))

        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.95)
                hud.geometry("450x120+10+10")
                
                # Tehlikeliyse ekranı kırmızı yap, güvenliyse turuncu
                bg_color = "#330000" if is_danger else "#331a00"
                fg_color = "#ff3333" if is_danger else "#ffb366"
                hud.configure(bg=bg_color)
                
                tk.Label(hud, text="💽 GARDİYAN KALKANI", font=("Courier", 12, "bold"), fg=fg_color, bg=bg_color).pack(pady=5)
                tk.Label(hud, text=f"Son Dosya: {file_name[:35]}...", font=("Courier", 10), fg="white", bg=bg_color).pack()
                
                if is_danger:
                    tk.Label(hud, text="DİKKAT: Şüpheli (Çalıştırılabilir) dosya tespit edildi!", font=("Courier", 9, "bold"), fg="red", bg=bg_color).pack()
                    winsound.Beep(1000, 500) # Sert uyarı sesi
                else:
                    winsound.Beep(500, 200) # Normal uyarı sesi
                    
                root.after(5000, hud.destroy)
            except: pass
        
        if is_danger:
            return f"Gardiyan kalkanı uyarısı! En son indirilen dosya olan {file_name}, çalıştırılabilir bir formatta. Lütfen dikkatli olun."
        else:
            return f"Son indirilen dosya {file_name}. Görünüşe göre güvenli patron."

    except Exception as e:
        return f"Gardiyan kalkanı tarama sırasında bir hata ile karşılaştı: {str(e)}"