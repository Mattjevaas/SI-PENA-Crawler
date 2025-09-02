#!/usr/bin/env python3
"""
Four-Level SI-PENA Crawler
Extracts Indonesian administrative data at four levels:
1. Province
2. Kabupaten/Kota (Regency/City)
3. Kecamatan (Sub-district)
4. Lembaga (Institution) with Nama Lembaga and Alamat
"""

import requests
from bs4 import BeautifulSoup
import csv
import json
import time
from urllib.parse import urljoin

class FourLevelCrawler:
    def __init__(self):
        self.base_url = "https://si-pena.com/ppa/data-referensi/"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Data storage
        self.provinces = []
        self.kabupaten_kota = []
        self.kecamatan = []
        self.lembaga = []
        
        # Statistics
        self.stats = {
            'provinces': 0,
            'kabupaten_kota': 0,
            'kecamatan': 0,
            'lembaga': 0,
            'requests': 0
        }
    
    def fetch_page(self, url):
        """Fetch a page with error handling and rate limiting"""
        try:
            self.stats['requests'] += 1
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            time.sleep(2)  # Rate limiting
            return response
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def extract_provinces(self):
        """Extract all provinces from the main page"""
        print("Extracting provinces...")
        url = "https://si-pena.com/ppa/data-referensi/"
        
        response = self.fetch_page(url)
        if not response:
            return False
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all links that contain "data-lembaga-provinsi.php"
        province_links = soup.find_all('a', href=lambda href: href and 'data-lembaga-provinsi.php' in href)
        
        if not province_links:
            print("No province links found")
            return False
        
        for link in province_links:
            province_name = link.get_text(strip=True)
            href = link.get('href', '')
            
            # Skip empty names or generic links
            if province_name and len(province_name) > 2 and 'Provinsi' not in province_name:
                full_url = urljoin(self.base_url, href)
                
                province_data = {
                    'no': len(self.provinces) + 1,
                    'name': province_name,
                    'href': href,
                    'full_url': full_url
                }
                
                self.provinces.append(province_data)
        
        self.stats['provinces'] = len(self.provinces)
        print(f"Found {len(self.provinces)} provinces")
        return True
    
    def extract_kabupaten_kota(self, province_data, limit=None):
        """Extract Kabupaten/Kota for a specific province"""
        print(f"Fetching Kabupaten/Kota for {province_data['name']}...")
        
        response = self.fetch_page(province_data['full_url'])
        if not response:
            return []
        
        soup = BeautifulSoup(response.content, 'html.parser')
        kabupaten_list = []
        
        # Find data rows (skip header)
        table = soup.find('table')
        if table:
            rows = table.find_all('tr')[1:]  # Skip header
            
            for i, row in enumerate(rows):
                if limit and i >= limit:
                    break
                    
                cells = row.find_all('td')
                if len(cells) >= 2:
                    link_cell = cells[1].find('a')
                    if link_cell:
                        name = link_cell.get_text(strip=True)
                        href = link_cell.get('href', '')
                        full_url = urljoin(self.base_url, href)
                        
                        kabupaten_data = {
                            'no': len(self.kabupaten_kota) + 1,
                            'name': name,
                            'href': href,
                            'full_url': full_url,
                            'province': province_data['name']
                        }
                        
                        kabupaten_list.append(kabupaten_data)
                        self.kabupaten_kota.append(kabupaten_data)
        
        print(f"Found {len(kabupaten_list)} Kabupaten/Kota in {province_data['name']}")
        return kabupaten_list
    
    def extract_kecamatan(self, kabupaten_data, limit=None):
        """Extract Kecamatan for a specific Kabupaten/Kota"""
        print(f"  Fetching Kecamatan for {kabupaten_data['name']}...")
        
        response = self.fetch_page(kabupaten_data['full_url'])
        if not response:
            return []
        
        soup = BeautifulSoup(response.content, 'html.parser')
        kecamatan_list = []
        
        # Find data rows (skip header)
        table = soup.find('table')
        if table:
            rows = table.find_all('tr')[1:]  # Skip header
            
            for i, row in enumerate(rows):
                if limit and i >= limit:
                    break
                    
                cells = row.find_all('td')
                if len(cells) >= 2:
                    link_cell = cells[1].find('a')
                    if link_cell:
                        name = link_cell.get_text(strip=True)
                        href = link_cell.get('href', '')
                        full_url = urljoin(self.base_url, href)
                        
                        kecamatan_data = {
                            'no': len(self.kecamatan) + 1,
                            'name': name,
                            'href': href,
                            'full_url': full_url,
                            'kabupaten_kota': kabupaten_data['name'],
                            'province': kabupaten_data['province']
                        }
                        
                        kecamatan_list.append(kecamatan_data)
                        self.kecamatan.append(kecamatan_data)
        
        print(f"    Found {len(kecamatan_list)} Kecamatan in {kabupaten_data['name']}")
        return kecamatan_list
    
    def extract_lembaga(self, kecamatan_data, limit=None):
        """Extract Lembaga (institutions) for a specific Kecamatan"""
        print(f"    Fetching Lembaga for {kecamatan_data['name']}...")
        
        response = self.fetch_page(kecamatan_data['full_url'])
        if not response:
            return []
        
        soup = BeautifulSoup(response.content, 'html.parser')
        lembaga_list = []
        
        # Find data rows (skip header)
        table = soup.find('table')
        if table:
            rows = table.find_all('tr')[1:]  # Skip header
            
            for i, row in enumerate(rows):
                if limit and i >= limit:
                    break
                    
                cells = row.find_all('td')
                if len(cells) >= 5:  # No, NPSN, Nama Lembaga, Inklusif, Alamat, ...
                    no = cells[0].get_text(strip=True)
                    npsn = cells[1].get_text(strip=True)
                    nama_lembaga = cells[2].get_text(strip=True)
                    inklusif = cells[3].get_text(strip=True) if len(cells) > 3 else ''
                    alamat = cells[4].get_text(strip=True) if len(cells) > 4 else ''
                    kelurahan = cells[5].get_text(strip=True) if len(cells) > 5 else ''
                    status = cells[6].get_text(strip=True) if len(cells) > 6 else ''
                    
                    # Get detail link if available
                    detail_link = ''
                    npsn_link = cells[1].find('a')
                    if npsn_link:
                        detail_link = npsn_link.get('href', '')
                        if detail_link:
                            detail_link = urljoin(self.base_url, detail_link)
                    
                    lembaga_data = {
                        'no': len(self.lembaga) + 1,
                        'npsn': npsn,
                        'nama_lembaga': nama_lembaga,
                        'alamat': alamat,
                        'inklusif': inklusif,
                        'kelurahan_desa': kelurahan,
                        'status': status,
                        'detail_link': detail_link,
                        'kecamatan': kecamatan_data['name'],
                        'kabupaten_kota': kecamatan_data['kabupaten_kota'],
                        'province': kecamatan_data['province']
                    }
                    
                    lembaga_list.append(lembaga_data)
                    self.lembaga.append(lembaga_data)
        
        print(f"      Found {len(lembaga_list)} Lembaga in {kecamatan_data['name']}")
        return lembaga_list
    
    def crawl_test_mode(self):
        """Test mode: crawl limited data for testing"""
        print("Running in TEST MODE...")
        print("Limited to first 1 province, 2 kabupaten each, 2 kecamatan each, 3 lembaga each")
        
        if not self.extract_provinces():
            return False
        
        # Limit to first province for testing
        test_provinces = self.provinces[:1]
        
        for province in test_provinces:
            kabupaten_list = self.extract_kabupaten_kota(province, limit=2)
            
            for kabupaten in kabupaten_list:
                kecamatan_list = self.extract_kecamatan(kabupaten, limit=2)
                
                for kecamatan in kecamatan_list:
                    self.extract_lembaga(kecamatan, limit=3)
        
        self.stats['provinces'] = len(test_provinces)
        self.stats['kabupaten_kota'] = len(self.kabupaten_kota)
        self.stats['kecamatan'] = len(self.kecamatan)
        self.stats['lembaga'] = len(self.lembaga)
        
        return True
    
    def crawl_full_mode(self):
        """Full mode: crawl all data"""
        print("Running in FULL MODE...")
        print("This will take several hours and make thousands of requests")
        
        if not self.extract_provinces():
            return False
        
        for province in self.provinces:
            kabupaten_list = self.extract_kabupaten_kota(province)
            
            for kabupaten in kabupaten_list:
                kecamatan_list = self.extract_kecamatan(kabupaten)
                
                for kecamatan in kecamatan_list:
                    self.extract_lembaga(kecamatan)
        
        self.stats['provinces'] = len(self.provinces)
        self.stats['kabupaten_kota'] = len(self.kabupaten_kota)
        self.stats['kecamatan'] = len(self.kecamatan)
        self.stats['lembaga'] = len(self.lembaga)
        
        return True
    
    def save_csv_files(self, prefix="four_level_data"):
        """Save data to CSV files"""
        # Save provinces
        with open(f'{prefix}_provinces.csv', 'w', newline='', encoding='utf-8') as f:
            if self.provinces:
                writer = csv.DictWriter(f, fieldnames=self.provinces[0].keys())
                writer.writeheader()
                writer.writerows(self.provinces)
        
        # Save kabupaten/kota
        with open(f'{prefix}_kabupaten_kota.csv', 'w', newline='', encoding='utf-8') as f:
            if self.kabupaten_kota:
                writer = csv.DictWriter(f, fieldnames=self.kabupaten_kota[0].keys())
                writer.writeheader()
                writer.writerows(self.kabupaten_kota)
        
        # Save kecamatan
        with open(f'{prefix}_kecamatan.csv', 'w', newline='', encoding='utf-8') as f:
            if self.kecamatan:
                writer = csv.DictWriter(f, fieldnames=self.kecamatan[0].keys())
                writer.writeheader()
                writer.writerows(self.kecamatan)
        
        # Save lembaga
        with open(f'{prefix}_lembaga.csv', 'w', newline='', encoding='utf-8') as f:
            if self.lembaga:
                writer = csv.DictWriter(f, fieldnames=self.lembaga[0].keys())
                writer.writeheader()
                writer.writerows(self.lembaga)
    
    def save_json_file(self, filename="four_level_data.json"):
        """Save all data to a single JSON file"""
        data = {
            'provinces': self.provinces,
            'kabupaten_kota': self.kabupaten_kota,
            'kecamatan': self.kecamatan,
            'lembaga': self.lembaga,
            'statistics': self.stats
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def print_summary(self):
        """Print crawling summary"""
        print("\n" + "=" * 60)
        print("FOUR-LEVEL CRAWLING SUMMARY")
        print("=" * 60)
        print(f"Total Provinces: {self.stats['provinces']}")
        print(f"Total Kabupaten/Kota: {self.stats['kabupaten_kota']}")
        print(f"Total Kecamatan: {self.stats['kecamatan']}")
        print(f"Total Lembaga: {self.stats['lembaga']}")
        print(f"Total HTTP Requests: {self.stats['requests']}")
        
        if self.lembaga:
            print("\nSample Lembaga data:")
            for i, lembaga in enumerate(self.lembaga[:5]):
                print(f"- {lembaga['nama_lembaga']} ({lembaga['kecamatan']}, {lembaga['kabupaten_kota']}, {lembaga['province']})")
                print(f"  Alamat: {lembaga['alamat'][:100]}{'...' if len(lembaga['alamat']) > 100 else ''}")

def main():
    print("SI-PENA Four-Level Crawler")
    print("Extracts: Province -> Kabupaten/Kota -> Kecamatan -> Lembaga data")
    print("Full crawl may take several hours and make thousands of requests")
    print()
    
    print("Choose mode:")
    print("1. Test mode (1 province, limited data)")
    print("2. Full crawl (all data - WARNING: Very time consuming!)")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    crawler = FourLevelCrawler()
    
    print("\nStarting four-level crawl...")
    
    if choice == "1":
        success = crawler.crawl_test_mode()
        prefix = "test_four_level_data"
        json_filename = "test_four_level_data.json"
    else:
        success = crawler.crawl_full_mode()
        prefix = "four_level_data"
        json_filename = "four_level_data.json"
    
    if success:
        crawler.print_summary()
        
        print(f"\nSaving data to CSV files...")
        crawler.save_csv_files(prefix)
        
        print(f"Saving data to JSON file...")
        crawler.save_json_file(json_filename)
        
        print(f"Data saved to {prefix}_provinces.csv, {prefix}_kabupaten_kota.csv, {prefix}_kecamatan.csv, and {prefix}_lembaga.csv")
        print(f"Data saved to {json_filename}")
        
        print("\nFour-level crawling completed successfully!")
    else:
        print("\nCrawling failed!")

if __name__ == "__main__":
    main()