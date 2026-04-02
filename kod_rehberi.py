import tkinter as tk
from tkinter import ttk

def kod_rehberi (parameters=None, player=None, root=None):
    # Eğer root yoksa yeni bir pencere oluştur, varsa üzerine aç
    help_win = tk.Toplevel(root) if root else tk.Tk()
    help_win.title("J.A.R.V.I.S. - SİSTEM KOD REHBERİ V2.0")
    
    # EKRANI BÜYÜTTÜK VE MERKEZE ALDIK
    width, height = 900, 700
    screen_width = help_win.winfo_screenwidth()
    screen_height = help_win.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    help_win.geometry(f"{width}x{height}+{x}+{y}")
    
    help_win.configure(bg="#050505")
    help_win.attributes("-topmost", True)

    # Başlık
    header = tk.Label(help_win, text="🛡️ MARK-XXX SİSTEM OPERASYON REHBERİ", 
                     font=("Courier", 20, "bold"), fg="#00ffff", bg="#050505", pady=20)
    header.pack()

    # Kaydırılabilir Alan (Scrollbar)
    container = tk.Frame(help_win, bg="#050505")
    container.pack(fill="both", expand=True, padx=20, pady=10)
    
    canvas = tk.Canvas(container, bg="#050505", highlightthickness=0)
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#050505")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    # KOMUT LİSTESİ (DÜZENLİ VE KATEGORİZE)
    commands = {
        "🔐 GÜVENLİK PROTOKOLLERİ": [
            ("cyber_eye_control", "Biyometrik Kalkanı ve Telsizi açar."),
            ("biometric_shield", "Yerel yüz tanıma sistemini başlatır."),
            ("lockdown_protocol", "Sistemi anında kilitler (Win+L)."),
            ("breach_watch", "Veri sızıntısı taraması yapar.")
        ],
        "🖥️ SİSTEM VE DOSYA KONTROLÜ": [
            ("system_status", "CPU, RAM ve donanım sağlığını raporlar."),
            ("file_controller", "Dosya okuma, silme ve listeleme."),
            ("open_app", "Yüklü uygulamaları isimle başlatır."),
            ("cmd_control", "Terminal komutlarını güvenli çalıştırır.")
        ],
        "🌐 İLETİŞİM VE MEDYA": [
            ("send_message", "WhatsApp üzerinden otomatik mesaj iletir."),
            ("cinema_mode", "Masaüstünü temizler ve sinema moduna geçer."),
            ("browser_control", "Web araması yapar veya URL açar."),
            ("tv_dominance", "Bağlı ekranların kontrolünü devralır.")
        ],
        "⚙️ BAKIM VE OTOMASYON": [
            ("system_maintenance", "Gereksiz dosyaları temizler."),
            ("shutdown_timer", "Zaman ayarlı kapatma kurar."),
            ("morning_alarm", "Sabah alarmı protokolünü hazırlar."),
            ("weather_action", "Anlık hava durumu verisi çeker.")
        ]
    }

    for category, cmd_list in commands.items():
        cat_label = tk.Label(scrollable_frame, text=f"\n{category}", 
                            font=("Courier", 14, "bold"), fg="#ffcc00", bg="#050505")
        cat_label.pack(anchor="w")
        
        for cmd, desc in cmd_list:
            cmd_text = f" > {cmd.ljust(20)} : {desc}"
            item = tk.Label(scrollable_frame, text=cmd_text, 
                           font=("Courier", 11), fg="#00ffcc", bg="#050505", pady=2)
            item.pack(anchor="w", padx=20)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Kapat Butonu
    close_btn = tk.Button(help_win, text="REHBERİ KAPAT", command=help_win.destroy,
                         bg="#1a1a1a", fg="#ff3333", font=("Courier", 12, "bold"),
                         activebackground="#333", activeforeground="white", bd=1)
    close_btn.pack(pady=20)

    if not root:
        help_win.mainloop()

    return "Sistem rehberi yansıtıldı, Mimar."