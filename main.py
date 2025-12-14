"""
CVRP-ACO-Solver - Ana Program
Kapasite Kısıtlı Araç Rotalama Problemi (CVRP) için Ant Colony Optimization (ACO) algoritması
kullanarak çözüm üreten Python uygulaması.
"""

import os
from pathlib import Path
from src.data_loader import DataLoader
from src.aco_solver import AntColonyOptimizer
from src.visualizer import visualize_routes


def calculate_route_time(route: list, time_matrix: dict) -> float:
    """
    Bir rotanın toplam süresini hesaplar.
    
    Args:
        route: Rota listesi [depot, customer1, ..., depot]
        time_matrix: Süre matrisi
        
    Returns:
        Toplam süre (dakika)
    """
    if len(route) < 2:
        return 0.0
    
    total_time = 0.0
    for i in range(len(route) - 1):
        from_id = route[i]
        to_id = route[i + 1]
        total_time += time_matrix[from_id].get(to_id, 0.0)
    
    return total_time


def print_solution(
    routes: list,
    distance_matrix: dict,
    time_matrix: dict,
    cost_per_km: float = 1.0
):
    """
    Çözüm sonuçlarını ekrana yazdırır.
    
    Args:
        routes: Rotalar listesi
        distance_matrix: Mesafe matrisi
        time_matrix: Süre matrisi
        cost_per_km: Kilometre başına maliyet
    """
    print("\n" + "="*70)
    print("ÇÖZÜM SONUÇLARI")
    print("="*70)
    
    total_distance = 0.0
    total_time = 0.0
    
    for idx, route in enumerate(routes, 1):
        # Rota mesafesini hesapla
        route_distance = 0.0
        for i in range(len(route) - 1):
            from_id = route[i]
            to_id = route[i + 1]
            route_distance += distance_matrix[from_id].get(to_id, 0.0)
        
        # Rota süresini hesapla
        route_time = calculate_route_time(route, time_matrix)
        
        total_distance += route_distance
        total_time += route_time
        
        # Rota formatını hazırla (Depo -> Müşteri -> ... -> Depo)
        route_str = " -> ".join([f"Müşteri {node}" if node != route[0] else "Depo" 
                                 for node in route])
        
        print(f"\nRota {idx}:")
        print(f"  {route_str}")
        print(f"  Mesafe: {route_distance:.2f} km")
        print(f"  Süre: {route_time:.2f} dakika")
        print(f"  Ziyaret edilen müşteri sayısı: {len(route) - 2}")
    
    print("\n" + "-"*70)
    print("TOPLAM İSTATİSTİKLER:")
    print("-"*70)
    print(f"Toplam Rota Sayısı: {len(routes)}")
    print(f"Toplam Mesafe: {total_distance:.2f} km")
    print(f"Toplam Süre: {total_time:.2f} dakika ({total_time/60:.2f} saat)")
    print(f"Toplam Taşıma Maliyeti: {total_distance * cost_per_km:.2f} TL")
    print(f"(Birim km başına maliyet: {cost_per_km} TL/km)")
    print("="*70 + "\n")


def debug_print_data(orders_df, matrix_df):
    """
    Debug modu: Verilerin doğru okunduğunu kontrol etmek için ilk 5 satırı yazdırır.
    
    Args:
        orders_df: Orders DataFrame
        matrix_df: Distance-Time Matrix DataFrame
    """
    print("\n" + "="*70)
    print("DEBUG MODU - VERİ KONTROLÜ")
    print("="*70)
    
    print(f"\n📊 ORDERS VERİSİ:")
    print(f"   Toplam Müşteri Sayısı: {len(orders_df)}")
    print(f"   Sütunlar: {list(orders_df.columns)}")
    print(f"\n   İlk 5 Satır:")
    print(orders_df.head().to_string(index=False))
    
    print(f"\n📊 DISTANCE-TIME MATRIX VERİSİ:")
    print(f"   Toplam Satır Sayısı: {len(matrix_df)}")
    print(f"   Sütunlar: {list(matrix_df.columns)}")
    print(f"\n   İlk 5 Satır:")
    print(matrix_df.head().to_string(index=False))
    
    print("\n" + "="*70 + "\n")


