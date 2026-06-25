import sqlite3
import random
from datetime import datetime, timedelta

DB_NAME = "ulgenal_saha.db"

def veritabanini_hazirla():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS telsiz_kayitlari (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            zaman TEXT NOT NULL,
            telsiz_id TEXT NOT NULL,
            duygu TEXT NOT NULL,
            stres_skoru INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def tahmin_ekle(zaman, telsiz_id, duygu, stres_skoru):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO telsiz_kayitlari (zaman, telsiz_id, duygu, stres_skoru) VALUES (?, ?, ?, ?)",
            (zaman, telsiz_id, duygu, stres_skoru)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Canlı veri işleme hatası: {e}")
        return False

def ornek_verileri_yukle():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Her çalıştırmada takvimi canlı doldurmak için eski veriyi sıfırlıyoruz
    cursor.execute("DELETE FROM telsiz_kayitlari")

    telsizler = ["TELSİZ-01", "TELSİZ-02", "TELSİZ-03", "TELSİZ-04", "TELSİZ-05", "TELSİZ-06"]
    duygular = ["Sakin", "Stres", "Panik", "Korku"]
    
    simdi = datetime.now()
    
    for i in range(450):
        # 🎯 KESİN DÜZELTME KİLİDİ: Son 7 günün her bir gününe eşit ve yoğun veri dağıtıyoruz.
        # Böylece grafikte hiçbir gün boş kalmıyor, çizgi geriye doğru kesintisiz uzanıyor!
        if i < 210:
            # İlk 210 veriyi son 7 güne (her güne yaklaşık 30 veri düşecek şekilde) dağıtıyoruz
            rastgele_gun_eksi = i % 7 
            if rastgele_gun_eksi == 0:
                rastgele_saat_eksi = random.randint(0, simdi.hour) if simdi.hour > 0 else 0
                rastgele_dakika_eksi = random.randint(0, simdi.minute) if (rastgele_saat_eksi == simdi.hour and simdi.minute > 0) else random.randint(0, 59)
            else:
                rastgele_saat_eksi = random.randint(0, 23)
                rastgele_dakika_eksi = random.randint(0, 59)
        else:
            # Kalan verileri ise son 30 güne yayıyoruz
            rastgele_gun_eksi = random.randint(0, 29)
            rastgele_saat_eksi = random.randint(0, 23)
            rastgele_dakika_eksi = random.randint(0, 59)
            
        kayit_zamani = simdi - timedelta(days=rastgele_gun_eksi, hours=rastgele_saat_eksi, minutes=rastgele_dakika_eksi)
        zaman_str = kayit_zamani.strftime('%Y-%m-%d %H:%M:%S')
        
        telsiz = random.choice(telsizler)
        
        if telsiz == "TELSİZ-04":
            duygu = random.choices(duygular, weights=[50, 25, 15, 10], k=1)[0]
            stres_skoru = random.randint(45, 75)
        elif telsiz in ["TELSİZ-01", "TELSİZ-02"]:
            duygu = random.choices(duygular, weights=[85, 10, 3, 2], k=1)[0]
            stres_skoru = random.randint(5, 20)
        else:
            duygu = random.choices(duygular, weights=[65, 20, 10, 5], k=1)[0]
            stres_skoru = random.randint(15, 45)
            
        cursor.execute(
            "INSERT INTO telsiz_kayitlari (zaman, telsiz_id, duygu, stres_skoru) VALUES (?, ?, ?, ?)",
            (zaman_str, telsiz, duygu, stres_skoru)
        )
        
    conn.commit()
    conn.close()

veritabanini_hazirla()
ornek_verileri_yukle()