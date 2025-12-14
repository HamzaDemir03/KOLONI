"""
Veri yükleme ve işleme modülü.
CSV ve Excel dosyalarını okur ve hızlı erişim için matris formatına çevirir.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, Optional
import os


class DataLoader:
    """
    CSV ve Excel dosyalarını yükleyen ve işleyen sınıf.
    Orders ve Distance-Time Matrix verilerini okur ve erişilebilir formata çevirir.
    """
    
    def __init__(self):
        """DataLoader'ı başlatır."""
        self.orders_df: Optional[pd.DataFrame] = None
        self.distance_time_df: Optional[pd.DataFrame] = None
        self.distance_matrix: Optional[Dict[int, Dict[int, float]]] = None
        self.time_matrix: Optional[Dict[int, Dict[int, float]]] = None
        self.customer_ids: Optional[list] = None
    
    def load_orders(self, file_path: str, sheet_name: str = 'Orders') -> pd.DataFrame:
        """
        Orders dosyasını okur (CSV veya Excel).
        
        Args:
            file_path: Orders dosyasının yolu (.csv veya .xlsx)
            sheet_name: Excel dosyası için sheet adı (varsayılan: 'Orders')
            
        Returns:
            Orders verilerini içeren DataFrame
        """
        if file_path.endswith('.csv'):
            self.orders_df = pd.read_csv(file_path)
        elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            self.orders_df = pd.read_excel(file_path, sheet_name=sheet_name)
        else:
            raise ValueError(f"Desteklenmeyen dosya formatı: {file_path}")
        
        return self.orders_df
    
    def load_distance_time_matrix(self, file_path: str, sheet_name: str = 'Distance-Time Matrices') -> pd.DataFrame:
        """
        Distance-Time Matrices dosyasını okur (CSV veya Excel).
        
        Args:
            file_path: Distance-Time Matrices dosyasının yolu (.csv veya .xlsx)
            sheet_name: Excel dosyası için sheet adı (varsayılan: 'Distance-Time Matrices')
            
        Returns:
            Distance-Time Matrix verilerini içeren DataFrame
        """
        if file_path.endswith('.csv'):
            self.distance_time_df = pd.read_csv(file_path)
        elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            self.distance_time_df = pd.read_excel(file_path, sheet_name=sheet_name)
        else:
            raise ValueError(f"Desteklenmeyen dosya formatı: {file_path}")
        
        return self.distance_time_df
    
    def build_matrices(self) -> Tuple[Dict[int, Dict[int, float]], Dict[int, Dict[int, float]]]:
        """
        Distance ve Time verilerini hızlı erişim için dictionary formatına çevirir.
        
        Format: distance_matrix[from_id][to_id] = distance_km
                time_matrix[from_id][to_id] = time_min
        
        Returns:
            Tuple: (distance_matrix, time_matrix) dictionary'leri
        """
        if self.distance_time_df is None:
            raise ValueError("Önce load_distance_time_matrix() fonksiyonunu çağırın!")
        
        # Dictionary yapılarını oluştur
        self.distance_matrix = {}
        self.time_matrix = {}
        
        # Tüm unique ID'leri topla (hem 'from' hem 'to' sütunlarından)
        all_ids = set(self.distance_time_df['from'].unique())
        all_ids.update(self.distance_time_df['to'].unique())
        self.customer_ids = sorted(list(all_ids))
        
        # Her ID için boş dictionary oluştur
        for customer_id in self.customer_ids:
            self.distance_matrix[customer_id] = {}
            self.time_matrix[customer_id] = {}
        
        # DataFrame'deki her satırı işle
        for _, row in self.distance_time_df.iterrows():
            from_id = int(row['from'])
            to_id = int(row['to'])
            distance = float(row['distance(km)'])
            time = float(row['time(min)'])
            
            self.distance_matrix[from_id][to_id] = distance
            self.time_matrix[from_id][to_id] = time
        
        return self.distance_matrix, self.time_matrix
    
    def get_distance(self, from_id: int, to_id: int) -> float:
        """
        İki nokta arası mesafeyi döndürür.
        
        Args:
            from_id: Başlangıç noktası ID'si
            to_id: Hedef noktası ID'si
            
        Returns:
            Mesafe (km)
        """
        if self.distance_matrix is None:
            raise ValueError("Önce build_matrices() fonksiyonunu çağırın!")
        
        return self.distance_matrix.get(from_id, {}).get(to_id, float('inf'))
    
    def get_time(self, from_id: int, to_id: int) -> float:
        """
        İki nokta arası süreyi döndürür.
        
        Args:
            from_id: Başlangıç noktası ID'si
            to_id: Hedef noktası ID'si
            
        Returns:
            Süre (dakika)
        """
        if self.time_matrix is None:
            raise ValueError("Önce build_matrices() fonksiyonunu çağırın!")
        
        return self.time_matrix.get(from_id, {}).get(to_id, float('inf'))
    
    def get_customer_demand(self, customer_id: int) -> float:
        """
        Müşterinin talep miktarını döndürür.
        
        Args:
            customer_id: Müşteri ID'si
            
        Returns:
            Talep miktarı
        """
        if self.orders_df is None:
            raise ValueError("Önce load_orders() fonksiyonunu çağırın!")
        
        customer_row = self.orders_df[self.orders_df['Index'] == customer_id]
        if customer_row.empty:
            raise ValueError(f"Müşteri ID {customer_id} bulunamadı!")
        
        return float(customer_row.iloc[0]['Demand'])
    
    def get_all_customer_ids(self) -> list:
        """
        Tüm müşteri ID'lerini döndürür.
        
        Returns:
            Müşteri ID'lerinin listesi
        """
        if self.orders_df is None:
            raise ValueError("Önce load_orders() fonksiyonunu çağırın!")
        
        return self.orders_df['Index'].tolist()