def check_file_exists(file_path: str) -> bool:
    """
    Dosyanın var olup olmadığını kontrol eder.
    
    Args:
        file_path: Kontrol edilecek dosya yolu
        
    Returns:
        Dosya varsa True, yoksa False
    """
    return os.path.exists(file_path)


def main():
    """Ana program fonksiyonu."""
    print("="*70)
    print("CVRP-ACO-SOLVER")
    print("Kapasite Kısıtlı Araç Rotalama Problemi - Ant Colony Optimization")
    print("="*70)
    
    # ==================== PARAMETRELER ====================
    VEHICLE_CAPACITY = 1500  # Araç kapasitesi (kg veya birim)
    MAX_DRIVE_TIME = 480  # Maksimum sürüş süresi (dakika)
    NUM_ANTS = 10  # Karınca sayısı (Hızlı test için 10)
    NUM_ITERATIONS = 5  # İterasyon sayısı (Hızlı test için 5)
    ALPHA = 1.0  # Feromon önemi
    BETA = 2.0  # Mesafe önemi
    DECAY = 0.1  # Feromon buharlaşma oranı
    COST_PER_KM = 2.5  # Kilometre başına maliyet (TL/km)
    DEBUG_MODE = True  # Debug modu açık/kapalı
    
    # Depo ID'si - Excel dosyasından veya manuel olarak belirlenebilir
    # Not: Eğer depo ID'si veri setinde yoksa, müşteri ID'lerinden farklı bir ID kullanılmalı
    DEPOT_ID = 0  # Varsayılan depo ID (gerekirse güncellenebilir)
    
    print(f"\nParametreler:")
    print(f"  Araç Kapasitesi: {VEHICLE_CAPACITY}")
    print(f"  Maksimum Sürüş Süresi: {MAX_DRIVE_TIME} dakika ({MAX_DRIVE_TIME/60} saat)")
    print(f"  Karınca Sayısı: {NUM_ANTS}")
    print(f"  İterasyon Sayısı: {NUM_ITERATIONS}")
    print(f"  Alpha (Feromon): {ALPHA}, Beta (Mesafe): {BETA}, Decay: {DECAY}")
    print(f"  Birim km başına maliyet: {COST_PER_KM} TL/km")
    print(f"  Debug Modu: {'Açık' if DEBUG_MODE else 'Kapalı'}")
    
    # ==================== VERİ YÜKLEME ====================
    print("\n" + "-"*70)
    print("Veri yükleniyor...")
    print("-"*70)
    
    # Dosya yollarını 'data/' klasörünü referans alarak tanımla
    data_dir = Path("data")
    excel_file = data_dir / "Driver 1 data seti bitirme.xlsx"
    excel_file_str = str(excel_file)
    
    # Dosya varlık kontrolü
    if not check_file_exists(excel_file_str):
        abs_path = os.path.abspath(excel_file_str)
        print(f"\n✗ HATA: Dosya bulunamadı!")
        print(f"   Lütfen dosya ismini kontrol edin, şu yolda dosya yok:")
        print(f"   {abs_path}")
        print(f"\n   'data/' klasöründeki mevcut dosyalar:")
        if os.path.exists("data"):
            for file in os.listdir("data"):
                print(f"     - {file}")
        else:
            print(f"     'data/' klasörü bulunamadı!")
        return
    
    loader = DataLoader()
    
    try:
        # Orders verisini yükle
        orders_df = loader.load_orders(excel_file_str, sheet_name='Orders')
        print(f"✓ Orders yüklendi: {len(orders_df)} satır")
        
        # Distance-Time Matrix verisini yükle
        matrix_df = loader.load_distance_time_matrix(
            excel_file_str, 
            sheet_name='Distance-Time Matrices'
        )
        print(f"✓ Distance-Time Matrix yüklendi: {len(matrix_df)} satır")
        
        # Debug modu: İlk 5 satırı ve toplam sayıları göster
        if DEBUG_MODE:
            debug_print_data(orders_df, matrix_df)
        
        # Matrisleri oluştur
        distance_matrix, time_matrix = loader.build_matrices()
        print(f"✓ Matrisler oluşturuldu: {len(distance_matrix)} nokta")
        
    except FileNotFoundError as e:
        abs_path = os.path.abspath(excel_file_str)
        print(f"\n✗ HATA: Dosya bulunamadı!")
        print(f"   Lütfen dosya ismini kontrol edin, şu yolda dosya yok:")
        print(f"   {abs_path}")
        print(f"\n   Detay: {e}")
        return
    except KeyError as e:
        print(f"\n✗ HATA: Excel dosyasında beklenen sheet bulunamadı!")
        print(f"   Lütfen Excel dosyasını kontrol edin.")
        print(f"   Detay: {e}")
        return
    except Exception as e:
        print(f"\n✗ HATA: Veri yükleme sırasında bir hata oluştu!")
        print(f"   Detay: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Talep verilerini dictionary formatına çevir
    demands = {}
    for _, row in orders_df.iterrows():
        customer_id = int(row['Index'])
        demand = float(row['Demand'])
        demands[customer_id] = demand
    
    print(f"✓ Talep verileri hazırlandı: {len(demands)} müşteri")
    
    # Depo ID'sini belirle (eğer 0 yoksa, müşteri ID'lerinden farklı bir ID seç)
    # Genellikle depo, müşteri ID'lerinden farklı olmalı
    # Bu örnekte, müşteri ID'lerinden en küçüğünü bulup ondan küçük bir ID kullanabiliriz
    if DEPOT_ID == 0:
        # Müşteri ID'lerinden en küçüğünü bul
        min_customer_id = min(demands.keys()) if demands else 1
        # Depo ID'sini müşteri ID'lerinden farklı yap
        DEPOT_ID = min_customer_id - 1 if min_customer_id > 1 else 0
    
    # Eğer depo ID'si matriste yoksa, en yakın ID'yi kullan
    if DEPOT_ID not in distance_matrix:
        # Müşteri ID'lerinden birini depo olarak kullan
        DEPOT_ID = min(demands.keys())
        print(f"⚠ Uyarı: Depo ID'si matriste bulunamadı. İlk müşteri ID ({DEPOT_ID}) depo olarak kullanılıyor.")
    
    print(f"✓ Depo ID: {DEPOT_ID}")
    
    # ==================== ACO ÇÖZÜCÜ ====================
    print("\n" + "-"*70)
    print("ACO Optimizasyonu başlatılıyor...")
    print("-"*70)
    
    optimizer = AntColonyOptimizer(
        num_ants=NUM_ANTS,
        num_iterations=NUM_ITERATIONS,
        alpha=ALPHA,
        beta=BETA,
        decay=DECAY
    )
    
    # Optimizer'ı başlat
    optimizer.initialize(
        distance_matrix=distance_matrix,
        time_matrix=time_matrix,
        demands=demands,
        vehicle_capacity=VEHICLE_CAPACITY,
        max_drive_time=MAX_DRIVE_TIME,
        depot_id=DEPOT_ID
    )
    
    # Çözümü bul
    best_routes, best_cost = optimizer.solve()
    
    # ==================== SONUÇLARI YAZDIR ====================
    print_solution(
        routes=best_routes,
        distance_matrix=distance_matrix,
        time_matrix=time_matrix,
        cost_per_km=COST_PER_KM
    )
    
    # ==================== GÖRSELLEŞTİRME ====================
    print("\n" + "-"*70)
    print("Rota görselleştirmesi oluşturuluyor...")
    print("-"*70)
    
    try:
        visualize_routes(
            routes=best_routes,
            distance_matrix=distance_matrix,
            time_matrix=time_matrix,
            depot_id=DEPOT_ID,
            save_path="route_visualization.png"
        )
    except ImportError as e:
        print(f"⚠ Uyarı: Görselleştirme için gerekli kütüphane eksik!")
        print(f"   Lütfen şu komutu çalıştırın: pip install scikit-learn matplotlib")
        print(f"   Detay: {e}")
    except Exception as e:
        print(f"⚠ Uyarı: Görselleştirme sırasında bir hata oluştu: {e}")


if __name__ == "__main__":
    main()

