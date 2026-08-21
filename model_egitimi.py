import os
import sys
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

# =============================================================================
# BÖLÜM 1: DİZİN YAPILANDIRMASI VE VERİ YÜKLEME
# =============================================================================
BASE_DIR = os.getenv("MONSTERGYM_DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
os.makedirs(BASE_DIR, exist_ok=True)

# 1. Fabrika Veri Seti (Sentetik Cold-Start Verisi)
fabrika_csv = os.path.join(BASE_DIR, 'VeriSeti.csv') if os.path.exists(os.path.join(BASE_DIR, 'VeriSeti.csv')) else 'VeriSeti.csv'

if not os.path.exists(fabrika_csv):
    print(f"❌ Hata: Fabrika veri seti bulunamadı ({fabrika_csv})")
    sys.exit(1)

veri_seti = pd.read_csv(fabrika_csv)
veri_seti['tarih_saat'] = pd.to_datetime(veri_seti['date'])
veri_seti['ay'] = veri_seti['tarih_saat'].dt.month
veri_seti['gun'] = veri_seti['tarih_saat'].dt.day
veri_seti['saat'] = veri_seti['tarih_saat'].dt.hour
print(f"--- 1. Fabrika Veri Seti Yüklendi ({len(veri_seti)} saatlik kayıt) ---")

# 2. Gerçek Hayat Tecrübesi (Gecmis_Hareketler_Arsivi.csv)
arsiv_yolu = os.path.join(BASE_DIR, 'Gecmis_Hareketler_Arsivi.csv')

if os.path.exists(arsiv_yolu):
    try:
        df_arsiv = pd.read_csv(
            arsiv_yolu,
            names=['tarih', 'tam_saat', 'islem', 'uye_id', 'temperature', 'is_holiday']
        )
        df_arsiv['tarih_saat'] = pd.to_datetime(df_arsiv['tarih'] + ' ' + df_arsiv['tam_saat'])
        df_arsiv['ay'] = df_arsiv['tarih_saat'].dt.month
        df_arsiv['gun'] = df_arsiv['tarih_saat'].dt.day
        df_arsiv['saat'] = df_arsiv['tarih_saat'].dt.hour
        df_arsiv['day_of_week'] = df_arsiv['tarih_saat'].dt.weekday

        saatlik_veri = df_arsiv.groupby(['ay', 'gun', 'saat']).agg({
            'temperature': 'mean',
            'day_of_week': 'first',
            'is_holiday': 'max',
            'islem': lambda x: (x == 'GIRIS').sum() * 2
        }).reset_index()

        saatlik_veri.rename(columns={'islem': 'number_people'}, inplace=True)
        veri_seti = pd.concat([veri_seti, saatlik_veri], ignore_index=True)
        print(f"--- 2. Gerçek salon verisi entegre edildi! Öğrenilen yeni durum sayısı: {len(saatlik_veri)} ---")
    except Exception as e:
        print(f"⚠️ Arşiv verisi işlenirken hata oluştu, sentetik veriyle devam ediliyor: {e}")
else:
    print("--- 2. Arşiv verisi henüz oluşmamış. Sadece fabrika ayarları ile devam ediliyor. ---")

# =============================================================================
# BÖLÜM 2: RANDOM FOREST REGRESSOR
# =============================================================================
print("\n[OPERASYON 1] Random Forest Eğitimi Başlıyor...")

X = veri_seti[['ay', 'gun', 'saat', 'temperature', 'day_of_week', 'is_holiday']]
y = veri_seti['number_people']

X_egitim, X_test, y_egitim, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model_rf = RandomForestRegressor(n_estimators=100, random_state=42)
model_rf.fit(X_egitim, y_egitim)

tahminler_rf = model_rf.predict(X_test)
rmse_rf = np.sqrt(mean_squared_error(y_test, tahminler_rf))
r2_rf = r2_score(y_test, tahminler_rf)

print(f"-> RF Başarı Skoru (R2): %{r2_rf * 100:.2f}")
print(f"-> RF Hata Payı (RMSE): {rmse_rf:.2f} kişi")

# =============================================================================
# BÖLÜM 3: LSTM (DERİN ÖĞRENME) ZAMAN SERİSİ
# =============================================================================
print("\n[OPERASYON 2] LSTM Zaman Serisi Modeli Eğitiliyor...")

scaler = MinMaxScaler(feature_range=(0, 1))
veri_lstm = veri_seti['number_people'].values.reshape(-1, 1)
veri_lstm_olcekli = scaler.fit_transform(veri_lstm)

gecmis_adim = 50
X_lstm, y_lstm = [], []

for i in range(gecmis_adim, len(veri_lstm_olcekli)):
    X_lstm.append(veri_lstm_olcekli[i - gecmis_adim:i, 0])
    y_lstm.append(veri_lstm_olcekli[i, 0])

X_lstm, y_lstm = np.array(X_lstm), np.array(y_lstm)
X_lstm = np.reshape(X_lstm, (X_lstm.shape[0], X_lstm.shape[1], 1))

boyut = int(len(X_lstm) * 0.8)
X_egitim_lstm, X_test_lstm = X_lstm[:boyut], X_lstm[boyut:]
y_egitim_lstm, y_test_lstm = y_lstm[:boyut], y_lstm[boyut:]

model_lstm = Sequential([
    LSTM(units=50, return_sequences=True, input_shape=(X_lstm.shape[1], 1)),
    Dropout(0.2),
    LSTM(units=50, return_sequences=False),
    Dropout(0.2),
    Dense(units=1)
])

model_lstm.compile(optimizer='adam', loss='mean_squared_error')
model_lstm.fit(X_egitim_lstm, y_egitim_lstm, epochs=5, batch_size=32, verbose=1)

tahminler_lstm = model_lstm.predict(X_test_lstm)
tahminler_lstm = scaler.inverse_transform(tahminler_lstm)
y_test_gercek = scaler.inverse_transform(y_test_lstm.reshape(-1, 1))

rmse_lstm = np.sqrt(mean_squared_error(y_test_gercek, tahminler_lstm))
r2_lstm = r2_score(y_test_gercek, tahminler_lstm)

print(f"-> LSTM Başarı Skoru (R2): %{r2_lstm * 100:.2f}")
print(f"-> LSTM Hata Payı (RMSE): {rmse_lstm:.2f} kişi")

# =============================================================================
# BÖLÜM 4: ARTIFACTS KAYIT
# =============================================================================
print("\n[SONUÇ] Modeller dışa aktarılıyor...")

# Modeller hem ana dizine hem de DATA_DIR altına kaydedilir
ciktilar = [
    (model_rf, 'model_rf.pkl', 'joblib'),
    (model_lstm, 'model_lstm.h5', 'keras'),
    (scaler, 'scaler.pkl', 'joblib')
]

for obj, dosya_adi, tip in ciktilar:
    hedef_yol = os.path.join(BASE_DIR, dosya_adi)
    if tip == 'joblib':
        joblib.dump(obj, dosya_adi)
        joblib.dump(obj, hedef_yol)
    elif tip == 'keras':
        obj.save(dosya_adi)
        obj.save(hedef_yol)

print("✅ Tüm modeller başarıyla güncellendi ve mühürlendi.")