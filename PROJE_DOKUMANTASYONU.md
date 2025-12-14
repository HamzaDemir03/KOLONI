# 📚 PROJE DOKÜMANTASYONU - CVRP-ACO-Solver

> **Son Güncelleme:** 2024  
> Bu dosya projede yapılan tüm işlemleri, eklenen fonksiyonları ve özellikleri içerir.

---

## 🎯 PROJE GENEL BAKIŞ

**CVRP-ACO-Solver**, Kapasite Kısıtlı Araç Rotalama Problemi için Ant Colony Optimization algoritması kullanarak optimal rota çözümleri üreten Python uygulamasıdır.

**Ana Amaç:** En kısa mesafede, kapasite ve süre kısıtlarını sağlayarak müşterilere ulaşmak ve toplam maliyeti minimize etmek.

---

## 📁 PROJE YAPISI

```
Koloni/
├── data/              # Veri dosyaları
├── src/
│   ├── data_loader.py    # Veri yükleme
│   ├── aco_solver.py     # ACO algoritması
│   └── visualizer.py     # Görselleştirme
├── main.py            # Ana program
└── requirements.txt   # Bağımlılıklar
```

---

## 🔧 MODÜLLER VE FONKSİYONLAR

### 1. 📊 `src/data_loader.py` - Veri Yükleme

**Sınıf:** `DataLoader`

| Fonksiyon | Açıklama | Döndürür |
|-----------|----------|----------|
| `load_orders(file_path, sheet_name='Orders')` | Excel/CSV'den sipariş verilerini okur | DataFrame |
| `load_distance_time_matrix(file_path, sheet_name='Distance-Time Matrices')` | Mesafe-süre matrisini okur | DataFrame |
| `build_matrices()` | DataFrame'leri dictionary formatına çevirir | (distance_matrix, time_matrix) |
| `get_distance(from_id, to_id)` | İki nokta arası mesafe | float (km) |
| `get_time(from_id, to_id)` | İki nokta arası süre | float (dakika) |
| `get_customer_demand(customer_id)` | Müşteri talep miktarı | float |
| `get_all_customer_ids()` | Tüm müşteri ID'leri | list |

**Format:** `distance_matrix[from_id][to_id] = distance_km`

---

### 2. 🐜 `src/aco_solver.py` - ACO Çözücü

**Sınıf:** `AntColonyOptimizer`

| Fonksiyon | Açıklama | Döndürür |
|-----------|----------|----------|
| `__init__(num_ants=10, num_iterations=100, alpha=1.0, beta=2.0, decay=0.1)` | Optimizer'ı başlatır | - |
| `initialize(distance_matrix, time_matrix, demands, vehicle_capacity, max_drive_time, depot_id)` | Verilerle başlatır | - |
| `construct_solution()` | Bir karınca için çözüm oluşturur | (rotalar, maliyet) |
| `solve()` | ACO algoritmasını çalıştırır | (en iyi rotalar, en iyi maliyet) |

**Önemli Parametreler:**
- `num_ants`: Karınca sayısı
- `alpha`: Feromon önemi
- `beta`: Mesafe önemi
- `decay`: Feromon buharlaşma oranı

**Kısıtlar:**
- Kapasite: `current_load + demand <= vehicle_capacity`
- Süre: `current_time + travel <= max_drive_time`

**Seçim Formülü:** `(Feromon^alpha) * ((1/Mesafe)^beta)`

---

### 3. 📈 `src/visualizer.py` - Görselleştirme

**Sınıf:** `RouteVisualizer`

| Fonksiyon | Açıklama | Döndürür |
|-----------|----------|----------|
| `generate_coordinates(random_state=42)` | MDS ile 2D koordinatlar üretir | Dict[ID → (x, y)] |
| `plot_routes(routes, depot_id, distance_matrix, time_matrix, save_path=None)` | Rotaları görselleştirir | - |

**Fonksiyon:** `visualize_routes(...)` - Kolay kullanım için

**Görselleştirme:**
- Müşteriler: Mavi noktalar
- Depo: Kırmızı kare
- Rotalar: Renkli oklar (her rota farklı renk)

---

### 4. 🚀 `main.py` - Ana Program

| Fonksiyon | Açıklama | Döndürür |
|-----------|----------|----------|
| `calculate_route_time(route, time_matrix)` | Rota toplam süresini hesaplar | float (dakika) |
| `print_solution(routes, distance_matrix, time_matrix, cost_per_km)` | Sonuçları yazdırır | - |
| `debug_print_data(orders_df, matrix_df)` | Debug: Veri kontrolü | - |
| `check_file_exists(file_path)` | Dosya varlık kontrolü | bool |
| `main()` | Ana program akışı | - |

**Ana Parametreler (main.py içinde):**
- `VEHICLE_CAPACITY = 1500` (kg)
- `MAX_DRIVE_TIME = 480` (dakika)
- `NUM_ANTS = 10`
- `NUM_ITERATIONS = 5`
- `ALPHA = 1.0`, `BETA = 2.0`, `DECAY = 0.1`
- `COST_PER_KM = 2.5` (TL/km)
- `DEBUG_MODE = True`

**İşlem Akışı:**
1. Parametreleri ayarla
2. Veri yükle
3. Matrisleri oluştur
4. ACO çalıştır
5. Sonuçları yazdır
6. Görselleştir

---

## ✨ EKLENEN ÖZELLİKLER

### ✅ Tamamlanan

1. **Veri Okuma:** Excel/CSV desteği, çoklu sheet, hata kontrolü
2. **ACO Algoritması:** Olasılıksal seçim, feromon güncelleme, kapasite/süre kısıtları
3. **Görselleştirme:** MDS koordinat üretimi, matplotlib çizimi, PNG kaydetme
4. **Raporlama:** Rota istatistikleri, toplam mesafe/süre/maliyet, debug modu
5. **Hata Yönetimi:** Dosya kontrolü, exception handling

---

## 📦 BAĞIMLILIKLAR

- `pandas >= 1.5.0` - Veri işleme
- `numpy >= 1.21.0` - Hesaplamalar
- `matplotlib >= 3.5.0` - Görselleştirme
- `scikit-learn >= 1.0.0` - MDS algoritması
- `openpyxl >= 3.0.0` - Excel okuma

---

## 🔄 GÜNCELLEME GEÇMİŞİ

### Versiyon 1.0
- ✅ Veri yükleme modülü
- ✅ ACO algoritması
- ✅ Rota görselleştirme
- ✅ Ana program entegrasyonu
- ✅ Debug modu ve hata yönetimi

---

## 🚧 GELECEKTE EKLENEBİLECEK

- [ ] Farklı optimizasyon algoritmaları (GA, SA)
- [ ] Web arayüzü
- [ ] Çoklu depo desteği
- [ ] Zaman penceresi kısıtları
- [ ] Rapor export (PDF, Excel)
- [ ] API endpoint'leri
- [ ] Unit testler

---

**Not:** Bu dosya yeni özellikler eklendikçe güncellenir.
