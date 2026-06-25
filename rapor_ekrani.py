import sqlite3
import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta

from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QFrame
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_pdf import PdfPages

import veritabanı

# --- 📊 MATEMATİKSEL OLARAK DOĞRULANMIŞ HAKİKİ ANALİZ MOTORU ---

def verileri_analiz_et(gun_filtresi=30, secili_telsiz="Tüm Telsizler"):
    conn = sqlite3.connect(veritabanı.DB_NAME)
    df = pd.read_sql_query("SELECT * FROM telsiz_kayitlari", conn)
    conn.close()
    
    if df.empty: return None

    df['zaman'] = pd.to_datetime(df['zaman'])
    
    sinir_tarihi = datetime.now() - timedelta(days=gun_filtresi)
    df_tarihli = df[df['zaman'] >= sinir_tarihi]
    if df_tarihli.empty: return None
    
    if secili_telsiz != "Tüm Telsizler":
        df_analiz = df_tarihli[df_tarihli['telsiz_id'] == secili_telsiz]
    else:
        df_analiz = df_tarihli
        
    if df_analiz.empty: return None
        
    total_analiz = len(df_analiz)
    riskli_adet = len(df_analiz[df_analiz['duygu'].isin(["Stres", "Panik", "Korku"])])
    
    risk_orani = round((riskli_adet / total_analiz) * 100, 1) if total_analiz > 0 else 0.0
    ort_stres = round(df_analiz['stres_skoru'].mean(), 1) if total_analiz > 0 else 0.0
    
    # 🎯 KESİN ÇÖZÜM: Kart ile Grafik arasındaki çelişkiyi kaldırmak için oransal (%) olarak en riskli telsizi buluyoruz!
    en_riskli_telsiz = "Yok"
    en_yuksek_oran = -1.0
    
    tum_telsizler_listesi = ["TELSİZ-01", "TELSİZ-02", "TELSİZ-03", "TELSİZ-04", "TELSİZ-05", "TELSİZ-06"]
    for t_id in tum_telsizler_listesi:
        t_df = df_tarihli[df_tarihli['telsiz_id'] == t_id]
        if not t_df.empty:
            t_total = len(t_df)
            t_riskli = len(t_df[t_df['duygu'].isin(["Stres", "Panik", "Korku"])])
            t_oran = (t_riskli / t_total) * 100
            if t_oran > en_yuksek_oran:
                en_yuksek_oran = t_oran
                en_riskli_telsiz = t_id

    en_soft_riskli = df_analiz[df_analiz['duygu'].isin(["Stres", "Panik", "Korku"])].sort_values(by='zaman', ascending=False).head(5)
        
    if risk_orani > 35:
        card_sub = "Kritik Seviye: Destek Gerekli"
    elif risk_orani > 20:
        card_sub = "Orta Seviye: Gözlem Altında"
    else:
        card_sub = "Kararlı Seviye: Güvenli"
        
    return {
        "df": df_analiz, 
        "total_analiz": total_analiz, 
        "risk_orani": risk_orani, 
        "en_riskli_telsiz": en_riskli_telsiz,
        "ort_stres": ort_stres,
        "card_sub": card_sub,
        "riskli_liste": en_soft_riskli
    }

