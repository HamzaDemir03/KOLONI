# CVRP-ACO-Solver

Kapasite Kısıtlı Araç Rotalama Problemi (CVRP) için Ant Colony Optimization (ACO) algoritması kullanarak çözüm üreten Python projesi.

**CVRP-ACO-Solver**, araç rotalama problemlerini optimize etmek için geliştirilmiş bir çözücüdür. Ant Colony Optimization algoritması ile en kısa mesafeli ve en verimli rotaları bulur.

## 📋 Proje Yapısı

```
CVRP-ACO-Solver/
├── data/                  # Veri dosyaları (Excel/CSV)
├── src/
│   ├── data_loader.py     # Veri yükleme ve işleme modülü
│   ├── aco_solver.py      # Ant Colony Optimization algoritması
│   └── visualizer.py      # Rota görselleştirme modülü
├── main.py                # Ana program
├── requirements.txt       # Gerekli kütüphaneler
└── README.md              # Bu dosya
```

## 🚀 Kurulum

### 1. Gerekli Kütüphaneleri Yükleyin

```bash
pip install -r requirements.txt
```

veya manuel olarak:

```bash
pip install pandas numpy matplotlib scikit-learn openpyxl
```

### 2. Veri Dosyalarını Hazırlayın

`data/` klasörüne Excel dosyalarınızı yerleştirin:
- `Driver 1 data seti bitirme.xlsx` (veya `Driver 2 data seti bitirme.xlsx`)
- Excel dosyasında şu sheet'ler olmalı:
  - `Orders`: Index, Booking Day, Demand sütunları
  - `Distance-Time Matrices`: from, to, distance(km), time(min) sütunları

## 💻 Kullanım

### Temel Kullanım

```bash
python main.py
```

### Parametreleri Ayarlama

`main.py` dosyasında şu parametreleri değiştirebilirsiniz:

```python
VEHICLE_CAPACITY = 1500      # Araç kapasitesi
MAX_DRIVE_TIME = 480          # Maksimum sürüş süresi (dakika)
NUM_ANTS = 10                 # Karınca sayısı
NUM_ITERATIONS = 5            # İterasyon sayısı
ALPHA = 1.0                   # Feromon önemi
BETA = 2.0                    # Mesafe önemi
DECAY = 0.1                   # Feromon buharlaşma oranı
COST_PER_KM = 2.5            # Kilometre başına maliyet
DEBUG_MODE = True             # Debug modu açık/kapalı
```

## 📊 Özellikler

- ✅ Excel ve CSV dosya desteği
- ✅ Ant Colony Optimization algoritması
- ✅ Kapasite ve süre kısıtları
- ✅ Rota görselleştirmesi (MDS ile)
- ✅ Detaylı sonuç raporları
- ✅ Debug modu

## 🔧 Modüller

### DataLoader (`src/data_loader.py`)
- Excel/CSV dosyalarını okur
- Mesafe ve süre matrislerini oluşturur
- Talep verilerini işler

### AntColonyOptimizer (`src/aco_solver.py`)
- ACO algoritması ile CVRP çözer
- Olasılıksal rota seçimi
- Feromon güncelleme mekanizması

### RouteVisualizer (`src/visualizer.py`)
- MDS ile koordinat üretimi
- Matplotlib ile rota görselleştirmesi
- Depo ve müşteri gösterimi

## 📈 Çıktılar

Program şunları üretir:
- Her rota için detaylı bilgi (mesafe, süre, ziyaret edilen müşteriler)
- Toplam istatistikler (mesafe, süre, maliyet)
- Rota görselleştirmesi (PNG dosyası)

## 🐛 Hata Ayıklama

Eğer dosya bulunamazsa:
- `data/` klasörünün varlığını kontrol edin
- Excel dosya isimlerini kontrol edin
- Dosya yollarını kontrol edin

## 📝 Lisans

Bu proje eğitim amaçlıdır.

## 👤 Yazar

HamzaDemir03

