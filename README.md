# ÜlgenAL — Raporlama ve Backend Modülü (Geliştirici Devir Notu)

Bu modül, maden sahasındaki telsiz ses verilerinden elde edilen duygu tahminlerinin SQLite üzerinde depolanmasını, zaman aralıklarına göre filtrelenmesini ve PyQt5 arayüzü aracılığıyla kurumsal PDF raporlarına dönüştürülmesini sağlar.

# 🛠️ Entegrasyon Kılavuzu (Model Bağlantısı ve Devir Teslim)

Saha analitiği, raporlama ekranı arayüzü ve veritabanı altyapısı ortak takım sözleşmesinde belirtilen standartlara uygun olarak eksiksiz tamamlamıştır. Gerçek zamanlı çalışan ses işleme ve duygu analizi modelini sisteme entegre ederken aşağıdaki adımların izlenmesi gerekmektedir:

### 1. Canlı Tahmin Verilerini Kaydetme
Real-time ses analiz modelinden bir duygu ve stres skoru çıktısı alındığında, bu veriyi yerel SQLite tablosuna işlemek için `veritabanı.py` dosyası içerisinde yer alan `tahmin_ekle` fonksiyonunun çağrılması yeterlidir.

## Örnek Veri Motorunun Kapatılması
 Sistem şu an takvim akışına ve filtrelere duyarlı testlerin yapılabilmesi adına otomatik olarak sahte veri üretmektedir. Gerçek model bağlantısı yapılıp canlı veri akışı başlatıldığında, her açılışta veritabanının sıfırlanmasını önlemek için veritabanı.py dosyasının en alt satırında yer alan ornek_verileri_yukle() fonksiyon çağrısı yorum satırına alınmalı veya tamamen silinmelidir.

```python
import veritabanı

# Fonksiyon Parametre Yapısı: tahmin_ekle(zaman, telsiz_id, duygu, stres_skoru)
veritabanı.tahmin_ekle("2026-06-25 15:30:00", "TELSİZ-04", "Stres", 65)

