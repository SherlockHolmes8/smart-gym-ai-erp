\# 🏋️‍♂️ Smart Gym ERP \& AI Capacity Prediction Engine



Turnike etkileşimleri ve mobil QR verilerinden beslenen, hibrit makine öğrenmesi modelleriyle (Random Forest \& LSTM) spor salonu yoğunluğunu anlık izleyen ve ileriye dönük kapasite tahmini üreten uçtan uca ERP ve AI Koçluk ekosistemi.



\---



\## 📌 Öne Çıkan Özellikler



\* \*\*Soğuk Başlangıç (Cold Start) Mimarisi:\*\* Yeni kurulan salonlar için 105.000 satırlık sentetik veri üzerinde önceden eğitilmiş model altyapısı.

\* \*\*Hibrit ML Yaklaşımı:\*\*

&#x20; \* \*\*Random Forest (R²: %93.44, RMSE: 6.52):\*\* Tabular veriler, hava durumu ve takvim korelasyonu ile anlık çıkarım.

&#x20; \* \*\*LSTM (R²: %88.50, RMSE: 8.70):\*\* Ardışık zaman serisi trend modellemesi.

\* \*\*Otonom Retraining Döngüsü:\*\* Sistem çalıştıkça biriken gerçek hareket kayıtlarını sentetik veriyle harmanlayıp modeli periyodik olarak güncelleyen otonom yapı.

\* \*\*3 Uçlu Entegre ERP:\*\*

&#x20; \* \*\*Personel Paneli (PyQt5):\*\* Canlı sayaç, saatlik yoğunluk grafiği ve tam kapsamlı CRM / üye yönetimi.

&#x20; \* \*\*Turnike Terminali (PyQt5):\*\* Giriş/çıkış turnike simülasyonu ve QR karşılama ekranı.

&#x20; \* \*\*Mobil Web İstemcisi (HTML5 / JS / Camera Stream):\*\* Kamera üzerinden QR okuma ve yapay zeka antrenman öneri paneli.



\---



\## 📂 Dizin Yapısı



```text

├── Mobil Web Arayüzü/

│   └── index.html             # Mobil web istemcisi ve QR kamera arayüzü

├── data/

│   ├── VeriSeti.csv           # Temel eğitim veri seti (105k satır)

│   └── Uye\_VeriSeti.csv       # Örnek üye kayıt veri tabanı

├── api\_sunucu.py              # Flask REST API backend servisi

├── karsilama\_ekrani.py        # Turnike QR karşılama GUI (PyQt5)

├── mobil\_uygulama.py          # Masaüstü mobil simülatörü (PyQt5)

├── personel\_paneli.py         # ERP ve analitik dashboard (PyQt5)

├── uye\_yonetimi.py            # Üye bazlı QR üretim modülü

├── model\_egitimi.py           # RF \& LSTM model eğitim pipeline'ı

├── tahmin\_et.py               # Manuel senaryo test modülü

├── stres\_testi.py             # Yoğunluk simülasyon betiği

├── requirements.txt           # Bağımlılıklar listesi

└── README.md                  # Proje dokümantasyonu

