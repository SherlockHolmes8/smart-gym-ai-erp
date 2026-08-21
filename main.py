import subprocess
import sys
import atexit
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton
from PyQt5.QtCore import Qt

# Hazırladığımız UI modüllerini içeri çekiyoruz
from karsilama_ekrani import KarsilamaEkrani
from personel_paneli import PersonelPaneli


class YetkiliGirisi(QWidget):
    def __init__(self, basarili_giris_callback):
        super().__init__()
        self.basarili_giris_callback = basarili_giris_callback
        self.setWindowTitle('Monster Gym - Güvenlik Duvarı')
        self.setFixedSize(400, 380)  # Boyutu biraz daha orantılı hale getirdik
        self.setStyleSheet("background-color: #2c3e50; font-family: 'Segoe UI'; color: white;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)

        # --- 1. RÜTUŞ: ŞIK VE KURUMSAL BAŞLIK ---
        lbl_logo = QLabel("🏢 MONSTER GYM")
        lbl_logo.setAlignment(Qt.AlignCenter)
        lbl_logo.setStyleSheet("font-size: 28px; font-weight: 900; color: #f1c40f; letter-spacing: 2px;")

        lbl_alt_logo = QLabel("ERP Yönetim Sistemi")
        lbl_alt_logo.setAlignment(Qt.AlignCenter)
        lbl_alt_logo.setStyleSheet("font-size: 15px; color: #bdc3c7; margin-bottom: 20px;")

        self.kullanici = QLineEdit()
        self.kullanici.setPlaceholderText("Kullanıcı Adı (admin)")
        self.kullanici.setStyleSheet(
            "padding: 12px; font-size: 16px; color: black; background: white; border-radius: 5px;")

        self.sifre = QLineEdit()
        self.sifre.setPlaceholderText("Şifre (monster)")
        self.sifre.setEchoMode(QLineEdit.Password)
        self.sifre.setStyleSheet(
            "padding: 12px; font-size: 16px; color: black; background: white; border-radius: 5px; margin-top: 10px;")

        self.btn_giris = QPushButton("SİSTEMİ BAŞLAT")
        self.btn_giris.setStyleSheet(
            "background-color: #2ecc71; padding: 15px; font-weight: bold; font-size: 16px; border-radius: 5px; margin-top: 20px;")
        self.btn_giris.clicked.connect(self.kontrol_et)

        self.kullanici.returnPressed.connect(self.btn_giris.click)
        self.sifre.returnPressed.connect(self.btn_giris.click)

        self.lbl_hata = QLabel("")
        self.lbl_hata.setStyleSheet("color: #e74c3c; font-weight: bold; font-size: 14px; margin-top: 10px;")
        self.lbl_hata.setAlignment(Qt.AlignCenter)

        layout.addWidget(lbl_logo)
        layout.addWidget(lbl_alt_logo)  # Alt başlığı da ekledik
        layout.addWidget(self.kullanici)
        layout.addWidget(self.sifre)
        layout.addWidget(self.lbl_hata)
        layout.addWidget(self.btn_giris)
        layout.addStretch()

    def kontrol_et(self):
        if self.kullanici.text() == "admin" and self.sifre.text() == "monster":
            self.basarili_giris_callback()
            self.close()
        else:
            self.lbl_hata.setText("❌ Hatalı Kullanıcı Adı veya Şifre!")


class MonsterGymApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.login_ekrani = YetkiliGirisi(self.sistemi_baslat)
        self.login_ekrani.show()

    def sistemi_baslat(self):
        """Şifre doğruysa salondaki tüm sistemleri ayağa kaldırır."""
        # 1. Dev QR Kod Ekranı
        self.musteri_ekrani = KarsilamaEkrani()
        self.musteri_ekrani.show()

        # 2. ERP Yönetim Paneli
        self.ana_panel = PersonelPaneli()
        self.ana_panel.show()

# --- API SUNUCUSU OTOMASYONU ---
api_process = None


def api_sunucusunu_baslat():
    global api_process
    print("🚀 Arka planda API Sunucusu başlatılıyor...")

    # Eğer program bir .exe olarak derlenmişse (Production)
    if getattr(sys, 'frozen', False):
        api_process = subprocess.Popen(['api_sunucu.exe'])
    # Eğer program PyCharm/Terminal üzerinden çalışıyorsa (Development)
    else:
        api_process = subprocess.Popen([sys.executable, 'api_sunucu.py'])

def api_sunucusunu_kapat():
    global api_process
    if api_process:
        print("🛑 API Sunucusu kapatılıyor...")
        api_process.terminate()

# Uygulama kapandığında (çarpıya basıldığında) sunucuyu da kapatmayı garanti altına al
atexit.register(api_sunucusunu_kapat)
# -------------------------------
if __name__ == '__main__':
    api_sunucusunu_baslat()
    app = QApplication(sys.argv)
    gym_sistemi = MonsterGymApp()
    sys.exit(gym_sistemi.app.exec_())