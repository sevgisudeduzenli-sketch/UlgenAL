import sys
from PyQt5.QtWidgets import QApplication

# Alt modülleri çağırıyoruz
import veritabanı
from rapor_ekrani import UlgenAlRaporEkrani

if __name__ == "__main__":
    # 1. Altyapıyı ve örnek verileri hazırla
    veritabanı.veritabanini_hazirla()
    veritabanı.ornek_verileri_yukle()
    
    # 2. Sadece ekranı başlat ve ayağa kaldır
    app = QApplication(sys.argv)
    pencere = UlgenAlRaporEkrani()
    pencere.show()
    sys.exit(app.exec_())