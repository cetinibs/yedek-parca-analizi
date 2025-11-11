#!/usr/bin/env python3
"""
BMW Araç Verilerini Görselleştirme Modülü
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path
import warnings

warnings.filterwarnings('ignore')

# Türkçe karakter desteği için
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# Seaborn stil
sns.set_style("whitegrid")
sns.set_palette("husl")


class BMWVisualizer:
    """BMW araç verilerini görselleştiren sınıf."""

    def __init__(self, csv_file: str = 'bmw_vehicles.csv'):
        """
        Args:
            csv_file: Veri dosyası yolu
        """
        self.csv_file = csv_file
        self.df = None
        self.output_dir = Path('charts')
        self.output_dir.mkdir(exist_ok=True)

    def load_data(self):
        """CSV dosyasından verileri yükler."""
        try:
            self.df = pd.read_csv(self.csv_file)
            print(f"✓ {len(self.df)} kayıt yüklendi: {self.csv_file}")

            # Veri temizleme
            self.df = self.df.dropna(subset=['series', 'price'])
            print(f"✓ Temizleme sonrası: {len(self.df)} kayıt")

        except FileNotFoundError:
            print(f"❌ Dosya bulunamadı: {self.csv_file}")
            print("Önce 'python bmw_analyzer.py' komutunu çalıştırın.")
            return False

        return True

    def plot_price_by_series(self):
        """Serilere göre fiyat dağılımı grafiği."""
        if self.df is None or len(self.df) == 0:
            return

        plt.figure(figsize=(12, 6))

        # Box plot
        series_order = ['1', '2', '3', '4', '5']
        data_to_plot = [self.df[self.df['series'] == s]['price'].dropna() for s in series_order]

        bp = plt.boxplot(data_to_plot, labels=[f'BMW {s} Serisi' for s in series_order],
                         patch_artist=True, showmeans=True)

        # Renklendirme
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
        for patch, color in zip(bp['boxes'], colors):
            patch.set_facecolor(color)

        plt.title('BMW Serilerine Göre Fiyat Dağılımı', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('BMW Serisi', fontsize=12)
        plt.ylabel('Fiyat (TL)', fontsize=12)
        plt.xticks(rotation=15)
        plt.grid(True, alpha=0.3)

        # Y ekseni formatı
        ax = plt.gca()
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

        plt.tight_layout()
        output_file = self.output_dir / 'price_by_series_boxplot.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Grafik kaydedildi: {output_file}")
        plt.close()

    def plot_price_comparison(self):
        """Serilere göre ortalama fiyat karşılaştırması."""
        if self.df is None or len(self.df) == 0:
            return

        plt.figure(figsize=(10, 6))

        # Serilere göre ortalama fiyat
        series_avg = self.df.groupby('series')['price'].agg(['mean', 'count']).reset_index()
        series_avg = series_avg.sort_values('series')

        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
        bars = plt.bar([f'BMW {s} Serisi' for s in series_avg['series']],
                       series_avg['mean'],
                       color=colors[:len(series_avg)])

        # Değerleri çubukların üzerine yaz
        for i, (bar, count) in enumerate(zip(bars, series_avg['count'])):
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height):,} TL\n({count} ilan)',
                    ha='center', va='bottom', fontsize=10, fontweight='bold')

        plt.title('BMW Serilerine Göre Ortalama Fiyat', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('BMW Serisi', fontsize=12)
        plt.ylabel('Ortalama Fiyat (TL)', fontsize=12)
        plt.xticks(rotation=15)
        plt.grid(True, axis='y', alpha=0.3)

        # Y ekseni formatı
        ax = plt.gca()
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

        plt.tight_layout()
        output_file = self.output_dir / 'avg_price_by_series.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Grafik kaydedildi: {output_file}")
        plt.close()

    def plot_year_distribution(self):
        """Model yılı dağılımı."""
        if self.df is None or len(self.df) == 0:
            return

        # Yıl verisi olanları filtrele
        df_year = self.df.dropna(subset=['year'])

        if len(df_year) == 0:
            return

        plt.figure(figsize=(12, 6))

        # Her seri için ayrı histogram
        series_list = sorted(df_year['series'].unique())
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']

        for i, series in enumerate(series_list):
            series_data = df_year[df_year['series'] == series]['year']
            plt.hist(series_data, bins=15, alpha=0.6, label=f'BMW {series} Serisi',
                    color=colors[int(series)-1])

        plt.title('BMW Araçların Model Yılı Dağılımı', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Model Yılı', fontsize=12)
        plt.ylabel('İlan Sayısı', fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)

        plt.tight_layout()
        output_file = self.output_dir / 'year_distribution.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Grafik kaydedildi: {output_file}")
        plt.close()

    def plot_km_vs_price(self):
        """Kilometre vs Fiyat scatter plot."""
        if self.df is None or len(self.df) == 0:
            return

        # KM ve fiyat verisi olanları filtrele
        df_scatter = self.df.dropna(subset=['km', 'price'])

        if len(df_scatter) == 0:
            return

        plt.figure(figsize=(12, 7))

        # Serilere göre renklendir
        series_list = sorted(df_scatter['series'].unique())
        colors_map = {'1': '#FF6B6B', '2': '#4ECDC4', '3': '#45B7D1', '4': '#FFA07A', '5': '#98D8C8'}

        for series in series_list:
            series_data = df_scatter[df_scatter['series'] == series]
            plt.scatter(series_data['km'], series_data['price'],
                       alpha=0.6, s=100, label=f'BMW {series} Serisi',
                       color=colors_map.get(series, '#999999'))

        plt.title('Kilometre - Fiyat İlişkisi', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Kilometre', fontsize=12)
        plt.ylabel('Fiyat (TL)', fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)

        # Eksen formatı
        ax = plt.gca()
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x/1000)}K'))
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

        plt.tight_layout()
        output_file = self.output_dir / 'km_vs_price.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Grafik kaydedildi: {output_file}")
        plt.close()

    def plot_series_distribution(self):
        """Serilere göre ilan sayısı dağılımı."""
        if self.df is None or len(self.df) == 0:
            return

        plt.figure(figsize=(10, 6))

        # Serilere göre say
        series_counts = self.df['series'].value_counts().sort_index()

        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
        bars = plt.bar([f'BMW {s}\nSerisi' for s in series_counts.index],
                       series_counts.values,
                       color=colors[:len(series_counts)])

        # Değerleri çubukların üzerine yaz
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}',
                    ha='center', va='bottom', fontsize=12, fontweight='bold')

        plt.title('BMW Serilerine Göre İlan Dağılımı', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('BMW Serisi', fontsize=12)
        plt.ylabel('İlan Sayısı', fontsize=12)
        plt.grid(True, axis='y', alpha=0.3)

        plt.tight_layout()
        output_file = self.output_dir / 'series_distribution.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Grafik kaydedildi: {output_file}")
        plt.close()

    def generate_report(self):
        """Tüm grafikleri oluşturur."""
        print("="*80)
        print("BMW GÖRSELLEŞTIRME RAPORU OLUŞTURULUYOR")
        print("="*80)

        if not self.load_data():
            return

        print(f"\nGrafikler oluşturuluyor...")

        self.plot_series_distribution()
        self.plot_price_comparison()
        self.plot_price_by_series()
        self.plot_year_distribution()
        self.plot_km_vs_price()

        print("\n" + "="*80)
        print(f"Tüm grafikler '{self.output_dir}' klasörüne kaydedildi!")
        print("="*80)


def main():
    """Ana program."""
    visualizer = BMWVisualizer('bmw_vehicles.csv')
    visualizer.generate_report()


if __name__ == "__main__":
    main()
