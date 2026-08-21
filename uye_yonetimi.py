import os
import pandas as pd
import qrcode

BASE_DIR = os.getenv("MONSTERGYM_DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
CSV_YOLU = os.path.join(BASE_DIR, 'Uye_VeriSeti.csv')
QR_DIR = os.path.join(BASE_DIR, 'QR_Kodlar')


def qr_kod_uret(uye_id: str, cikti_klasoru: str = QR_DIR):
    """Belirtilen üye kimliğine göre güvenli QR kod üretir."""
    hedef_csv = CSV_YOLU if os.path.exists(CSV_YOLU) else 'Uye_VeriSeti.csv'

    if not os.path.exists(hedef_csv):
        print(f"❌ Hata: Üye veri seti bulunamadı ({hedef_csv})")
        return

    df = pd.read_csv(hedef_csv, dtype=str)
    uye = df[df['Uye_ID'] == uye_id]

    if not uye.empty:
        ad = uye['Ad'].values[0]
        soyad = uye['Soyad'].values[0]

        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(str(uye_id))
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        os.makedirs(cikti_klasoru, exist_ok=True)

        dosya_adi = os.path.join(cikti_klasoru, f"{uye_id}_{ad}_{soyad}.png")
        img.save(dosya_adi)
        print(f"✅ {ad} {soyad} için QR kod üretildi: {dosya_adi}")
    else:
        print(f"❌ Hata: {uye_id} kimliğine sahip üye bulunamadı.")


if __name__ == '__main__':
    qr_kod_uret("UYE-1001")