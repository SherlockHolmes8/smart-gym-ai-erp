import os
from datetime import datetime

BASE_DIR = os.getenv("MONSTERGYM_DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
os.makedirs(BASE_DIR, exist_ok=True)
log_yolu = os.path.join(BASE_DIR, "anlik_hareketler.log")

print("🔥 STRES TESTİ: Sisteme anlık 85 tekil giriş simülasyonu enjekte ediliyor...")

simdi = datetime.now()
tarih = simdi.strftime("%Y-%m-%d")
saat = simdi.strftime("%H:%M:%S")

try:
    with open(log_yolu, 'a', encoding='utf-8') as f:
        for i in range(1, 86):
            log_satiri = f"{tarih},{saat},GIRIS,STRESS-{i},22.5,0\n"
            f.write(log_satiri)
    print(f"✅ Enjeksiyon tamamlandı: {log_yolu} dosyasına 85 kayıt eklendi.")
except Exception as e:
    print(f"❌ Test hatası: {e}")