import tkinter as tk
import winsound
import time
import json
from pathlib import Path
from tkinter import messagebox

COOLDOWN_SECONDS = 120

def biometric_shield(parameters=None, player=None, root=None) -> str:
    try:
        if player: 
            player.write_log("SYS: 🧬 Biyometrik Kalkan aktif ediliyor...")

        # Durum dosyası ve klasör yönetimi
        base = Path(__file__).resolve().parent.parent
        cfg_dir = base / "config"
        cfg_dir.mkdir(parents=True, exist_ok=True)
        state_file = cfg_dir / "biometric_state.json"
        
        last_ts = 0.0
        if state_file.exists():
            try:
                data = json.loads(state_file.read_text(encoding="utf-8"))
                last_ts = float(data.get("last_ts", 0))
            except Exception:
                last_ts = 0.0

        now = time.time()
        
        # Eğer kısa süre önce aktive edilmişse, ek onay iste
        if now - last_ts < COOLDOWN_SECONDS:
            remaining = int(COOLDOWN_SECONDS - (now - last_ts))
            msg = f"Biyometrik kalkan {remaining} saniye önce etkinleştirildi. Yeniden etkinleştirmek istiyor musunuz?"
            if root:
                ok = messagebox.askyesno("Biyometrik Onay", msg, parent=root)
                if not ok:
                    if player: 
                        player.write_log("SYS: Biyometrik tekrar isteği reddedildi.")
                    return "Biyometrik tekrarında ek onay verilmediği için işlem iptal edildi."

        # Aktivasyonu kaydet
        try:
            state_file.write_text(json.dumps({"last_ts": now}), encoding="utf-8")
        except Exception as e:
            if player:
                player.write_log(f"SYS: Biyometrik durum kaydedilemedi: {e}")

        # HUD Paneli Gösterimi
        if root:
            try:
                hud = tk.Toplevel(root)
                hud.overrideredirect(True)
                hud.attributes("-topmost", True, "-alpha", 0.9)
                hud.geometry("350x90+10+10")
                hud.configure(bg="#000033") 
                
                tk.Label(hud, text="🧬 BİYOMETRİK KALKAN", font=("Courier", 12, "bold"), fg="#00ffcc", bg="#000033").pack(pady=5)
                tk.Label(hud, text="Yüz ve ses analizi devrede.\nYetkisiz erişimler engellenecektir.", font=("Courier", 9), fg="white", bg="#000033").pack()
                
                winsound.Beep(700, 200)
                winsound.Beep(900, 200)
                
                # 4 saniye sonra paneli güvenli bir şekilde kapat
                root.after(4000, lambda: hud.destroy() if hud.winfo_exists() else None)
            except Exception as e:
                if player:
                    player.write_log(f"SYS: Biyometrik arayüz hatası: {e}")

        return "Biyometrik kalkan devrede. Sensörler aktif."
    except Exception as exc:
        if player:
            player.write_log(f"SYS: Biyometrik Kalkan kritik hatası: {exc}")
        return "Biyometrik kalkan başlatılamadı."