def grafikleri_olustur(fig, df, secili_telsiz="Tüm Telsizler", pdf_icin=False, analiz_ozet=None, gun_filtresi=30):
    fig.clear()
    
    text_color = '#ffffff' if not pdf_icin else '#0f172a'
    label_color = '#94a3b8' if not pdf_icin else '#475569'
    
    plt.rcParams['text.color'] = text_color
    plt.rcParams['axes.labelcolor'] = label_color
    plt.rcParams['xtick.color'] = label_color
    plt.rcParams['ytick.color'] = label_color
    plt.rcParams['font.family'] = 'sans-serif'
    
    card_color = '#18181c' if not pdf_icin else '#f8fafc'
    
    if pdf_icin:
        gs = fig.add_gridspec(4, 2, height_ratios=[0.4, 0.3, 1.2, 1.3], hspace=0.6, wspace=0.35, top=0.92, bottom=0.08, left=0.08, right=0.78)
        ax_info = fig.add_subplot(gs[0, :])
        ax_info.axis('off')
        if analiz_ozet:
            info_text = (
                f"📊  ÜLGENAL SAHA RAPOR ÖZETİ  |  Filtre: {secili_telsiz}\n"
                f"─────────────────────────────────────────────────────────────────────────────────\n"
                f"• Toplam Analiz Edilen Kayıt: {analiz_ozet['total_analiz']:,} Adet      "
                f"• Kritik Risk Oranı: %{analiz_ozet['risk_orani']}\n"
                f"• Ortalama Stres Skoru: %{analiz_ozet['ort_stres']}                 "
                f"• Durum/Not: {analiz_ozet['card_sub']}"
            )
            ax_info.text(0.0, 0.5, info_text, transform=ax_info.transAxes, fontsize=11,
                         verticalalignment='center', color='#0f172a', weight='500', linespacing=1.6)
            
        ax1_idx, ax2_idx, ax3_idx, ax4_idx = 1, 2, 2, 3
    else:
        gs = fig.add_gridspec(2, 2, height_ratios=[0.25, 1.25], hspace=0.5, wspace=0.35, top=0.88, bottom=0.28, left=0.08, right=0.80)
        ax1_idx, ax2_idx, ax3_idx = 0, 1, 1
    
    ay_cevirici = {"Jan": "Oca", "Feb": "Şub", "Mar": "Mar", "Apr": "Nis", "May": "May", "Jun": "Haz", "Jul": "Tem", "Aug": "Ağu", "Sep": "Eyl", "Oct": "Ekim", "Nov": "Kas", "Dec": "Ara"}

    # --- Grafik 1: Orijinal Yatay Tek Çubuk Grafik ---
    ax1 = fig.add_subplot(gs[ax1_idx, :], facecolor=card_color)
    duygu_renkleri = {'Sakin': '#10b981', 'Stres': '#eab308', 'Panik': '#ef4444', 'Korku': '#a855f7'}
    duygu_sayilari = df['duygu'].value_counts()
    toplam = duygu_sayilari.sum()
    
    left = 0
    for d in ['Sakin', 'Stres', 'Panik', 'Korku']:
        sayi = duygu_sayilari.get(d, 0)
        if sayi > 0 or toplam == 0:
            yuzde = (sayi / toplam) * 100 if toplam > 0 else 0.0
            ax1.barh(['Duygu'], [yuzde], left=[left], color=duygu_renkleri[d], label=f"{d} (%{round(yuzde,1)})", height=0.5, alpha=0.9)
            left += yuzde
            
    ax1.set_title("GENEL SAHA DUYGU ANALİZİ DAĞILIMI (%)", fontsize=10, fontweight='bold', pad=12, color=text_color)
    ax1.legend(loc='center left', bbox_to_anchor=(1.02, 0.5), ncol=1, frameon=False, fontsize=9.5)
    ax1.set_xlim(0, 100)
    ax1.axis('off')

    # --- Grafik 2: Kanal Bazlı Toplam Veri Sıklığı ---
    ax2 = fig.add_subplot(gs[ax2_idx, 0], facecolor=card_color)
    if secili_telsiz == "Tüm Telsizler":
        telsiz_sayilari = df['telsiz_id'].value_counts()
        tum_telsizler = ["TELSİZ-01", "TELSİZ-02", "TELSİZ-03", "TELSİZ-04", "TELSİZ-05", "TELSİZ-06"]
        grafik_verisi = [telsiz_sayilari.get(t, 0) for t in tum_telsizler]
        eksen_isimleri = [t.replace("TELSİZ-", "T-") for t in tum_telsizler]
        renkler = ['#ef4444' if t == "TELSİZ-04" else '#3b82f6' for t in tum_telsizler]
        baslik_metni = "KANAL BAZLI TOPLAM VERİ SIKLIĞI (ADET)"
    else:
        duygu_listesi = ["Sakin", "Stres", "Panik", "Korku"]
        grafik_verisi = [duygu_sayilari.get(d, 0) for d in duygu_listesi]
        eksen_isimleri = duygu_listesi
        renkler = [duygu_renkleri[d] for d in duygu_listesi]
        baslik_metni = f"{secili_telsiz} DETAYLI DAĞILIMI"
        
    bars = ax2.bar(eksen_isimleri, grafik_verisi, color=renkler, width=0.4, alpha=0.85)
    for bar in bars:
        height = bar.get_height()
        ax2.annotate(f'{int(height)}', xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 4), textcoords="offset points", ha='center', va='bottom', fontsize=8.5, color=text_color, weight='600')

    ax2.set_title(baslik_metni, fontsize=9, fontweight='bold', pad=12, color=text_color)
    ax2.grid(axis='y', color='#2d2d39', linestyle=':', alpha=0.3)
    ax2.spines['top'].set_visible(False); ax2.spines['right'].set_visible(False)
    ax2.spines['left'].set_color('#334155'); ax2.spines['bottom'].set_color('#334155')
    
    # --- Grafik 3: Çizgi Trend Grafik ---
    ax3 = fig.add_subplot(gs[ax3_idx, 1], facecolor=card_color)
    df['tarih'] = df['zaman'].dt.date
    trend_df = df.groupby('tarih')['stres_skoru'].mean().reset_index().sort_values(by='tarih')
    
    ax3.plot(trend_df['tarih'], trend_df['stres_skoru'], color='#3b82f6', linewidth=2, marker='o', markersize=4)
    ax3.fill_between(trend_df['tarih'], trend_df['stres_skoru'], color='#3b82f6', alpha=0.08)
    
    ax3.set_title("GÜNLÜK STRES SEVİYESİ TAKİP GRAFİĞİ (%)", fontsize=9.5, fontweight='bold', pad=12, color=text_color)
    ax3.grid(color='#2d2d39', linestyle=':', alpha=0.3)
    ax3.spines['top'].set_visible(False); ax3.spines['right'].set_visible(False)
    ax3.spines['left'].set_color('#334155'); ax3.spines['bottom'].set_color('#334155')
    
    ax3.xaxis.set_major_locator(mdates.DayLocator(interval=3))
    
    def turkce_tarih_formatla(x, pos):
        dt = mdates.num2date(x)
        ing_ay = dt.strftime('%b')
        tr_ay = ay_cevirici.get(ing_ay, ing_ay)
        return f"{dt.day} {tr_ay}"
        
    ax3.xaxis.set_major_formatter(plt.FuncFormatter(turkce_tarih_formatla))
    plt.setp(ax3.get_xticklabels(), rotation=30, horizontalalignment='right', fontsize=8.5)
    
    bugun = datetime.now().date()
    mutlak_en_eski = bugun - timedelta(days=gun_filtresi)
    ax3.set_xlim(mutlak_en_eski - timedelta(days=1), bugun + timedelta(days=1))
    
    if pdf_icin and analiz_ozet:
        ax4 = fig.add_subplot(gs[ax4_idx, :])
        ax4.axis('off')
        
        tablo_verisi = []
        for _, row in analiz_ozet['riskli_liste'].iterrows():
            ing_zaman = row['zaman'].strftime('%d %b %Y %H:%M')
            tr_zaman = ing_zaman
            for ing_ay, tr_ay in ay_cevirici.items():
                if ing_ay in tr_zaman:
                    tr_zaman = tr_zaman.replace(ing_ay, tr_ay)
            tablo_verisi.append([tr_zaman, row['telsiz_id'], row['duygu'], f"%{round(row['stres_skoru'], 1)}"])
            
        kayit_sayisi = len(tablo_verisi)
        baslik_adedi = f" (SON {kayit_sayisi})" if kayit_sayisi > 0 else ""
        if kayit_sayisi == 0: tablo_verisi = [["Kayıt Yok", "-", "-", "-"]]
            
        sutunlar = ['Kayıt Zamanı', 'Telsiz ID', 'Tespit Edilen Duygu', 'Stres Skoru']
        
        tablo = ax4.table(cellText=tablo_verisi, colLabels=sutunlar, loc='center', cellLoc='center')
        tablo.auto_set_font_size(False)
        tablo.set_fontsize(9)
        tablo.scale(1, 1.8)
        
        for (row, col), cell in tablo.get_celld().items():
            cell.set_edgecolor('#cbd5e1')
            if row == 0:
                cell.set_text_props(weight='bold', color='black')
                cell.set_facecolor('#e2e8f0')
            else:
                cell.set_facecolor('#f8fafc' if row % 2 == 0 else '#ffffff')
                
        ax4.set_title(f"📋 REAKSİYON GEREKTİREN EN SON ANOMALİ KAYITLARI{baslik_adedi}", fontsize=10, fontweight='bold', pad=10, color='#0f172a', loc='left')

    return fig

