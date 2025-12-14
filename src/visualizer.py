"""
Rota görselleştirme modülü.
Multidimensional Scaling (MDS) kullanarak mesafe matrisinden koordinatlar üretir
ve rotaları matplotlib ile çizer.
"""

import numpy as np
import matplotlib.pyplot as plt
from sklearn.manifold import MDS
from typing import Dict, List, Tuple
import warnings

warnings.filterwarnings('ignore')


class RouteVisualizer:
    """
    Rotaları görselleştiren sınıf.
    MDS kullanarak mesafe matrisinden 2D koordinatlar üretir.
    """
    
    def __init__(self, distance_matrix: Dict[int, Dict[int, float]]):
        """
        Visualizer'ı başlatır.
        
        Args:
            distance_matrix: Mesafe matrisi [from_id][to_id] = distance_km
        """
        self.distance_matrix = distance_matrix
        self.coordinates: Dict[int, Tuple[float, float]] = {}
        self.node_ids: List[int] = []
    
    def _build_distance_array(self) -> np.ndarray:
        """
        Dictionary formatındaki mesafe matrisini numpy array'e çevirir.
        
        Returns:
            NxN mesafe matrisi (numpy array)
        """
        # Tüm node ID'lerini topla
        all_ids = set(self.distance_matrix.keys())
        for from_id in self.distance_matrix:
            all_ids.update(self.distance_matrix[from_id].keys())
        
        self.node_ids = sorted(list(all_ids))
        n = len(self.node_ids)
        
        # ID'den index'e mapping
        id_to_index = {node_id: idx for idx, node_id in enumerate(self.node_ids)}
        
        # Mesafe matrisini oluştur
        dist_array = np.zeros((n, n))
        for i, from_id in enumerate(self.node_ids):
            for j, to_id in enumerate(self.node_ids):
                if from_id == to_id:
                    dist_array[i, j] = 0.0
                else:
                    dist = self.distance_matrix.get(from_id, {}).get(to_id, float('inf'))
                    if dist == float('inf'):
                        # Eğer mesafe yoksa, simetrik olarak diğer yönden dene
                        dist = self.distance_matrix.get(to_id, {}).get(from_id, float('inf'))
                    dist_array[i, j] = dist if dist != float('inf') else 0.0
        
        # Simetrik matris yap (MDS için gerekli)
        dist_array = (dist_array + dist_array.T) / 2
        
        return dist_array
    
    def generate_coordinates(self, random_state: int = 42) -> Dict[int, Tuple[float, float]]:
        """
        MDS kullanarak mesafe matrisinden 2D koordinatlar üretir.
        
        Args:
            random_state: Rastgelelik için seed değeri
            
        Returns:
            Node ID'lerinden koordinatlara mapping
        """
        # Mesafe matrisini numpy array'e çevir
        dist_array = self._build_distance_array()
        
        # MDS modeli oluştur
        mds = MDS(
            n_components=2,
            dissimilarity='precomputed',
            random_state=random_state,
            max_iter=300,
            n_init=10
        )
        
        # Koordinatları üret
        coordinates_2d = mds.fit_transform(dist_array)
        
        # Dictionary formatına çevir
        self.coordinates = {}
        for idx, node_id in enumerate(self.node_ids):
            self.coordinates[node_id] = (coordinates_2d[idx, 0], coordinates_2d[idx, 1])
        
        return self.coordinates
    
    def plot_routes(
        self,
        routes: List[List[int]],
        depot_id: int,
        distance_matrix: Dict[int, Dict[int, float]],
        time_matrix: Dict[int, Dict[int, float]],
        save_path: str = None
    ):
        """
        Rotaları görselleştirir.
        
        Args:
            routes: Rotalar listesi
            depot_id: Depo ID'si
            distance_matrix: Mesafe matrisi
            time_matrix: Süre matrisi
            save_path: Görseli kaydetmek için dosya yolu (opsiyonel)
        """
        if not self.coordinates:
            self.generate_coordinates()
        
        # Toplam mesafe ve süreyi hesapla
        total_distance = 0.0
        total_time = 0.0
        
        for route in routes:
            for i in range(len(route) - 1):
                from_id = route[i]
                to_id = route[i + 1]
                total_distance += distance_matrix.get(from_id, {}).get(to_id, 0.0)
                total_time += time_matrix.get(from_id, {}).get(to_id, 0.0)
        
        # Figure oluştur
        fig, ax = plt.subplots(figsize=(14, 10))
        
        # Tüm müşterileri çiz (mavi nokta)
        customer_ids = [node_id for node_id in self.node_ids if node_id != depot_id]
        for customer_id in customer_ids:
            if customer_id in self.coordinates:
                x, y = self.coordinates[customer_id]
                ax.plot(x, y, 'bo', markersize=6, alpha=0.6)
                ax.annotate(
                    str(customer_id),
                    (x, y),
                    fontsize=6,
                    ha='center',
                    va='bottom'
                )
        
        # Depoyu çiz (kırmızı kare)
        if depot_id in self.coordinates:
            x_depot, y_depot = self.coordinates[depot_id]
            ax.plot(x_depot, y_depot, 'rs', markersize=12, label='Depo', markeredgewidth=2, markeredgecolor='darkred')
            ax.annotate(
                'DEPO',
                (x_depot, y_depot),
                fontsize=10,
                fontweight='bold',
                ha='center',
                va='bottom',
                color='red'
            )
        
        # Rotaları çiz (oklar ile)
        colors = plt.cm.tab20(np.linspace(0, 1, len(routes)))
        
        for route_idx, route in enumerate(routes):
            route_color = colors[route_idx]
            
            for i in range(len(route) - 1):
                from_id = route[i]
                to_id = route[i + 1]
                
                if from_id in self.coordinates and to_id in self.coordinates:
                    x1, y1 = self.coordinates[from_id]
                    x2, y2 = self.coordinates[to_id]
                    
                    # Ok çiz
                    dx = x2 - x1
                    dy = y2 - y1
                    
                    ax.arrow(
                        x1, y1, dx, dy,
                        head_width=0.3,
                        head_length=0.3,
                        fc=route_color,
                        ec=route_color,
                        alpha=0.6,
                        length_includes_head=True,
                        linewidth=1.5
                    )
        
        # Başlık ve etiketler
        ax.set_title(
            f'CVRP Rota Görselleştirmesi\n'
            f'Toplam Mesafe: {total_distance:.2f} km | '
            f'Toplam Süre: {total_time:.2f} dakika ({total_time/60:.2f} saat)',
            fontsize=14,
            fontweight='bold',
            pad=20
        )
        ax.set_xlabel('X Koordinatı (MDS)', fontsize=12)
        ax.set_ylabel('Y Koordinatı (MDS)', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.legend(loc='upper right')
        ax.set_aspect('equal', adjustable='box')
        
        plt.tight_layout()
        
        # Kaydet veya göster
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Görsel kaydedildi: {save_path}")
        
        plt.show()


def visualize_routes(
    routes: List[List[int]],
    distance_matrix: Dict[int, Dict[int, float]],
    time_matrix: Dict[int, Dict[int, float]],
    depot_id: int,
    save_path: str = None
):
    """
    Rotaları görselleştirmek için kolay kullanım fonksiyonu.
    
    Args:
        routes: Rotalar listesi
        distance_matrix: Mesafe matrisi
        time_matrix: Süre matrisi
        depot_id: Depo ID'si
        save_path: Görseli kaydetmek için dosya yolu (opsiyonel)
    """
    visualizer = RouteVisualizer(distance_matrix)
    visualizer.generate_coordinates()
    visualizer.plot_routes(routes, depot_id, distance_matrix, time_matrix, save_path)

