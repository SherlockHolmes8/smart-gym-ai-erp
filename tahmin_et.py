import os
import joblib
import pandas as pd
from tensorflow.keras.models import load_model

BASE_DIR = os.getenv("MONSTERGYM_DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))


def dosya_bul(dosya_adi):
    yollar = [os.path.join(BASE_DIR, dosya_adi), dosya_adi]
    for y in yollar:
        if os.path.exists(y):
            return y
    return None


rf_yolu = dosya_bul('model_rf.pkl')
lstm_yolu = dosya_bul('model_lstm.h5')
scaler_yolu = dosya_bul('scaler.pkl')

model_rf = joblib.load(rf_yolu) if rf_yolu else None
model_lstm = load_model(lstm_yolu) if lstm_yolu else None
scaler = joblib.load(scaler_yolu) if scaler_yolu else None


def tahmin_yap(ay: int, gun: int, saat: int, sicaklik: float, gun_index: int, tatil_mi: int):
    """
    gun_index: 0=Pazartesi, 1=Salı ... 6=Pazar
    tatil_mi: 0=Hayır, 1=Evet
    """
    if model_rf is None:
        print("❌ Model dosyası bulunamadı. Lütfen önce 'model_egitimi.py' dosyasını çalıştırın.")
        return

    input_data = pd.DataFrame(
        [[ay, gun, saat, sicaklik, gun_index, tatil_mi]],
        columns=['ay', 'gun', 'saat', 'temperature', 'day_of_week', 'is_holiday']
    )

    rf_sonuc = model_rf.predict(input_data)[0]
    kapasite = int(os.getenv("GYM_CAPACITY", 100))
    yogunluk = (rf_sonuc / kapasite) * 100

    print(f"\n--- YOĞUNLUK TAHMİN RAPORU ---")
    print(f"Tarih/Saat: Ay {ay}, Gün {gun}, Saat {saat}:00")
    print(f"Çevre Koşulları: Sıcaklık {sicaklik}°C, Tatil: {'Evet' if tatil_mi else 'Hayır'}")
    print(f"-------------------------------")
    print(f"Tahmini Kişi Sayısı : {int(rf_sonuc)} kişi")
    print(f"Tahmini Doluluk      : %{yogunluk:.1f}")


if __name__ == '__main__':
    print("Simülasyon Senaryoları Çalıştırılıyor...")
    # Hafta içi akşam yoğunluğu
    tahmin_yap(ay=5, gun=12, saat=19, sicaklik=25.0, gun_index=0, tatil_mi=0)
    # Yaz öğlen saati
    tahmin_yap(ay=8, gun=15, saat=14, sicaklik=42.0, gun_index=2, tatil_mi=0)
    # Resmi tatil
    tahmin_yap(ay=10, gun=29, saat=18, sicaklik=18.0, gun_index=1, tatil_mi=1)