# --- PYQT5 RAPOR PANEL UI ---

class UlgenAlRaporEkrani(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ÜlgenAL — Raporlama Paneli")
        self.resize(1180, 820)
        self.setStyleSheet("background-color: #0e0e11; color: #e2e8f0;")
        
        self.merkez_widget = QWidget()
        self.setCentralWidget(self.merkez_widget)
        
        self.ana_layout = QVBoxLayout(self.merkez_widget)
        self.ana_layout.setContentsMargins(24, 24, 24, 24)
        self.ana_layout.setSpacing(20)
        
        self.fig = plt.figure(figsize=(11, 7.6), facecolor='#111115')
        self.canvas = FigureCanvas(self.fig)
        
        self.arayuz_parcalarini_olustur()
        self.ekran_verilerini_guncelle()

    def arayuz_parcalarini_olustur(self):
        ust_bar = QHBoxLayout()
        
        baslik_layout = QVBoxLayout()
        baslik = QLabel("ÜlgenAL")
        baslik.setFont(QFont("Segoe UI", 20, QFont.Bold))
        baslik.setStyleSheet("color: #ffffff; font-weight: 800; letter-spacing: 0.5px;")
        alt_baslik = QLabel("Saha Analitiği ve Raporlama Konsolu")
        alt_baslik.setFont(QFont("Segoe UI", 10))
        alt_baslik.setStyleSheet("color: #64748b;")
        baslik_layout.addWidget(baslik)
        baslik_layout.addWidget(alt_baslik)
        
        combo_style = """
            QComboBox { 
                background-color: #1c1c24; 
                color: #ffffff; 
                border: 1px solid #33333f; 
                border-radius: 8px; 
                padding: 8px 14px; 
                font-weight: 600;
                font-size: 12px;
            }
            QComboBox:hover { border: 1px solid #3b82f6; background-color: #22222d; }
        """
        
        lbl_telsiz_combo = QLabel("Kanal Seçimi:")
        lbl_telsiz_combo.setStyleSheet("color: #94a3b8; font-weight: bold; font-size: 11px;")
        
        self.telsiz_combo = QComboBox()
        self.telsiz_combo.addItems(["Tüm Telsizler", "TELSİZ-01", "TELSİZ-02", "TELSİZ-03", "TELSİZ-04", "TELSİZ-05", "TELSİZ-06"])
        self.telsiz_combo.setStyleSheet(combo_style)
        self.telsiz_combo.setFixedWidth(140)
        self.telsiz_combo.view().setStyleSheet("background-color: #1c1c24; color: #ffffff;")
        self.telsiz_combo.currentIndexChanged.connect(self.ekran_verilerini_guncelle)
        
        lbl_filtre_etiket = QLabel("Zaman Aralığı:")
        lbl_filtre_etiket.setStyleSheet("color: #94a3b8; font-weight: bold; font-size: 11px; padding-left: 10px;")
        
        self.filtre_combo = QComboBox()
        self.filtre_combo.addItems(["Son 7 Gün", "Son 30 Gün"])
        self.filtre_combo.setCurrentIndex(1)
        self.filtre_combo.setStyleSheet(combo_style)
        self.filtre_combo.setFixedWidth(130)
        self.filtre_combo.view().setStyleSheet("background-color: #1c1c24; color: #ffffff;")
        self.filtre_combo.currentIndexChanged.connect(self.ekran_verilerini_guncelle)
        
        self.pdf_btn = QPushButton("PDF Raporu Kaydet")
        self.pdf_btn.setCursor(Qt.PointingHandCursor)
        self.pdf_btn.setStyleSheet("""
            QPushButton { 
                background-color: #2563eb; 
                color: #ffffff; 
                border-radius: 8px; 
                padding: 9px 20px; 
                font-weight: 700; 
                font-size: 12px; 
            }
            QPushButton:hover { background-color: #1d4ed8; }
        """)
        self.pdf_btn.clicked.connect(self.pdf_raporu_kaydet)
        
        ust_bar.addLayout(baslik_layout)
        ust_bar.addStretch()
        ust_bar.addWidget(lbl_telsiz_combo)
        ust_bar.addWidget(self.telsiz_combo)
        ust_bar.addWidget(lbl_filtre_etiket)
        ust_bar.addWidget(self.filtre_combo)
        ust_bar.addWidget(self.pdf_btn)
        self.ana_layout.addLayout(ust_bar)
        
        self.kartlar_layout = QHBoxLayout()
        self.kartlar_layout.setSpacing(16)
        
        self.kart_toplam = self.ozet_kart_olustur("TOTAL ANALİZ", "0", "Saha genel veri okuma")
        self.kart_risk = self.ozet_kart_olustur("ANLIK RİSK ORANI", "%0", "Kritik esneklik durumu")
        self.kart_telsiz_cerceve = self.ozet_kart_olustur("EN RİSKLİ HAT", "-", "Odaklanılması gereken")
        self.kart_stres = self.ozet_kart_olustur("ORT. STRES SKORU", "%0", "Genel saha yorgunluğu")
        
        self.kartlar_layout.addWidget(self.kart_toplam)
        self.kartlar_layout.addWidget(self.kart_risk)
        self.kartlar_layout.addWidget(self.kart_telsiz_cerceve)
        self.kartlar_layout.addWidget(self.kart_stres)
        self.ana_layout.addLayout(self.kartlar_layout)
        
        self.uyari_bandi = QLabel("")
        self.uyari_bandi.setWordWrap(True)
        self.uyari_bandi.setFont(QFont("Segoe UI", 11))
        self.ana_layout.addWidget(self.uyari_bandi)
        
        self.ana_layout.addWidget(self.canvas)

    def ozet_kart_olustur(self, baslik, deger, alt_not):
        kart = QFrame()
        kart.setStyleSheet("background-color: #18181c; border-radius: 12px; border: 1px solid #23232a;")
        layout = QVBoxLayout(kart)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(4)
        
        lbl_b = QLabel(baslik); lbl_b.setStyleSheet("color: #64748b; font-size: 10px; font-weight: 700; letter-spacing: 0.5px; border: none;")
        lbl_d = QLabel(deger); lbl_d.setStyleSheet("color: #ffffff; font-size: 28px; font-weight: 700; border: none;")
        lbl_n = QLabel(alt_not); lbl_n.setStyleSheet("color: #475569; font-size: 10px; border: none;")
        
        layout.addWidget(lbl_b)
        layout.addWidget(lbl_d)
        layout.addWidget(lbl_n)
        
        kart.lbl_baslik = lbl_b
        kart.lbl_deger = lbl_d
        kart.lbl_sub = lbl_n
        return kart

    def ekran_verilerini_guncelle(self):
        gun = 7 if "7" in self.filtre_combo.currentText() else 30
        secili_telsiz = self.telsiz_combo.currentText()
        
        analiz = verileri_analiz_et(gun, secili_telsiz)
        if not analiz: return
            
        self.kart_toplam.lbl_deger.setText(f"{analiz['total_analiz']:,}")
        
        risk = analiz['risk_orani']
        self.kart_risk.lbl_deger.setText(f"%{risk}")
        self.kart_stres.lbl_deger.setText(f"%{analiz['ort_stres']}")
        
        if risk <= 20:
            self.kart_risk.lbl_deger.setStyleSheet("color: #10b981; font-size: 28px; font-weight: 700; border: none;")
        elif 20 < risk <= 35:
            self.kart_risk.lbl_deger.setStyleSheet("color: #eab308; font-size: 28px; font-weight: 700; border: none;")
        else:
            self.kart_risk.lbl_deger.setStyleSheet("color: #ef4444; font-size: 28px; font-weight: 700; border: none;")
            
        if secili_telsiz == "Tüm Telsizler":
            self.kart_telsiz_cerceve.lbl_baslik.setText("EN RİSKLİ HAT")
            # 🎯 Gerçekten en yüksek risk yüzdesine sahip telsiz buraya gelecek, çelişki bitecek!
            self.kart_telsiz_cerceve.lbl_deger.setText(analiz['en_riskli_telsiz'])
            self.kart_telsiz_cerceve.lbl_sub.setText("En yüksek anomali oranına (%) sahip hat")
        else:
            self.kart_telsiz_cerceve.lbl_baslik.setText("İNCELENEN HAT")
            self.kart_telsiz_cerceve.lbl_deger.setText(secili_telsiz.replace("TELSİZ-", "T-"))
            self.kart_telsiz_cerceve.lbl_sub.setText(analiz['card_sub'])
            
        self.kart_risk.lbl_sub.setText(analiz['card_sub'])
        
        self.uyari_bandi.show()
        kilavuz_not = "\n(Sistem Notu: Anomali analizlerinde Sakin durumu dışındaki Stres, Panik ve Korku verileri baz alınmaktadır.)"
        
        if secili_telsiz == "Tüm Telsizler":
            if risk <= 20:
                self.uyari_bandi.setText(f" ✔  GENEL SAHA DURUMU: DENGELİ\n Tüm kanallardan gelen veriler doğrultusunda saha genelinde psikososyal durum kararlıdır. Operasyonel süreçler mevcut planlamaya uygun olarak güvenle sürdürülebilir.{kilavuz_not}")
                self.uyari_bandi.setStyleSheet("background-color: #064e3b; color: #a7f3d0; border: 1px solid #047857; border-radius: 8px; padding: 14px 18px; font-weight: bold; line-height: 1.4;")
            elif 20 < risk <= 35:
                self.uyari_bandi.setText(f" ⚠  GENEL SAHA DURUMU: YOĞUNLUK ARTIŞI\n Telsiz genelinde stres endekslerinde hafif bir yükselme saptanmıştır. Personel verimliliğini korumak adına dinlenme odalarındaki mola sürelerinin geçici olarak artırılması ve iş yükünün dengelenmesi önerilir.{kilavuz_not}")
                self.uyari_bandi.setStyleSheet("background-color: #fef3c7; color: #b45309; border: 2px solid #b45309; border-radius: 8px; padding: 14px 18px; font-weight: bold; line-height: 1.4;")
            else:
                self.uyari_bandi.setText(f" 🚨  GENEL SAHA DURUMU: YÜKSEK RİSK\n Saha genelindeki anomali yoğunluğu kabul edilebilir sınırların üzerine çıkmıştır. İş güvenliği standartları gereği saha amirlerinin operasyonel yoğunluğu hafifletmesi ve ekipleri bilgilendirmesi tavsiye edilir.{kilavuz_not}")
                self.uyari_bandi.setStyleSheet("background-color: #7f1d1d; color: #fecaca; border: 1px solid #b91c1c; border-radius: 8px; padding: 14px 18px; font-weight: bold; line-height: 1.4;")
        else:
            if risk <= 20:
                self.uyari_bandi.setText(f" ✔  KANAL DURUMU: KARARLI\n Bu telsiz hattındaki personelin iletişim tonu oldukça dengeli duyulmaktadır. Mevcut vardiya düzeninde veya mola planlamasında bir değişiklik yapılmasına ihtiyaç bulunmamaktadır.{kilavuz_not}")
                self.uyari_bandi.setStyleSheet("background-color: #064e3b; color: #a7f3d0; border: 1px solid #047857; border-radius: 8px; padding: 14px 18px; font-weight: bold; line-height: 1.4;")
            elif 20 < risk <= 35:
                self.uyari_bandi.setText(f" ⚠  KANAL DURUMU: GÖZLEM\n Bu telsiz hattındaki personelin ses tonunda yorgunluk ve stres eğilimi yakalanmıştır. Olası dikkat dağınıklıklarını önlemek için ekibe kısa bir soluklanma molası verdirilmesi uygun olacaktır.{kilavuz_not}")
                self.uyari_bandi.setStyleSheet("background-color: #fef3c7; color: #b45309; border: 2px solid #b45309; border-radius: 8px; padding: 14px 18px; font-weight: bold; line-height: 1.4;")
            else:
                self.uyari_bandi.setText(f" 🚨  KANAL DURUMU: KRİTİK ALARM\n Bu telsiz hattında panik ve korku endeksleri kritik eşik sınırını aşmıştır. Hat amirlerinin ilgili çalışma alanındaki durumu yerinde kontrol etmesi ve personel psikososyal desteğini başlatması önem arz etmektedir.{kilavuz_not}")
                self.uyari_bandi.setStyleSheet("background-color: #7f1d1d; color: #fecaca; border: 1px solid #b91c1c; border-radius: 8px; padding: 14px 18px; font-weight: bold; line-height: 1.4;")
            
        grafikleri_olustur(self.fig, analiz['df'], secili_telsiz, pdf_icin=False, gun_filtresi=gun)
        self.canvas.draw()

    def pdf_raporu_kaydet(self):
        gun = 7 if "7" in self.filtre_combo.currentText() else 30
        secili_telsiz = self.telsiz_combo.currentText()
        analiz = verileri_analiz_et(gun, secili_telsiz)
        
        if analiz:
            telsiz_temiz_isim = secili_telsiz.replace("Tüm Telsizler", "Tum_Telsizler").replace("TELSİZ-", "TELSIZ_")
            gun_temiz_isim = f"Son_{gun}_Gun"
            
            zaman_damgasi = datetime.now().strftime("%Y_%m_%d_%H%M")
            pdf_adi = f"UlgenAL_{telsiz_temiz_isim}_{gun_temiz_isim}_{zaman_damgasi}.pdf"
            
            masaustu_yolu = os.path.join(os.path.expanduser("~"), "Desktop")
            tam_hedef_yol = os.path.join(masaustu_yolu, pdf_adi)
            
            pdf_fig = plt.figure(figsize=(10, 14), facecolor='#ffffff')
            
            with PdfPages(tam_hedef_yol) as pdf:
                grafikleri_olustur(pdf_fig, analiz['df'], secili_telsiz, pdf_icin=True, analiz_ozet=analiz, gun_filtresi=gun)
                pdf.savefig(pdf_fig, facecolor=pdf_fig.get_facecolor(), dpi=300)
            
            plt.close(pdf_fig)
            
            self.pdf_btn.setText("✔ Masaüstüne Kaydedildi!")
            self.pdf_btn.setStyleSheet("background-color: #059669; color: #ffffff; border-radius: 8px; padding: 9px 20px; font-weight: bold;")
            QTimer.singleShot(2500, self.pdf_butonunu_sifirla)

    def pdf_butonunu_sifirla(self):
        self.pdf_btn.setText("PDF Raporu Kaydet")
        self.pdf_btn.setStyleSheet("""
            QPushButton { 
                background-color: #2563eb; 
                color: #ffffff; 
                border-radius: 8px; 
                padding: 9px 20px; 
                font-weight: 700; 
                font-size: 12px; 
            }
            QPushButton:hover { background-color: #1d4ed8; }
        """)