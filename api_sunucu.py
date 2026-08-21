import os
import sys
from datetime import datetime
import pandas as pd
import requests
import joblib
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS

if getattr(sys, 'frozen', False):
    os.environ["PATH"] += os.pathsep + os.path.dirname(sys.executable)
    UYGULAMA_DIZINI = os.path.dirname(sys.executable)
else:
    UYGULAMA_DIZINI = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
CORS(app)

# --- KONFİGÜRASYON & DİZİN YÖNETİMİ ---
# Ortam değişkeni tanımlıysa onu alır, yoksa proje dizini altında 'data' klasörünü kullanır
DATA_DIR = os.getenv("MONSTERGYM_DATA_DIR", os.path.join(UYGULAMA_DIZINI, "data"))
os.makedirs(DATA_DIR, exist_ok=True)

CSV_YOLU = os.path.join(DATA_DIR, 'Uye_VeriSeti.csv')
LOG_YOLU = os.path.join(DATA_DIR, 'anlik_hareketler.log')
RF_YOLU = os.path.join(DATA_DIR, 'model_rf.pkl')

KAPASITE = int(os.getenv("GYM_CAPACITY", 100))
GEO_LAT = os.getenv("GEO_LAT", "37.0594")
GEO_LON = os.getenv("GEO_LON", "37.3825")
ANLIK_SICAKLIK = 22.5

# --- AI MODEL YÜKLEME ---
try:
    model_rf = joblib.load(RF_YOLU)
    print("✅ Random Forest modeli başarıyla yüklendi.")
except Exception as e:
    model_rf = None
    print(f"⚠️ Model dosyası yüklenemedi (Yerel tahmin devre dışı): {e}")


def sicaklik_guncelle():
    global ANLIK_SICAKLIK
    url = f"https://api.open-meteo.com/v1/forecast?latitude={GEO_LAT}&longitude={GEO_LON}&current_weather=true"
    try:
        cevap = requests.get(url, timeout=3)
        if cevap.status_code == 200:
            ANLIK_SICAKLIK = cevap.json().get("current_weather", {}).get("temperature", ANLIK_SICAKLIK)
    except requests.RequestException:
        pass


sicaklik_guncelle()


@app.route('/')
def ana_sayfa():
    html_yolu = os.path.join(UYGULAMA_DIZINI, 'Mobil Web Arayüzü', 'index.html')
    if os.path.exists(html_yolu):
        return send_file(html_yolu)
    return jsonify({"durum": "hata", "mesaj": "Arayüz dosyası bulunamadı."}), 404


@app.route('/api/giris', methods=['POST'])
def kullanici_giris():
    veri = request.get_json(silent=True) or {}
    gelen_tc = str(veri.get('tc_no', '')).strip()
    gelen_tel = str(veri.get('telefon', '')).strip()

    if not os.path.exists(CSV_YOLU):
        return jsonify({"durum": "hata", "mesaj": "Üye veritabanı bulunamadı!"}), 404

    try:
        df = pd.read_csv(CSV_YOLU, dtype=str)
        uye = df[(df['TC_No'] == gelen_tc) & (df['Telefon_No'] == gelen_tel)]

        if not uye.empty:
            uye_bilgisi = uye.iloc[0]
            return jsonify({
                "durum": "basarili",
                "uye_id": uye_bilgisi.get('Uye_ID', ''),
                "ad_soyad": f"{uye_bilgisi.get('Ad', '')} {uye_bilgisi.get('Soyad', '')}".strip()
            }), 200
        else:
            return jsonify({"durum": "hata", "mesaj": "Kayıt bulunamadı!"}), 401
    except Exception as e:
        return jsonify({"durum": "hata", "mesaj": f"Veri okuma hatası: {str(e)}"}), 500


