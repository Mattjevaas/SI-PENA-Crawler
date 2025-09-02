#!/usr/bin/env python3

import requests
from bs4 import BeautifulSoup
import csv
import json
import time
from urllib.parse import urljoin
import sys

class ThreeLevelCrawler:
    def __init__(self, base_url="https://si-pena.com/ppa/data-referensi/"):
        self.base_url = base_url
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.request_count = 0
        
    def get_provinces(self):
        """Get all provinces from the main page"""
        try:
            url = urljoin(self.base_url, "index.php")
            response = self.session.get(url)
            response.raise_for_status()
            self.request_count += 1
            
            soup = BeautifulSoup(response.content, 'html.parser')
            provinces = []
            
            # Find all province links
            links = soup.find_all('a', href=lambda x: x and 'data-lembaga-provinsi.php' in x)
            
            for i, link in enumerate(links, 1):
                province_name = link.get_text(strip=True)
                href = link['href']
                
                provinces.append({
                    'no': i,
                    'name': province_name,
                    'href': href,
                    'full_url': urljoin(self.base_url, href)
                })
            
            return provinces
            
        except Exception as e:
            print(f"Error fetching provinces: {e}")
            return []
    
    def get_kabupaten_kota(self, province_url, province_name):
        """Get all Kabupaten/Kota for a specific province"""
        try:
            print(f"Fetching Kabupaten/Kota for {province_name}...")
            response = self.session.get(province_url)
            response.raise_for_status()
            self.request_count += 1
            
            soup = BeautifulSoup(response.content, 'html.parser')
            kabupaten_kota = []
            
            # Find all table rows with data
            rows = soup.find_all('tr', class_='nk-tb-item')
            
            for i, row in enumerate(rows[1:], 1):  # Skip header row
                cells = row.find_all('td')
                if len(cells) >= 2:
                    # Get name from second cell
                    name_cell = cells[1]
                    name = name_cell.get_text(strip=True)
                    
                    # Look for href link
                    link_element = name_cell.find('a')
                    href = link_element['href'] if link_element else None
                    
                    if name and href:
                        kabupaten_kota.append({
                            'no': i,
                            'name': name,
                            'href': href,
                            'full_url': urljoin(self.base_url, href),
                            'province': province_name
                        })
            
            print(f"Found {len(kabupaten_kota)} Kabupaten/Kota in {province_name}")
            return kabupaten_kota
            
        except Exception as e:
            print(f"Error fetching Kabupaten/Kota for {province_name}: {e}")
            return []
    
    def get_kecamatan(self, kabupaten_url, kabupaten_name, province_name):
        """Get all Kecamatan for a specific Kabupaten/Kota"""
        try:
            print(f"  Fetching Kecamatan for {kabupaten_name}...")
            response = self.session.get(kabupaten_url)
            response.raise_for_status()
            self.request_count += 1
            
            soup = BeautifulSoup(response.content, 'html.parser')
            kecamatan = []
            
            # Find all table rows with data
            rows = soup.find_all('tr', class_='nk-tb-item')
            
            for i, row in enumerate(rows[1:], 1):  # Skip header row
                cells = row.find_all('td')
                if len(cells) >= 2:
                    # Get name from second cell
                    name_cell = cells[1]
                    name = name_cell.get_text(strip=True)
                    
                    # Look for href link
                    link_element = name_cell.find('a')
                    href = link_element['href'] if link_element else None
                    
                    if name and href:
                        kecamatan.append({
                            'no': i,
                            'name': name,
                            'href': href,
                            'full_url': urljoin(self.base_url, href),
                            'kabupaten_kota': kabupaten_name,
                            'province': province_name
                        })
            
            print(f"    Found {len(kecamatan)} Kecamatan in {kabupaten_name}")
            return kecamatan
            
        except Exception as e:
            print(f"    Error fetching Kecamatan for {kabupaten_name}: {e}")
            return []
    
    def crawl_all_data(self, limit_provinces=None, limit_kabupaten=None):
        """Crawl all three levels of data with optional limits for testing"""
        print("Starting three-level crawl...")
        
        # Get all provinces
        provinces = self.get_provinces()
        if limit_provinces:
            provinces = provinces[:limit_provinces]
            print(f"Limited to first {limit_provinces} provinces for testing")
        
        print(f"Found {len(provinces)} provinces")
        
        all_data = {
            'provinces': provinces,
            'kabupaten_kota': [],
            'kecamatan': [],
            'summary': {
                'total_provinces': len(provinces),
                'total_kabupaten_kota': 0,
                'total_kecamatan': 0,
                'total_requests': 0
            }
        }
        
        # For each province, get its Kabupaten/Kota
        for province in provinces:
            try:
                kabupaten_kota_list = self.get_kabupaten_kota(
                    province['full_url'], 
                    province['name']
                )
                
                if limit_kabupaten:
                    kabupaten_kota_list = kabupaten_kota_list[:limit_kabupaten]
                
                all_data['kabupaten_kota'].extend(kabupaten_kota_list)
                
                # For each Kabupaten/Kota, get its Kecamatan
                for kabupaten in kabupaten_kota_list:
                    try:
                        kecamatan_list = self.get_kecamatan(
                            kabupaten['full_url'],
                            kabupaten['name'],
                            province['name']
                        )
                        all_data['kecamatan'].extend(kecamatan_list)
                        
                        # Rate limiting - be respectful to the server
                        time.sleep(1.5)  # Increased delay for three-level crawling
                        
                    except Exception as e:
                        print(f"    Error processing Kabupaten {kabupaten['name']}: {e}")
                        continue
                
                # Additional delay between provinces
                time.sleep(2)
                
            except Exception as e:
                print(f"Error processing province {province['name']}: {e}")
                continue
        
        all_data['summary']['total_kabupaten_kota'] = len(all_data['kabupaten_kota'])
        all_data['summary']['total_kecamatan'] = len(all_data['kecamatan'])
        all_data['summary']['total_requests'] = self.request_count
        
        return all_data
    
    def save_to_csv(self, data, filename_prefix='three_level_data'):
        """Save the crawled data to CSV files"""
        # Save provinces
        provinces_file = f"{filename_prefix}_provinces.csv"
        with open(provinces_file, 'w', newline='', encoding='utf-8') as f:
            if data['provinces']:
                writer = csv.DictWriter(f, fieldnames=data['provinces'][0].keys())
                writer.writeheader()
                writer.writerows(data['provinces'])
        
        # Save Kabupaten/Kota
        kabupaten_file = f"{filename_prefix}_kabupaten_kota.csv"
        with open(kabupaten_file, 'w', newline='', encoding='utf-8') as f:
            if data['kabupaten_kota']:
                writer = csv.DictWriter(f, fieldnames=data['kabupaten_kota'][0].keys())
                writer.writeheader()
                writer.writerows(data['kabupaten_kota'])
        
        # Save Kecamatan
        kecamatan_file = f"{filename_prefix}_kecamatan.csv"
        with open(kecamatan_file, 'w', newline='', encoding='utf-8') as f:
            if data['kecamatan']:
                writer = csv.DictWriter(f, fieldnames=data['kecamatan'][0].keys())
                writer.writeheader()
                writer.writerows(data['kecamatan'])
        
        print(f"Data saved to {provinces_file}, {kabupaten_file}, and {kecamatan_file}")
    
    def save_to_json(self, data, filename='three_level_data.json'):
        """Save the crawled data to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")

def main():
    crawler = ThreeLevelCrawler()
    
    # Ask user for testing mode
    print("Three-Level Indonesian Administrative Data Crawler")
    print("=" * 50)
    print("This will crawl Province -> Kabupaten/Kota -> Kecamatan data")
    print("Full crawl may take 30+ minutes and make 1000+ requests")
    print()
    
    mode = input("Choose mode:\n1. Test mode (first 2 provinces, 3 kabupaten each)\n2. Full crawl (all data)\nEnter choice (1 or 2): ").strip()
    
    if mode == "1":
        print("\nRunning in TEST MODE...")
        data = crawler.crawl_all_data(limit_provinces=2, limit_kabupaten=3)
        filename_prefix = "test_three_level_data"
    else:
        print("\nRunning FULL CRAWL...")
        confirm = input("This will make 1000+ requests. Continue? (y/N): ").strip().lower()
        if confirm != 'y':
            print("Crawl cancelled.")
            return
        data = crawler.crawl_all_data()
        filename_prefix = "full_three_level_data"
    
    # Display summary
    print("\n" + "="*60)
    print("CRAWLING SUMMARY")
    print("="*60)
    print(f"Total Provinces: {data['summary']['total_provinces']}")
    print(f"Total Kabupaten/Kota: {data['summary']['total_kabupaten_kota']}")
    print(f"Total Kecamatan: {data['summary']['total_kecamatan']}")
    print(f"Total HTTP Requests: {data['summary']['total_requests']}")
    
    # Show sample data
    if data['kecamatan']:
        print("\nSample Kecamatan data:")
        for item in data['kecamatan'][:5]:
            print(f"- {item['name']} ({item['kabupaten_kota']}, {item['province']}) | {item['href']}")
    
    # Save data
    crawler.save_to_csv(data, filename_prefix)
    crawler.save_to_json(data, f"{filename_prefix}.json")
    
    print(f"\nThree-level crawling completed successfully!")

if __name__ == "__main__":
    main()