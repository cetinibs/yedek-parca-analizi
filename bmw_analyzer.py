#!/usr/bin/env python3
"""
BMW Yedek Parça Analizi
Sahibinden.com'dan BMW 1,2,3,4,5 serisi araçların verilerini çeker ve analiz eder.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re
from typing import List, Dict, Optional
import json
from datetime import datetime


class BMWAnalyzer:
    """BMW araç verilerini çeken ve analiz eden sınıf."""

    # BMW serileri
    BMW_SERIES = {
        '1': ['116', '118', '120', '125', '130', '135', '140'],
        '2': ['216', '218', '220', '225', '228', '230', 'M2'],
        '3': ['316', '318', '320', '323', '325', '328', '330', '335', '340', 'M3'],
        '4': ['418', '420', '425', '428', '430', '435', '440', 'M4'],
        '5': ['516', '518', '520', '523', '525', '528', '530', '535', '540', '545', '550', 'M5']
    }

    def __init__(self, base_url: str = "https://www.sahibinden.com/bmw", min_year: int = 2010):
        """
        Args:
            base_url: Sahibinden.com BMW araç listesi URL'i
            min_year: Minimum araç model yılı
        """
        self.base_url = base_url
        self.min_year = min_year
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.vehicles = []

    def detect_series(self, model_name: str) -> Optional[str]:
        """
        Araç model adından BMW serisini tespit eder.

        Args:
            model_name: Araç model adı (örn: "BMW 320i")

        Returns:
            Seri numarası (1-5 arası) veya None
        """
        model_name = model_name.upper()

        for series, models in self.BMW_SERIES.items():
            for model in models:
                if model.upper() in model_name:
                    return series

        # Regex ile seri tespiti (örn: "3 Serisi", "3 Series")
        series_match = re.search(r'\b([1-5])\s*(?:SERİSİ|SERIES|SERİ)\b', model_name)
        if series_match:
            return series_match.group(1)

        # Model kodundan seri tespiti (örn: "320", "530")
        model_match = re.search(r'\b([1-5])(?:\d{2})', model_name)
        if model_match:
            return model_match.group(1)

        return None

    def fetch_page(self, url: str, page: int = 1) -> Optional[BeautifulSoup]:
        """
        Sahibinden.com sayfasını çeker.

        Args:
            url: Çekilecek URL
            page: Sayfa numarası

        Returns:
            BeautifulSoup nesnesi veya None
        """
        try:
            params = {'a5_min': self.min_year, 'pagingOffset': (page - 1) * 20}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'lxml')
        except requests.RequestException as e:
            print(f"Sayfa çekme hatası: {e}")
            return None

    def parse_listing(self, listing) -> Optional[Dict]:
        """
        İlan HTML elemanını parse eder.

        Args:
            listing: BeautifulSoup ilan elementi

        Returns:
            İlan verileri dict veya None
        """
        try:
            # Başlık ve model
            title_elem = listing.find('a', class_='classifiedTitle')
            if not title_elem:
                return None

            title = title_elem.get_text(strip=True)
            url = 'https://www.sahibinden.com' + title_elem['href']

            # Seriyi tespit et
            series = self.detect_series(title)
            if not series:
                return None

            # Fiyat
            price_elem = listing.find('td', class_='searchResultsPriceValue')
            if price_elem:
                price_text = price_elem.get_text(strip=True).replace('.', '').replace('TL', '').strip()
                try:
                    price = int(price_text)
                except ValueError:
                    price = None
            else:
                price = None

            # Yıl, KM, ve diğer özellikler
            attrs = listing.find_all('td', class_='searchResultsAttributeValue')
            year = None
            km = None

            if len(attrs) >= 2:
                year_text = attrs[0].get_text(strip=True)
                try:
                    year = int(year_text)
                except ValueError:
                    pass

                km_text = attrs[1].get_text(strip=True).replace('.', '').replace('km', '').strip()
                try:
                    km = int(km_text)
                except ValueError:
                    pass

            # Konum
            location_elem = listing.find('td', class_='searchResultsLocationValue')
            location = location_elem.get_text(strip=True) if location_elem else None

            # Tarih
            date_elem = listing.find('td', class_='searchResultsDateValue')
            date = date_elem.get_text(strip=True) if date_elem else None

            return {
                'title': title,
                'series': series,
                'url': url,
                'price': price,
                'year': year,
                'km': km,
                'location': location,
                'date': date,
                'scraped_at': datetime.now().isoformat()
            }

        except Exception as e:
            print(f"İlan parse hatası: {e}")
            return None

    def scrape_vehicles(self, max_pages: int = 5) -> List[Dict]:
        """
        BMW araç ilanlarını çeker.

        Args:
            max_pages: Maksimum çekilecek sayfa sayısı

        Returns:
            Araç verilerinin listesi
        """
        print(f"BMW araç ilanları çekiliyor (max {max_pages} sayfa)...")

        for page in range(1, max_pages + 1):
            print(f"\nSayfa {page}/{max_pages} çekiliyor...")

            soup = self.fetch_page(self.base_url, page)
            if not soup:
                print(f"Sayfa {page} çekilemedi, devam ediliyor...")
                continue

            # İlanları bul
            listings = soup.find_all('tr', class_='searchResultsItem')

            if not listings:
                print(f"Sayfa {page}'de ilan bulunamadı.")
                break

            # Her ilanı parse et
            for listing in listings:
                vehicle_data = self.parse_listing(listing)
                if vehicle_data and vehicle_data['series'] in ['1', '2', '3', '4', '5']:
                    self.vehicles.append(vehicle_data)
                    print(f"  ✓ {vehicle_data['title']} (Seri: {vehicle_data['series']})")

            # Rate limiting
            time.sleep(2)

        print(f"\nToplam {len(self.vehicles)} BMW ilan çekildi.")
        return self.vehicles

    def save_to_csv(self, filename: str = 'bmw_vehicles.csv'):
        """Verileri CSV dosyasına kaydeder."""
        if not self.vehicles:
            print("Kaydedilecek veri yok.")
            return

        df = pd.DataFrame(self.vehicles)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"\nVeriler '{filename}' dosyasına kaydedildi.")

    def save_to_json(self, filename: str = 'bmw_vehicles.json'):
        """Verileri JSON dosyasına kaydeder."""
        if not self.vehicles:
            print("Kaydedilecek veri yok.")
            return

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.vehicles, f, ensure_ascii=False, indent=2)
        print(f"Veriler '{filename}' dosyasına kaydedildi.")

    def analyze_by_series(self) -> pd.DataFrame:
        """Serilere göre analiz yapar."""
        if not self.vehicles:
            print("Analiz edilecek veri yok.")
            return pd.DataFrame()

        df = pd.DataFrame(self.vehicles)

        # Serilere göre grupla
        analysis = df.groupby('series').agg({
            'price': ['count', 'mean', 'median', 'min', 'max'],
            'year': ['mean', 'min', 'max'],
            'km': ['mean', 'min', 'max']
        }).round(2)

        print("\n" + "="*80)
        print("BMW SERİLERİNE GÖRE ANALİZ")
        print("="*80)
        print(analysis)
        print("="*80)

        return analysis

    def get_series_summary(self) -> Dict:
        """Her seri için özet bilgi döndürür."""
        if not self.vehicles:
            return {}

        df = pd.DataFrame(self.vehicles)
        summary = {}

        for series in ['1', '2', '3', '4', '5']:
            series_df = df[df['series'] == series]
            if len(series_df) > 0:
                summary[f'BMW {series} Serisi'] = {
                    'ilan_sayisi': len(series_df),
                    'ortalama_fiyat': int(series_df['price'].mean()) if series_df['price'].notna().any() else None,
                    'min_fiyat': int(series_df['price'].min()) if series_df['price'].notna().any() else None,
                    'max_fiyat': int(series_df['price'].max()) if series_df['price'].notna().any() else None,
                    'ortalama_yil': round(series_df['year'].mean(), 1) if series_df['year'].notna().any() else None,
                    'ortalama_km': int(series_df['km'].mean()) if series_df['km'].notna().any() else None,
                }

        return summary


def main():
    """Ana program."""
    print("="*80)
    print("BMW YEDEK PARÇA ANALİZİ")
    print("BMW 1, 2, 3, 4, 5 Serisi Araç Verileri")
    print("="*80)

    # Analyzer oluştur
    analyzer = BMWAnalyzer(min_year=2010)

    # Verileri çek
    analyzer.scrape_vehicles(max_pages=5)

    # Analiz yap
    analyzer.analyze_by_series()

    # Özet bilgi
    summary = analyzer.get_series_summary()
    print("\n" + "="*80)
    print("SERİ BAZLI ÖZET")
    print("="*80)
    for series_name, data in summary.items():
        print(f"\n{series_name}:")
        for key, value in data.items():
            print(f"  {key}: {value:,}" if isinstance(value, int) else f"  {key}: {value}")
    print("="*80)

    # Verileri kaydet
    analyzer.save_to_csv('bmw_vehicles.csv')
    analyzer.save_to_json('bmw_vehicles.json')

    print("\nAnaliz tamamlandı!")


if __name__ == "__main__":
    main()
