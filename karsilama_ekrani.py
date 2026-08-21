import os
import sys
import qrcode
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

# --- DİZİN VE KONFİGÜRASYON ---
BASE_DIR = os.getenv("MONSTERGYM_DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
os.makedirs(BASE_DIR, exist_ok=True)

GYM_NAME = os.getenv("GYM_NAME", "Monster Gym")
SALON_ID = os.getenv("SALON_QR_ID", "GYM-TURNIKE-01")


class KarsilamaEkrani(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle(f'{GYM_NAME} - Turnike Giriş Noktası')
        self.showFullScreen()
        self.setStyleSheet("background-color: #2c3e50;")

        layout = QVBoxLayout()
        self.label_isim = QLabel(GYM_NAME.upper())
        self.label_isim.setAlignment(Qt.AlignCenter)
        self.label_isim.setStyleSheet("font-size: 70px; font-weight: bold; color: #ecf0f1; margin-top: 50px;")
        layout.addWidget(self.label_isim)

        self.label_hosgeldin = QLabel('Hoş Geldiniz! Lütfen Uygulamadan QR Kodu Okutunuz')
        self.label_hosgeldin.setAlignment(Qt.AlignCenter)
        self.label_hosgeldin.setStyleSheet("font-size: 32px; color: #bdc3c7; margin-bottom: 20px;")
        layout.addWidget(self.label_hosgeldin)

        self.label_qr = QLabel()
        self.label_qr.setAlignment(Qt.AlignCenter)

        # QR kod üretimi ve geçici saklama
        qr_img = qrcode.make(SALON_ID)
        qr_yolu = os.path.join(BASE_DIR, "salon_giris_qr.png")
        qr_img.save(qr_yolu)

        pixmap = QPixmap(qr_yolu)
        self.label_qr.setPixmap(pixmap.scaled(650, 650, Qt.KeepAspectRatio))
        self.label_qr.setStyleSheet("background-color: white; padding: 20px; border-radius: 20px;")
        layout.addWidget(self.label_qr, alignment=Qt.AlignCenter)
        layout.addStretch()

        self.label_alt = QLabel('Giriş ve Çıkışlarda Telefonunuzu Yaklaştırınız')
        self.label_alt.setAlignment(Qt.AlignCenter)
        self.label_alt.setStyleSheet("font-size: 24px; font-style: italic; color: #95a5a6; margin-bottom: 50px;")
        layout.addWidget(self.label_alt)
        self.setLayout(layout)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.showNormal()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ekran = KarsilamaEkrani()
    ekran.show()
    sys.exit(app.exec_())