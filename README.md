# 🏋️‍♂️ Smart Gym ERP & AI Capacity Prediction Engine

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/Flask-PyQt5-green.svg)]()
[![Machine Learning](https://img.shields.io/badge/Random%20Forest-LSTM-orange.svg)]()
[![License](https://img.shields.io/badge/License-MIT-purple.svg)]()

Turnike etkileşimleri ve mobil QR verilerinden beslenen, hibrit makine öğrenmesi modelleriyle (Random Forest & LSTM) spor salonu yoğunluğunu anlık izleyen ve ileriye dönük kapasite tahmini üreten uçtan uca ERP ve AI Koçluk ekosistemi.

---

## 📌 Öne Çıkan Özellikler

* **Soğuk Başlangıç (Cold Start) Mimarisi:** Yeni kurulan salonlar için 105.000 satırlık sentetik veri üzerinde önceden eğitilmiş model altyapısı.
* **Hibrit ML Yaklaşımı:**
  * **Random Forest (R²: %93.44, RMSE: 6.52):** Tabular veriler, hava durumu ve takvim korelasyonu ile anlık çıkarım.
  * **LSTM (R²: %88.50, RMSE: 8.70):** Ardışık zaman serisi trend modellemesi.
* **Otonom Retraining Döngüsü:** Sistem çalıştıkça biriken gerçek hareket kayıtlarını sentetik veriyle harmanlayıp modeli periyodik olarak güncelleyen otonom yapı.
* **Donanım Simülasyonu & IoT-Ready Mimari:** Fiziksel turnike altyapısına bağımlı kalmadan sistemin uçtan uca test edilebilmesi için geliştirilmiş yazılımsal GUI terminali (Software-in-the-Loop). Backend, REST API tabanlı tasarlandığı için ileride eklenebilecek fiziksel turnike, RFID okuyucu veya ESP32 röle kartlarına kod değişikliği gerektirmeden entegre edilebilir.
* **3 Uçlu Entegre ERP:**
  * **Personel Paneli (PyQt5):** Canlı sayaç, saatlik yoğunluk grafiği ve tam kapsamlı CRM / üye yönetimi.
  * **Turnike Terminal Simülatörü (PyQt5):** Giriş/çıkış turnike mekanizması ve dinamik QR karşılama ekranı.
  * **Mobil Web İstemcisi (HTML5 / JS / Camera Stream):** Kamera üzerinden QR okuma ve yapay zeka antrenman öneri paneli.

---

## 🏗️ Sistem Mimarisi

```text
┌─────────────────────────────────────────────────────────────┐
│                 İstemci & Simülasyon Katmanı                │
├──────────────────────────┬──────────────────────────────────┤
│ Mobil Web / Kamera QR    │ PyQt5 Turnike & Terminal Sim.    │
└────────────┬─────────────┴─────────────────┬────────────────┘
             │                               │
             ▼ (REST API / JSON)             ▼
┌─────────────────────────────────────────────────────────────┐
│                 Flask Backend & ERP Servisi                 │
├─────────────────────────────────────────────────────────────┤
│ • Canlı Sayaç & Hareket Loglama                             │
│ • Hava Durumu & Tatil Entegrasyonu                          │
│ • REST API Endpoints (/api/giris-cikis, /api/tahmin)        │
└────────────┬───────────────────────────────┬────────────────┘
             │                               │
             ▼                               ▼
┌─────────────────────────┐     ┌─────────────────────────────┐
│   Veri & Log Deposu     │     │     Hibrit ML Motoru        │
│   (data/ dizini)        │────▶│ • Random Forest Regressor   │
│ • Anlık Loglar          │     │ • LSTM Zaman Serisi         │
│ • Arşiv Veritabanı      │     │ • Otonom Retraining Pipeline│
└─────────────────────────┘     └─────────────────────────────┘