@app.route('/api/qr_okut', methods=['POST'])
def qr_islem():
    veri = request.get_json(silent=True) or {}
    uye_id = str(veri.get('uye_id', ''))
    islem = str(veri.get('islem', '')).upper()

    if islem not in ["GIRIS", "CIKIS"]:
        return jsonify({"durum": "hata", "mesaj": "Geçersiz işlem türü!"}), 400

    son_durum = "DISARIDA"
    if os.path.exists(LOG_YOLU):
        with open(LOG_YOLU, 'r', encoding='utf-8') as f:
            for satir in f:
                p = satir.strip().split(',')
                if len(p) >= 4 and p[3] == uye_id:
                    son_durum = "ICERIDE" if "GIRIS" in p[2] else "DISARIDA"

    if islem == "GIRIS" and son_durum == "ICERIDE":
        return jsonify({"durum": "hata", "mesaj": "Zaten içeridesiniz!"}), 400
    if islem == "CIKIS" and son_durum == "DISARIDA":
        return jsonify({"durum": "hata", "mesaj": "Zaten dışarıdasınız!"}), 400

    simdi = datetime.now()
    log_satiri = f"{simdi.strftime('%Y-%m-%d')},{simdi.strftime('%H:%M:%S')},{islem},{uye_id},{ANLIK_SICAKLIK},0\n"

    try:
        with open(LOG_YOLU, 'a', encoding='utf-8') as f:
            f.write(log_satiri)
        return jsonify({"durum": "basarili", "mesaj": f"✅ {islem} kaydedildi."}), 200
    except Exception as e:
        return jsonify({"durum": "hata", "mesaj": str(e)}), 500


@app.route('/api/salon_durumu', methods=['GET'])
def salon_durumu():
    current_people_count = 0
    if os.path.exists(LOG_YOLU):
        with open(LOG_YOLU, 'r', encoding='utf-8') as f:
            for satir in f:
                p = satir.strip().split(',')
                if len(p) >= 3:
                    if "GIRIS" in p[2]:
                        current_people_count += 1
                    elif "CIKIS" in p[2]:
                        current_people_count -= 1

    current_people_count = max(0, current_people_count)
    occupancy_percentage = (current_people_count / KAPASITE) * 100

    if occupancy_percentage < 30:
        status_text, status_color = "Sakin - İdeal!", "#03dac6"
    elif occupancy_percentage < 70:
        status_text, status_color = "Normal", "#ffb74d"
    else:
        status_text, status_color = "Yoğun", "#cf6679"

    advice_text = "Analiz ediliyor..."

    try:
        simdi = datetime.now()
        s_t1 = (simdi.hour + 1) % 24

        if model_rf:
            in_rf = pd.DataFrame(
                [[simdi.month, simdi.day, s_t1, ANLIK_SICAKLIK, simdi.weekday(), 0]],
                columns=['ay', 'gun', 'saat', 'temperature', 'day_of_week', 'is_holiday']
            )
            t1_predicted = int(model_rf.predict(in_rf)[0])

            if occupancy_percentage > 70:
                if t1_predicted < current_people_count:
                    advice_text = "🔴 Salon yoğun ancak 1 saat içinde yoğunluk azalabilir. Beklemeni öneririm."
                else:
                    advice_text = "🔴 Salon yoğun ve artmaya devam edebilir. Bugünlük dinlenmeye ne dersin?"
            elif occupancy_percentage > 30:
                if t1_predicted > current_people_count:
                    advice_text = "🟡 Şu an ideal, ancak 1 saat içinde yoğunluk artabilir. Elini çabuk tut!"
                else:
                    advice_text = "🟡 Normal. Önümüzdeki saatlerde salon daha da sakinleşebilir."
            else:
                advice_text = "🟢 Harika! Önümüzdeki saatler boyunca salonun sakin kalması bekleniyor."
        else:
            advice_text = "🤖 AI Notu: Model dosyası yüklenmediği için kestirim yapılamıyor."

    except Exception:
        advice_text = "AI şu an yoğunluk tahminlerini üretemiyor."

    return jsonify({
        "durum": "basarili",
        "current_people": current_people_count,
        "occupancy_percentage": int(occupancy_percentage),
        "status_text": status_text,
        "status_color": status_color,
        "advice_text": advice_text
    }), 200


if __name__ == '__main__':
    port = int(os.getenv("PORT", 5000))
    host = os.getenv("HOST", "0.0.0.0")
    print(f"🚀 MonsterGym API Sunucusu başlatıldı: http://{host}:{port}")
    app.run(host=host, port=port, debug=False)