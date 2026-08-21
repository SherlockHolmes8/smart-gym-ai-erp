import os
import sys
if sys.platform == 'win32':
    pyqt_dizini = os.path.join(sys.prefix, 'Lib', 'site-packages', 'PyQt5', 'Qt5', 'bin')
    if os.path.exists(pyqt_dizini):
        os.add_dll_directory(pyqt_dizini)
    pyqt_dizini_alt = os.path.join(sys.prefix, 'Lib', 'site-packages', 'PyQt5_Qt5', 'bin')
    if os.path.exists(pyqt_dizini_alt):
        os.add_dll_directory(pyqt_dizini_alt)
from datetime import datetime, timedelta
import pandas as pd
from PyQt5.QtCore import Qt, QTimer, QRegExp
from PyQt5.QtGui import QRegExpValidator
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QTabWidget, QGridLayout, QCheckBox
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

try:
    from karsilama_ekrani import KarsilamaEkrani
except ImportError:
    KarsilamaEkrani = None

# --- DİZİN VE KONFİGÜRASYON ---
BASE_DIR = os.getenv("MONSTERGYM_DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
os.makedirs(BASE_DIR, exist_ok=True)


class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#f8f9fa')
        self.axes = fig.add_subplot(111)
        super(MplCanvas, self).__init__(fig)


class PersonelPaneli(QWidget):
    def __init__(self):
        super().__init__()
        self.kapasite = int(os.getenv("GYM_CAPACITY", 100))
        self.csv_dosyasi = os.path.join(BASE_DIR, 'Uye_VeriSeti.csv')
        self.log_dosyasi = os.path.join(BASE_DIR, 'anlik_hareketler.log')
        self.arsiv_dosyasi = os.path.join(BASE_DIR, 'Gecmis_Hareketler_Arsivi.csv')
        self.sayfa_boyutu = 30
        self.mevcut_sayfa = 0
        self.duzenleme_modu = False
        self.duzenlenen_id = None
        self.qr_penceresi = None

        self.gunluk_log_temizligi()
        self.init_ui()

        self.timer = QTimer()
        self.timer.timeout.connect(self.verileri_guncelle)
        self.timer.start(3000)

    def gunluk_log_temizligi(self):
        bugun = datetime.now().strftime("%Y-%m-%d")
        guncel_loglar = []
        eski_loglar = []

        if os.path.exists(self.log_dosyasi):
            with open(self.log_dosyasi, 'r', encoding='utf-8') as f:
                for satir in f:
                    if satir.strip():
                        p = satir.strip().split(',')
                        if len(p) >= 1 and p[0] == bugun:
                            guncel_loglar.append(satir)
                        else:
                            eski_loglar.append(satir)

            if eski_loglar:
                with open(self.arsiv_dosyasi, 'a', encoding='utf-8') as arsiv:
                    for eski in eski_loglar:
                        arsiv.write(eski)
                print(f"♻️ Sistem Açılışı: {len(eski_loglar)} adet geçmiş hareket arşive taşındı.")

            with open(self.log_dosyasi, 'w', encoding='utf-8') as f:
                for guncel in guncel_loglar:
                    f.write(guncel)

    def closeEvent(self, event):
        onay = QMessageBox.question(
            self, 'Sistemi Kapat',
            'Sistemi tamamen kapatmak istediğinize emin misiniz?\n\n(Bu işlem tüm ekranları kapatacaktır.)',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if onay == QMessageBox.Yes:
            event.accept()
            QApplication.instance().quit()
        else:
            event.ignore()

    def init_ui(self):
        self.setWindowTitle('Monster Gym Management System - Enterprise Edition')
        self.showMaximized()
        self.setStyleSheet("""
            QWidget { background-color: #f0f2f5; font-family: 'Segoe UI', sans-serif; }
            QFrame#MainCard { background-color: white; border-radius: 12px; border: 1px solid #dcdde1; }
            QLabel#FormLabel { font-size: 14px; font-weight: bold; color: #34495e; margin-bottom: 2px; }
            QLabel#SectionTitle { font-size: 20px; font-weight: bold; color: #2c3e50; padding-bottom: 10px; border-bottom: 2px solid #3498db; }
            QLineEdit { font-size: 15px; padding: 10px; border: 2px solid #e1e4e8; border-radius: 8px; background: #ffffff; }
            QLineEdit:focus { border: 2px solid #3498db; }
            QComboBox { font-size: 15px; padding: 8px; border: 2px solid #e1e4e8; border-radius: 8px; }
            QPushButton#ActionBtn { background-color: #2ecc71; color: white; font-weight: bold; padding: 15px; border-radius: 8px; font-size: 15px; }
            QPushButton#ActionBtn:hover { background-color: #27ae60; }
            QPushButton#UpdateBtn { background-color: #f39c12; color: white; font-weight: bold; padding: 15px; border-radius: 8px; font-size: 15px; }
            QPushButton#UpdateBtn:hover { background-color: #d35400; }
            QPushButton#CancelBtn { background-color: #95a5a6; color: white; font-weight: bold; padding: 15px; border-radius: 8px; font-size: 15px; }
            QPushButton#DeleteBtn { background-color: #e74c3c; color: white; font-weight: bold; border-radius: 6px; padding: 8px; }
            QPushButton#EditBtn { background-color: #3498db; color: white; font-weight: bold; border-radius: 6px; padding: 8px; }
            QPushButton#NavBtn { background-color: #7f8c8d; color: white; font-weight: bold; border-radius: 4px; padding: 5px 15px; }
            QTableWidget { border: 1px solid #e1e4e8; gridline-color: #f0f0f0; font-size: 13px; border-radius: 8px; }
            QHeaderView::section { background-color: #f8f9fa; font-weight: bold; padding: 10px; border: none; border-bottom: 2px solid #dee2e6; color: #2c3e50; }
            QCheckBox { font-size: 14px; font-weight: bold; color: #d35400; }
        """)
        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(25, 25, 25, 25)
        self.main_layout.setSpacing(25)

        self.left_container = QFrame()
        self.left_container.setObjectName("MainCard")
        left_layout = QVBoxLayout(self.left_container)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("QTabBar::tab { height: 45px; width: 220px; font-size: 14px; font-weight: bold; }")

        self.tab_register = QWidget()
        self.setup_register_tab()
        self.tabs.addTab(self.tab_register, "👤 KAYIT & DÜZENLEME")

        self.tab_crm = QWidget()
        self.setup_crm_tab()
        self.tabs.addTab(self.tab_crm, "📋 ÜYE YÖNETİMİ")
        left_layout.addWidget(self.tabs)
        self.main_layout.addWidget(self.left_container, 65)

        self.right_container = QFrame()
        self.right_container.setObjectName("MainCard")
        right_layout = QVBoxLayout(self.right_container)

        title_dash = QLabel("CANLI DURUM")
        title_dash.setObjectName("SectionTitle")
        title_dash.setAlignment(Qt.AlignCenter)

        self.lbl_sayac = QLabel("0")
        self.lbl_sayac.setAlignment(Qt.AlignCenter)
        self.lbl_sayac.setStyleSheet("font-size: 90px; font-weight: bold; color: #3498db; margin: 20px 0;")

        right_layout.addWidget(title_dash)
        right_layout.addWidget(
            QLabel("İÇERİDEKİ ÜYE SAYISI", alignment=Qt.AlignCenter, styleSheet="color: #7f8c8d; font-weight: bold;")
        )
        right_layout.addWidget(self.lbl_sayac)
        right_layout.addWidget(
            QLabel("SAATLİK YOĞUNLUK ANALİZİ", alignment=Qt.AlignCenter, styleSheet="font-weight: bold; color: #2c3e50; margin-top: 10px;")
        )

        self.canvas = MplCanvas(self, width=5, height=3, dpi=100)
        right_layout.addWidget(self.canvas)

        self.btn_qr_ac = QPushButton("🖥️ QR Müşteri Ekranını Yeniden Aç")
        self.btn_qr_ac.setStyleSheet(
            "background-color: #8e44ad; color: white; font-weight: bold; padding: 12px; border-radius: 8px; font-size: 14px; margin-top: 15px;"
        )
        self.btn_qr_ac.clicked.connect(self.qr_ekrani_ac)
        right_layout.addWidget(self.btn_qr_ac)

        self.main_layout.addWidget(self.right_container, 35)

    def qr_ekrani_ac(self):
        if KarsilamaEkrani is None:
            QMessageBox.information(self, "Bilgi", "Karşılama ekranı modülü yüklü değil.")
            return

        if self.qr_penceresi is None or not self.qr_penceresi.isVisible():
            self.qr_penceresi = KarsilamaEkrani()
            self.qr_penceresi.show()
        else:
            self.qr_penceresi.activateWindow()

    def setup_register_tab(self):
        layout = QVBoxLayout(self.tab_register)
        layout.setContentsMargins(30, 30, 30, 30)
        grid = QGridLayout()
        grid.setSpacing(20)

        tc_validator = QRegExpValidator(QRegExp(r"^[1-9][0-9]{0,10}$"))
        tel_validator = QRegExpValidator(QRegExp(r"^[0-9]{0,11}$"))
        yas_validator = QRegExpValidator(QRegExp(r"^[0-9]+$"))

        lbl_ad = QLabel("Üye Adı:")
        lbl_ad.setObjectName("FormLabel")
        self.input_ad = QLineEdit()
        self.input_ad.setPlaceholderText("Örn: Ahmet")

        lbl_soyad = QLabel("Üye Soyadı:")
        lbl_soyad.setObjectName("FormLabel")
        self.input_soyad = QLineEdit()
        self.input_soyad.setPlaceholderText("Örn: Yılmaz")

        lbl_tc = QLabel("T.C. Kimlik No:")
        lbl_tc.setObjectName("FormLabel")
        self.input_tc = QLineEdit()
        self.input_tc.setPlaceholderText("11 Haneli Sayı")
        self.input_tc.setValidator(tc_validator)

        lbl_tel = QLabel("Telefon Numarası:")
        lbl_tel.setObjectName("FormLabel")
        self.input_tel = QLineEdit()
        self.input_tel.setPlaceholderText("05XX XXX XX XX")
        self.input_tel.setValidator(tel_validator)

        lbl_yas = QLabel("Yaş:")
        lbl_yas.setObjectName("FormLabel")
        self.input_yas = QLineEdit()
        self.input_yas.setPlaceholderText("18-90")
        self.input_yas.setMaxLength(2)
        self.input_yas.setValidator(yas_validator)

        lbl_cin = QLabel("Cinsiyet:")
        lbl_cin.setObjectName("FormLabel")
        self.combo_cinsiyet = QComboBox()
        self.combo_cinsiyet.addItems(["Erkek", "Kadın", "Diğer"])

        lbl_abo = QLabel("Abonelik Türü:")
        lbl_abo.setObjectName("FormLabel")
        self.combo_abonelik = QComboBox()
        self.combo_abonelik.addItems(["1 Ay", "3 Ay", "6 Ay", "12 Ay"])

        self.check_yenile = QCheckBox("Mevcut Sürenin Üzerine Ekle")
        self.check_yenile.setVisible(False)
        self.check_yenile.setToolTip("İşaretlerseniz, seçtiğiniz paketin süresi kullanıcının kalan günlerine ilave edilir.")

        grid.addWidget(lbl_ad, 0, 0)
        grid.addWidget(self.input_ad, 1, 0)
        grid.addWidget(lbl_soyad, 0, 1)
        grid.addWidget(self.input_soyad, 1, 1)
        grid.addWidget(lbl_tc, 2, 0)
        grid.addWidget(self.input_tc, 3, 0)
        grid.addWidget(lbl_tel, 2, 1)
        grid.addWidget(self.input_tel, 3, 1)
        grid.addWidget(lbl_yas, 4, 0)
        grid.addWidget(self.input_yas, 5, 0)
        grid.addWidget(lbl_cin, 4, 1)
        grid.addWidget(self.combo_cinsiyet, 5, 1)
        grid.addWidget(lbl_abo, 6, 0, 1, 2)
        grid.addWidget(self.combo_abonelik, 7, 0)
        grid.addWidget(self.check_yenile, 7, 1)

        btn_layout = QHBoxLayout()
        self.btn_kaydet = QPushButton("SİSTEME KAYDET")
        self.btn_kaydet.setObjectName("ActionBtn")
        self.btn_kaydet.clicked.connect(self.islem_yurut)

        self.btn_iptal = QPushButton("İPTAL ET")
        self.btn_iptal.setObjectName("CancelBtn")
        self.btn_iptal.setVisible(False)
        self.btn_iptal.clicked.connect(self.formu_temizle)

        btn_layout.addWidget(self.btn_kaydet)
        btn_layout.addWidget(self.btn_iptal)

        layout.addLayout(grid)
        layout.addSpacing(20)
        layout.addLayout(btn_layout)
        layout.addStretch()

    def setup_crm_tab(self):
        layout = QVBoxLayout(self.tab_crm)
        layout.setContentsMargins(15, 15, 15, 15)

        search_layout = QHBoxLayout()
        self.input_ara = QLineEdit()
        self.input_ara.setPlaceholderText("🔍 Hızlı Ara: İsim, Soyisim veya T.C. Kimlik No girin...")
        self.input_ara.textChanged.connect(self.arama_yapildi)
        search_layout.addWidget(self.input_ara)
        layout.addLayout(search_layout)

        self.table_uyeler = QTableWidget()
        self.table_uyeler.setColumnCount(8)
        self.table_uyeler.setHorizontalHeaderLabels(["ID", "Ad", "Soyad", "TC No", "Başlangıç", "Tür", "Kalan Gün", "Durum"])
        self.table_uyeler.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_uyeler.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table_uyeler)

        bottom_layout = QHBoxLayout()
        self.btn_duzenle = QPushButton("✏️ DÜZENLE")
        self.btn_duzenle.setObjectName("EditBtn")
        self.btn_duzenle.clicked.connect(self.duzenle_moduna_gec)

        self.btn_sil = QPushButton("🗑️ SİL")
        self.btn_sil.setObjectName("DeleteBtn")
        self.btn_sil.clicked.connect(self.secili_uyeyi_sil)

        self.btn_onceki = QPushButton("◀ Önceki")
        self.btn_onceki.setObjectName("NavBtn")
        self.btn_onceki.clicked.connect(self.sayfa_geri)

        self.lbl_sayfa = QLabel("Sayfa: 1 / 1")
        self.lbl_sayfa.setAlignment(Qt.AlignCenter)
        self.lbl_sayfa.setStyleSheet("font-weight: bold; color: #2c3e50;")

        self.btn_sonraki = QPushButton("Sonraki ▶")
        self.btn_sonraki.setObjectName("NavBtn")
        self.btn_sonraki.clicked.connect(self.sayfa_ileri)

        bottom_layout.addWidget(self.btn_duzenle)
        bottom_layout.addWidget(self.btn_sil)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.btn_onceki)
        bottom_layout.addWidget(self.lbl_sayfa)
        bottom_layout.addWidget(self.btn_sonraki)
        layout.addLayout(bottom_layout)

    def kalan_gun_hesapla(self, kayit_tarihi_str, abonelik_turu):
        try:
            baslangic = datetime.strptime(str(kayit_tarihi_str), '%Y-%m-%d')
            ay = int(str(abonelik_turu).split(' ')[0])
            bitis = baslangic + timedelta(days=ay * 30)
            return (bitis - datetime.now()).days
        except Exception:
            return 0

    def arama_yapildi(self):
        self.mevcut_sayfa = 0
        self.verileri_guncelle()

    def sayfa_ileri(self):
        self.mevcut_sayfa += 1
        self.verileri_guncelle()

    def sayfa_geri(self):
        if self.mevcut_sayfa > 0:
            self.mevcut_sayfa -= 1
            self.verileri_guncelle()

    def verileri_guncelle(self):
        aktif = 0
        saatler = []
        if os.path.exists(self.log_dosyasi):
            with open(self.log_dosyasi, 'r', encoding='utf-8') as f:
                for satir in f:
                    p = satir.strip().split(',')
                    if len(p) >= 3:
                        if "GIRIS" in p[2]:
                            aktif += 1
                            saatler.append(p[1][:2])
                        elif "CIKIS" in p[2]:
                            aktif -= 1
        self.lbl_sayac.setText(str(max(0, aktif)))

        if os.path.exists(self.csv_dosyasi):
            try:
                df = pd.read_csv(self.csv_dosyasi)
                if not df.empty and 'Kayit_Tarihi' in df.columns and 'Abonelik_Turu' in df.columns:
                    df['kalan'] = df.apply(lambda r: self.kalan_gun_hesapla(r['Kayit_Tarihi'], r['Abonelik_Turu']), axis=1)
                    df = df[df['kalan'] >= 0]
                    df.drop(columns=['kalan']).to_csv(self.csv_dosyasi, index=False)

                    arama_metni = self.input_ara.text().lower()
                    if arama_metni:
                        mask = df.apply(lambda r: arama_metni in str(r.get('Ad', '')).lower() or
                                                  arama_metni in str(r.get('Soyad', '')).lower() or
                                                  arama_metni in str(r.get('TC_No', '')), axis=1)
                        df = df[mask]

                    toplam_kayit = len(df)
                    toplam_sayfa = max(1, (toplam_kayit + self.sayfa_boyutu - 1) // self.sayfa_boyutu)
                    if self.mevcut_sayfa >= toplam_sayfa:
                        self.mevcut_sayfa = max(0, toplam_sayfa - 1)

                    baslangic_idx = self.mevcut_sayfa * self.sayfa_boyutu
                    bitis_idx = baslangic_idx + self.sayfa_boyutu
                    df_sayfa = df.iloc[baslangic_idx:bitis_idx]

                    self.lbl_sayfa.setText(f"Sayfa: {self.mevcut_sayfa + 1} / {toplam_sayfa}")
                    self.table_uyeler.setRowCount(0)
                    dikey_basliklar = []

                    for _, row in df_sayfa.iterrows():
                        kalan = self.kalan_gun_hesapla(row['Kayit_Tarihi'], row['Abonelik_Turu'])
                        r_idx = self.table_uyeler.rowCount()
                        self.table_uyeler.insertRow(r_idx)
                        gercek_sira = baslangic_idx + r_idx + 1
                        dikey_basliklar.append(str(gercek_sira))
                        durum_metni = "Aktif" if kalan > 7 else "Kritik"
                        items = [
                            row.get('Uye_ID', ''), row.get('Ad', ''), row.get('Soyad', ''),
                            row.get('TC_No', ''), row.get('Kayit_Tarihi', ''),
                            row.get('Abonelik_Turu', ''), str(kalan), durum_metni
                        ]

                        for c_idx, text in enumerate(items):
                            item = QTableWidgetItem(str(text))
                            item.setTextAlignment(Qt.AlignCenter)
                            if kalan <= 7:
                                item.setBackground(Qt.yellow)
                            self.table_uyeler.setItem(r_idx, c_idx, item)
                    self.table_uyeler.setVerticalHeaderLabels(dikey_basliklar)
            except Exception as e:
                print(f"Tablo güncelleme hatası: {e}")

        if saatler:
            self.canvas.axes.cla()
            pd.Series(saatler).value_counts().sort_index().plot(kind='bar', ax=self.canvas.axes, color='#3498db')
            self.canvas.draw()

    def islem_yurut(self):
        self.uye_guncelle() if self.duzenleme_modu else self.uye_kaydet()

    def duzenle_moduna_gec(self):
        row = self.table_uyeler.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Seçim Yapılmadı", "Lütfen düzenlemek istediğiniz üyeyi tablodan seçin.")
            return

        self.duzenlenen_id = self.table_uyeler.item(row, 0).text()
        df = pd.read_csv(self.csv_dosyasi)
        uye = df[df['Uye_ID'] == self.duzenlenen_id].iloc[0]

        self.input_ad.setText(str(uye['Ad']))
        self.input_soyad.setText(str(uye['Soyad']))
        self.input_tc.setText(str(uye['TC_No']))
        self.input_tel.setText(str(uye['Telefon_No']))
        self.input_yas.setText(str(uye['Yas']))
        self.combo_cinsiyet.setCurrentText(str(uye['Cinsiyet']))
        self.combo_abonelik.setCurrentText(str(uye['Abonelik_Turu']))

        self.duzenleme_modu = True
        self.btn_kaydet.setText("BİLGİLERİ GÜNCELLE")
        self.btn_kaydet.setObjectName("UpdateBtn")
        self.btn_kaydet.setStyleSheet("background-color: #f39c12; color: white;")
        self.btn_iptal.setVisible(True)
        self.check_yenile.setVisible(True)
        self.check_yenile.setChecked(False)
        self.tabs.setCurrentIndex(0)

    def uye_guncelle(self):
        ad = self.input_ad.text().strip()
        soyad = self.input_soyad.text().strip()
        tc = self.input_tc.text().strip()
        tel = self.input_tel.text().strip()
        yas = self.input_yas.text().strip()

        if not (ad and soyad and tc and tel and yas):
            QMessageBox.warning(self, "Eksik Veri", "Lütfen tüm zorunlu alanları doldurun.")
            return
        if len(tc) != 11 or tc.startswith('0'):
            QMessageBox.warning(self, "Hata", "T.C. Kimlik numarası 11 haneli olmalı ve '0' ile başlamamalıdır!")
            return
        if len(tel) != 11 or not tel.startswith("05"):
            QMessageBox.warning(self, "Hata", "Telefon numarası '05' ile başlamalı ve 11 haneli olmalıdır!")
            return
        if not (18 <= int(yas) <= 90):
            QMessageBox.warning(self, "Yaş Sınırı", "Lütfen 18 ile 90 arasında geçerli bir yaş giriniz.")
            return

        df = pd.read_csv(self.csv_dosyasi)
        diger_uyeler = df[df['Uye_ID'] != self.duzenlenen_id]
        if tc in diger_uyeler['TC_No'].astype(str).values:
            QMessageBox.critical(self, "Hata", "Bu T.C. numarası başka bir üyeye ait.")
            return
        if tel in diger_uyeler['Telefon_No'].astype(str).values:
            QMessageBox.critical(self, "Hata", "Bu telefon numarası başka bir üyeye ait.")
            return

        idx = df.index[df['Uye_ID'] == self.duzenlenen_id].tolist()[0]
        if self.check_yenile.isChecked():
            eski_kalan = max(0, self.kalan_gun_hesapla(str(df.loc[idx, 'Kayit_Tarihi']), str(df.loc[idx, 'Abonelik_Turu'])))
            df.loc[idx, 'Kayit_Tarihi'] = (datetime.now() + timedelta(days=eski_kalan)).strftime('%Y-%m-%d')

        df.loc[idx, ['Ad', 'Soyad', 'TC_No', 'Telefon_No', 'Yas', 'Cinsiyet', 'Abonelik_Turu']] = [
            ad, soyad, tc, tel, yas, self.combo_cinsiyet.currentText(), self.combo_abonelik.currentText()
        ]
        df.to_csv(self.csv_dosyasi, index=False)
        QMessageBox.information(self, "Başarılı", f"{self.duzenlenen_id} başarıyla güncellendi.")
        self.formu_temizle()
        self.verileri_guncelle()
        self.tabs.setCurrentIndex(1)

    def formu_temizle(self):
        self.input_ad.clear()
        self.input_soyad.clear()
        self.input_tc.clear()
        self.input_tel.clear()
        self.input_yas.clear()
        self.duzenleme_modu = False
        self.duzenlenen_id = None
        self.btn_kaydet.setText("SİSTEME KAYDET")
        self.btn_kaydet.setObjectName("ActionBtn")
        self.btn_kaydet.setStyleSheet("background-color: #2ecc71; color: white;")
        self.btn_iptal.setVisible(False)
        self.check_yenile.setVisible(False)
        self.check_yenile.setChecked(False)

    def secili_uyeyi_sil(self):
        row = self.table_uyeler.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Seçim Yapılmadı", "Lütfen silmek istediğiniz üyeyi tablodan seçin.")
            return

        uye_id = self.table_uyeler.item(row, 0).text()
        if QMessageBox.question(self, 'Onay', f'{uye_id} kalıcı olarak silinecektir. Emin misiniz?', QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            df = pd.read_csv(self.csv_dosyasi)
            df[df['Uye_ID'] != uye_id].to_csv(self.csv_dosyasi, index=False)
            self.verileri_guncelle()

    def uye_kaydet(self):
        ad = self.input_ad.text().strip()
        soyad = self.input_soyad.text().strip()
        tc = self.input_tc.text().strip()
        tel = self.input_tel.text().strip()
        yas = self.input_yas.text().strip()

        if not (ad and soyad and tc and tel and yas):
            QMessageBox.warning(self, "Eksik Veri", "Lütfen tüm zorunlu alanları doldurun.")
            return
        if len(tc) != 11 or tc.startswith('0'):
            QMessageBox.warning(self, "Hata", "T.C. Kimlik numarası 11 haneli olmalı ve '0' ile başlamamalıdır!")
            return
        if len(tel) != 11 or not tel.startswith("05"):
            QMessageBox.warning(self, "Hata", "Telefon numarası '05' ile başlamalı ve 11 haneli olmalıdır!")
            return
        if not (18 <= int(yas) <= 90):
            QMessageBox.warning(self, "Yaş Sınırı", "Lütfen 18 ile 90 arasında geçerli bir yaş giriniz.")
            return

        df = pd.read_csv(self.csv_dosyasi) if os.path.exists(self.csv_dosyasi) else pd.DataFrame()
        if not df.empty:
            if tc in df['TC_No'].astype(str).values:
                QMessageBox.critical(self, "Mevcut", "Bu T.C. numarası zaten kayıtlı.")
                return
            if tel in df['Telefon_No'].astype(str).values:
                QMessageBox.critical(self, "Mevcut", "Bu telefon numarası kullanımda.")
                return

        yeni_id = f"UYE-{int(df['Uye_ID'].iloc[-1].split('-')[1]) + 1}" if not df.empty and 'Uye_ID' in df.columns else "UYE-1001"
        yeni_data = {
            'Uye_ID': yeni_id, 'Ad': ad, 'Soyad': soyad, 'Yas': yas,
            'Cinsiyet': self.combo_cinsiyet.currentText(), 'TC_No': tc, 'Telefon_No': tel,
            'Abonelik_Turu': self.combo_abonelik.currentText(),
            'Kayit_Tarihi': datetime.now().strftime('%Y-%m-%d')
        }
        pd.concat([df, pd.DataFrame([yeni_data])], ignore_index=True).to_csv(self.csv_dosyasi, index=False)
        QMessageBox.information(self, "Başarılı", f"Kayıt Tamamlandı: {yeni_id}")
        self.formu_temizle()
        self.verileri_guncelle()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    panel = PersonelPaneli()
    panel.show()
    sys.exit(app.exec_())