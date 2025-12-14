"""
Ant Colony Optimization (ACO) algoritması ile CVRP çözümü.
Karınca Kolonisi Optimizasyonu kullanarak araç rotalama problemi çözer.
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
import random


class AntColonyOptimizer:
    """
    Ant Colony Optimization algoritması ile CVRP çözen sınıf.
    """
    
    def __init__(
        self,
        num_ants: int = 10,
        num_iterations: int = 100,
        alpha: float = 1.0,
        beta: float = 2.0,
        decay: float = 0.1,
        initial_pheromone: float = 1.0
    ):
        """
        ACO optimizer'ı başlatır.
        
        Args:
            num_ants: Her iterasyonda kullanılacak karınca sayısı
            num_iterations: Toplam iterasyon sayısı
            alpha: Feromon önemi katsayısı (ne kadar yüksek, o kadar feromon önemli)
            beta: Mesafe önemi katsayısı (ne kadar yüksek, o kadar mesafe önemli)
            decay: Feromon buharlaşma oranı (0-1 arası)
            initial_pheromone: Başlangıç feromon değeri
        """
        self.num_ants = num_ants
        self.num_iterations = num_iterations
        self.alpha = alpha
        self.beta = beta
        self.decay = decay
        self.initial_pheromone = initial_pheromone
        
        # Çözüm verileri
        self.distance_matrix: Optional[Dict[int, Dict[int, float]]] = None
        self.time_matrix: Optional[Dict[int, Dict[int, float]]] = None
        self.demands: Optional[Dict[int, float]] = None
        self.vehicle_capacity: Optional[float] = None
        self.max_drive_time: Optional[float] = None
        self.depot_id: Optional[int] = None
        self.customer_ids: Optional[List[int]] = None
        
        # Feromon matrisi
        self.pheromone_matrix: Optional[Dict[int, Dict[int, float]]] = None
        
        # En iyi çözüm
        self.best_solution: Optional[List[List[int]]] = None
        self.best_cost: float = float('inf')
        self.best_solution_history: List[float] = []
    
    def initialize(
        self,
        distance_matrix: Dict[int, Dict[int, float]],
        time_matrix: Dict[int, Dict[int, float]],
        demands: Dict[int, float],
        vehicle_capacity: float,
        max_drive_time: float,
        depot_id: int
    ):
        """
        Optimizer'ı verilerle başlatır.
        
        Args:
            distance_matrix: Mesafe matrisi [from_id][to_id] = distance_km
            time_matrix: Süre matrisi [from_id][to_id] = time_min
            demands: Müşteri talepleri [customer_id] = demand
            vehicle_capacity: Araç kapasitesi
            max_drive_time: Maksimum sürüş süresi (dakika)
            depot_id: Depo noktası ID'si
        """
        self.distance_matrix = distance_matrix
        self.time_matrix = time_matrix
        self.demands = demands
        self.vehicle_capacity = vehicle_capacity
        self.max_drive_time = max_drive_time
        self.depot_id = depot_id
        
        # Tüm müşteri ID'lerini topla (depo hariç)
        all_ids = set(distance_matrix.keys())
        all_ids.update(time_matrix.keys())
        self.customer_ids = [cid for cid in all_ids if cid != depot_id]
        
        # Feromon matrisini başlat
        self._initialize_pheromone_matrix()
    
    def _initialize_pheromone_matrix(self):
        """Feromon matrisini başlangıç değerleriyle doldurur."""
        all_ids = set(self.distance_matrix.keys())
        all_ids.update(self.time_matrix.keys())
        
        self.pheromone_matrix = {}
        for from_id in all_ids:
            self.pheromone_matrix[from_id] = {}
            for to_id in all_ids:
                if from_id != to_id:
                    self.pheromone_matrix[from_id][to_id] = self.initial_pheromone
                else:
                    self.pheromone_matrix[from_id][to_id] = 0.0
    
    def construct_solution(self) -> Tuple[List[List[int]], float]:
        """
        Bir karınca için çözüm oluşturur.
        
        Returns:
            Tuple: (rotalar listesi, toplam maliyet)
            Rotalar: Her rota bir liste [depot, customer1, customer2, ..., depot]
        """
        if self.distance_matrix is None:
            raise ValueError("Önce initialize() metodunu çağırın!")
        
        routes = []
        unvisited_customers = set(self.customer_ids)
        total_cost = 0.0
        
        # Tüm müşteriler ziyaret edilene kadar yeni rotalar oluştur
        while unvisited_customers:
            route = self._construct_route(unvisited_customers)
            
            if len(route) > 2:  # En az depot -> customer -> depot
                routes.append(route)
                # Rota maliyetini hesapla
                route_cost = self._calculate_route_cost(route)
                total_cost += route_cost
            else:
                # Eğer hiç müşteri eklenemediyse, kalan müşterileri ziyaret edemiyoruz
                break
        
        return routes, total_cost
    
    def _construct_route(self, unvisited_customers: set) -> List[int]:
        """
        Tek bir rota oluşturur (depot'tan başlayıp depot'a döner).
        
        Args:
            unvisited_customers: Henüz ziyaret edilmemiş müşteriler
            
        Returns:
            Rota: [depot_id, customer1, customer2, ..., depot_id]
        """
        route = [self.depot_id]
        current_load = 0.0
        current_time = 0.0
        current_position = self.depot_id
        
        while unvisited_customers:
            # Uygun müşterileri bul (kapasite ve süre kısıtlarını sağlayan)
            feasible_customers = self._get_feasible_customers(
                unvisited_customers,
                current_position,
                current_load,
                current_time
            )
            
            if not feasible_customers:
                # Hiç uygun müşteri yoksa, depoya dön
                break
            
            # Olasılıksal seçim yap
            next_customer = self._select_next_customer(
                feasible_customers,
                current_position
            )
            
            # Müşteriyi rotaya ekle
            route.append(next_customer)
            unvisited_customers.remove(next_customer)
            
            # Yük ve süreyi güncelle
            current_load += self.demands[next_customer]
            travel_time = self.time_matrix[current_position][next_customer]
            current_time += travel_time
            current_position = next_customer
        
        # Depoya dön
        route.append(self.depot_id)
        
        return route
    
    def _get_feasible_customers(
        self,
        unvisited_customers: set,
        current_position: int,
        current_load: float,
        current_time: float
    ) -> List[int]:
        """
        Mevcut konumdan gidilebilecek uygun müşterileri döndürür.
        Kısıtlar: Kapasite ve süre kontrolü.
        
        Args:
            unvisited_customers: Ziyaret edilmemiş müşteriler
            current_position: Mevcut konum
            current_load: Mevcut yük
            current_time: Mevcut toplam süre
            
        Returns:
            Uygun müşteri ID'lerinin listesi
        """
        feasible = []
        
        for customer_id in unvisited_customers:
            # Kapasite kontrolü
            customer_demand = self.demands.get(customer_id, 0.0)
            if current_load + customer_demand > self.vehicle_capacity:
                continue
            
            # Süre kontrolü: Mevcut konumdan müşteriye + müşteriden depoya
            travel_to_customer = self.time_matrix[current_position].get(customer_id, float('inf'))
            travel_to_depot = self.time_matrix[customer_id].get(self.depot_id, float('inf'))
            
            if current_time + travel_to_customer + travel_to_depot > self.max_drive_time:
                continue
            
            feasible.append(customer_id)
        
        return feasible
    
    def _select_next_customer(
        self,
        feasible_customers: List[int],
        current_position: int
    ) -> int:
        """
        Olasılıksal seçim ile bir sonraki müşteriyi seçer.
        Formül: (Feromon ^ alpha) * ((1/Mesafe) ^ beta)
        
        Args:
            feasible_customers: Uygun müşteriler listesi
            current_position: Mevcut konum
            
        Returns:
            Seçilen müşteri ID'si
        """
        if not feasible_customers:
            raise ValueError("Uygun müşteri yok!")
        
        if len(feasible_customers) == 1:
            return feasible_customers[0]
        
        # Her müşteri için olasılık hesapla
        probabilities = []
        for customer_id in feasible_customers:
            # Feromon miktarı
            pheromone = self.pheromone_matrix[current_position].get(customer_id, 0.0)
            
            # Mesafe (sıfıra bölme hatası önleme)
            distance = self.distance_matrix[current_position].get(customer_id, float('inf'))
            if distance <= 0:
                distance = 0.0001
            
            # Olasılık değeri: (pheromone^alpha) * ((1/distance)^beta)
            prob = (pheromone ** self.alpha) * ((1.0 / distance) ** self.beta)
            probabilities.append(prob)
        
        # Olasılıkları normalize et
        total_prob = sum(probabilities)
        if total_prob == 0:
            # Eğer tüm olasılıklar 0 ise, rastgele seç
            return random.choice(feasible_customers)
        
        probabilities = [p / total_prob for p in probabilities]
        
        # Olasılıksal seçim yap
        return np.random.choice(feasible_customers, p=probabilities)
    
    def _calculate_route_cost(self, route: List[int]) -> float:
        """
        Bir rotanın toplam maliyetini hesaplar (mesafe).
        
        Args:
            route: Rota listesi [depot, customer1, ..., depot]
            
        Returns:
            Toplam mesafe (km)
        """
        if len(route) < 2:
            return 0.0
        
        total_distance = 0.0
        for i in range(len(route) - 1):
            from_id = route[i]
            to_id = route[i + 1]
            total_distance += self.distance_matrix[from_id].get(to_id, float('inf'))
        
        return total_distance
    
    def update_pheromones(self, solutions: List[Tuple[List[List[int]], float]]):
        """
        Feromon matrisini günceller.
        Önce buharlaşma uygulanır, sonra en iyi çözümlerden feromon eklenir.
        
        Args:
            solutions: (rotalar, maliyet) tuple'larının listesi
        """
        # Buharlaşma
        all_ids = set(self.pheromone_matrix.keys())
        for from_id in all_ids:
            for to_id in all_ids:
                if from_id != to_id:
                    self.pheromone_matrix[from_id][to_id] *= (1.0 - self.decay)
        
        # En iyi çözümden feromon ekle
        if solutions:
            # En iyi çözümü bul
            best_routes, best_cost = min(solutions, key=lambda x: x[1])
            
            # Feromon miktarı = 1 / maliyet (daha iyi çözüm = daha fazla feromon)
            pheromone_deposit = 1.0 / best_cost if best_cost > 0 else 1.0
            
            # En iyi rotadaki tüm kenarlara feromon ekle
            for route in best_routes:
                for i in range(len(route) - 1):
                    from_id = route[i]
                    to_id = route[i + 1]
                    if from_id != to_id:
                        self.pheromone_matrix[from_id][to_id] += pheromone_deposit
    
    def solve(self) -> Tuple[List[List[int]], float]:
        """
        ACO algoritmasını çalıştırır ve en iyi çözümü döndürür.
        
        Returns:
            Tuple: (en iyi rotalar, en iyi maliyet)
        """
        if self.distance_matrix is None:
            raise ValueError("Önce initialize() metodunu çağırın!")
        
        print(f"ACO algoritması başlatılıyor...")
        print(f"Karınca sayısı: {self.num_ants}, İterasyon sayısı: {self.num_iterations}")
        
        for iteration in range(self.num_iterations):
            # Her iterasyonda num_ants kadar karınca çözüm oluşturur
            solutions = []
            
            for ant in range(self.num_ants):
                routes, cost = self.construct_solution()
                solutions.append((routes, cost))
                
                # En iyi çözümü güncelle
                if cost < self.best_cost:
                    self.best_cost = cost
                    self.best_solution = routes
            
            # Feromon güncelleme
            self.update_pheromones(solutions)
            
            # İlerlemeyi kaydet
            self.best_solution_history.append(self.best_cost)
            
            # Her 10 iterasyonda bir ilerleme göster
            if (iteration + 1) % 10 == 0 or iteration == 0:
                print(f"İterasyon {iteration + 1}/{self.num_iterations} - En iyi maliyet: {self.best_cost:.2f} km")
        
        print(f"\nOptimizasyon tamamlandı!")
        print(f"En iyi maliyet: {self.best_cost:.2f} km")
        print(f"Rota sayısı: {len(self.best_solution)}")
        
        return self.best_solution, self.best_cost

