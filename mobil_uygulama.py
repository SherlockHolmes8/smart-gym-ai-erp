import os
import sys
from datetime import datetime
import joblib
import pandas as pd
import requests
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

# --- DİZİN VE KONFİGÜRASYON ---
BASE_DIR = os.getenv("MONSTERGYM_DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
os.makedirs(BASE_DIR, exist_ok=True)

# Model yükleme (Önce data dizini, sonra script yanı taranır)
MODEL_PATHS = [
    os.path.join(BASE_DIR, "model_rf.pkl"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_rf.pkl")
]

model_rf = None
for path in MODEL_PATHS:
    if os.path.exists(path):
        try:
            model_rf = joblib.load(path)
            print(f"✅ AI Modeli yüklendi: {path}")
            break
        except Exception as e:
            print(f"⚠️ Model yükleme hatası ({path}): {e}")

if model_rf is None:
    print("ℹ️ Model dosyası bulunamadı, simülasyon AI tahminleri olmadan çalışacak.")


class MobilUygulama(QWidget):
    def __init__(self):
        super().__init__()
        self.uye_id = os.getenv("DEMO_USER_ID", "UYE-1001")
        self.uye_ad = os.getenv("DEMO_USER_NAME", "Örnek Kullanıcı")
        self.kapasite = int(os.getenv("GYM_CAPACITY", 100))
        self.log_dosyasi = os.path.join(BASE_DIR, "anlik_hareketler.log")

        self.geo_lat = os.getenv("GEO_LAT", "37.0594")
        self.geo_lon = os.getenv("GEO_LON", "37.3825")
        self.anlik_sicaklik = 22.5

        self.sicaklik_getir()
        self.init_ui()

        self.timer = QTimer()
        self.timer.timeout.connect(self.verileri_guncelle)
        self.timer.start(3000)

    def init_ui(self):
        self.setWindowTitle("Monster Gym - Üye Paneli")
        self.setFixedSize(400, 750)
        self.setStyleSheet("background-color: #121212; color: white;")

        layout = QVBoxLayout()
        self.lbl_selam = QLabel(f"Merhaba, {self.uye_ad}! 👋")
        self.lbl_selam.setStyleSheet("font-size: 24px; font-weight: bold; margin-top: 20px;")
        layout.addWidget(self.lbl_selam)

        self.status_card = QFrame()
        self.status_card.setStyleSheet("background-color: #1e1e1e; border-radius: 15px; padding: 15px;")
        status_layout = QVBoxLayout(self.status_card)
        status_layout.addWidget(QLabel("Şu Anki Yoğunluk"))
        self.lbl_yogunluk_yuzde = QLabel("%0")
        self.lbl_yogunluk_yuzde.setStyleSheet("font-size: 48px; font-weight: bold; color: #bb86fc;")
        self.lbl_yogunluk_yuzde.setAlignment(Qt.AlignCenter)
        status_layout.addWidget(self.lbl_yogunluk_yuzde)
        self.lbl_durum_metni = QLabel("Veri bekleniyor...")
        self.lbl_durum_metni.setAlignment(Qt.AlignCenter)
        status_layout.addWidget(self.lbl_durum_metni)
        layout.addWidget(self.status_card)

        self.ai_card = QFrame()
        self.ai_card.setStyleSheet("background-color: #1e1e1e; border-radius: 15px; padding: 15px; margin-top: 20px;")
        ai_layout = QVBoxLayout(self.ai_card)
        ai_layout.addWidget(QLabel("🤖 AI Antrenman Koçu"))
        self.lbl_oneri = QLabel("Analiz ediliyor...")
        self.lbl_oneri.setWordWrap(True)
        self.lbl_oneri.setStyleSheet("font-style: italic; color: #e0e0e0; font-size: 14px;")
        ai_layout.addWidget(self.lbl_oneri)
        layout.addWidget(self.ai_card)

        layout.addStretch()
        button_layout = QHBoxLayout()
        self.btn_qr = QPushButton("GİRİŞ YAP")
        self.btn_qr.setStyleSheet(
            "background-color: #bb86fc; color: black; font-weight: bold; height: 60px; border-radius: 10px;"
        )
        self.btn_qr.clicked.connect(self.qr_simule_et)

        self.btn_cikis = QPushButton("ÇIKIŞ YAP")
        self.btn_cikis.setStyleSheet(
            "background-color: #cf6679; color: white; font-weight: bold; height: 60px; border-radius: 10px;"
        )
        self.btn_cikis.clicked.connect(self.cikis_simule_et)

        button_layout.addWidget(self.btn_qr)
        button_layout.addWidget(self.btn_cikis)
        layout.addLayout(button_layout)
        self.setLayout(layout)
        self.verileri_guncelle()

    def verileri_guncelle(self):
        sayi = 0
        if os.path.exists(self.log_dosyasi):
            with open(self.log_dosyasi, "r", encoding="utf-8") as f:
                for satir in f:
                    p = satir.strip().split(",")
                    if len(p) >= 3:
                        if "GIRIS" in p[2]:
                            sayi += 1
                        elif "CIKIS" in p[2]:
                            sayi -= 1

        sayi = max(0, sayi)
        yuzde = (sayi / self.kapasite) * 100
        self.lbl_yogunluk_yuzde.setText(f"%{int(yuzde)}")

        if yuzde < 30:
            self.lbl_durum_metni.setText("Sakin - İdeal!")
            self.lbl_durum_metni.setStyleSheet("color: #03dac6;")
        elif yuzde < 70:
            self.lbl_durum_metni.setText("Normal")
            self.lbl_durum_metni.setStyleSheet("color: #ffb74d;")
        else:
            self.lbl_durum_metni.setText("Yoğun")
            self.lbl_durum_metni.setStyleSheet("color: #cf6679;")

        if model_rf:
            try:
                simdi = datetime.now()
                s_t1, s_t2 = (simdi.hour + 1) % 24, (simdi.hour + 2) % 24

                in_1 = pd.DataFrame(
                    [[simdi.month, simdi.day, s_t1, self.anlik_sicaklik, simdi.weekday(), 0]],
                    columns=["ay", "gun", "saat", "temperature", "day_of_week", "is_holiday"]
                )
                in_2 = pd.DataFrame(
                    [[simdi.month, simdi.day, s_t2, self.anlik_sicaklik, simdi.weekday(), 0]],
                    columns=["ay", "gun", "saat", "temperature", "day_of_week", "is_holiday"]
                )
                t1, t2 = model_rf.predict(in_1)[0], model_rf.predict(in_2)[0]

                if yuzde > 70:
                    if t2 < sayi:
                        self.lbl_oneri.setText("🔴 Salon yoğun ancak önümüzdeki 2 saat içinde yoğunluk azalabilir. Beklemeni öneririm.")
                    else:
                        self.lbl_oneri.setText("🔴 Salon yoğun ve artmaya devam edebilir. Bugünlük dinlenmeye ne dersin?")
                elif yuzde > 30:
                    if t1 > sayi:
                        self.lbl_oneri.setText("🟡 Şu an ideal, ancak 1 saat içinde yoğunluk artabilir. Elini çabuk tut!")
                    else:
                        self.lbl_oneri.setText("🟡 Normal. Önümüzdeki saatlerde salon daha da sakinleşebilir.")
                else:
                    self.lbl_oneri.setText("🟢 Harika! Önümüzdeki 2 saat boyunca salonun sakin kalması bekleniyor.")
            except Exception:
                self.lbl_oneri.setText("AI şu an verileri işleyemiyor.")
        else:
            self.lbl_oneri.setText("🤖 AI Notu: Model dosyası bulunamadı.")

    def sicaklik_getir(self):
        url = f"https://api.open-meteo.com/v1/forecast?latitude={self.geo_lat}&longitude={self.geo_lon}&current_weather=true"
        try:
            cevap = requests.get(url, timeout=5)
            if cevap.status_code == 200:
                self.anlik_sicaklik = cevap.json().get("current_weather", {}).get("temperature", self.anlik_sicaklik)
        except Exception:
            pass

    def log_yaz(self, islem):
        simdi = datetime.now()
        tarih, saat = simdi.strftime("%Y-%m-%d"), simdi.strftime("%H:%M:%S")
        log_satiri = f"{tarih},{saat},{islem},{self.uye_id},{self.anlik_sicaklik},0\n"
        try:
            with open(self.log_dosyasi, "a", encoding="utf-8") as f:
                f.write(log_satiri)
        except Exception as e:
            print(f"❌ Log yazma hatası: {e}")

    def qr_simule_et(self):
        son_durum = "DISARIDA"
        if os.path.exists(self.log_dosyasi):
            with open(self.log_dosyasi, "r", encoding="utf-8") as f:
                for satir in f:
                    p = satir.strip().split(",")
                    if len(p) >= 4 and self.uye_id == p[3]:
                        son_durum = "ICERIDE" if "GIRIS" in p[2] else "DISARIDA"

        if son_durum == "ICERIDE":
            return

        self.btn_qr.setEnabled(False)
        self.log_yaz("GIRIS")
        QTimer.singleShot(2000, lambda: self.btn_qr.setEnabled(True))

    def cikis_simule_et(self):
        son_durum = "DISARIDA"
        if os.path.exists(self.log_dosyasi):
            with open(self.log_dosyasi, "r", encoding="utf-8") as f:
                for satir in f:
                    p = satir.strip().split(",")
                    if len(p) >= 4 and self.uye_id == p[3]:
                        son_durum = "ICERIDE" if "GIRIS" in p[2] else "DISARIDA"

        if son_durum == "DISARIDA":
            return

        self.btn_cikis.setEnabled(False)
        self.log_yaz("CIKIS")
        QTimer.singleShot(2000, lambda: self.btn_cikis.setEnabled(True))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    mobile = MobilUygulama()
    mobile.show()
    sys.exit(app.exec_())