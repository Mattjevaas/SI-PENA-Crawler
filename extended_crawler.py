#!/usr/bin/env python3

import requests
from bs4 import BeautifulSoup
import csv
import json
import time
from urllib.parse import urljoin

class ExtendedProvinceCrawler:
    def __init__(self, base_url="https://si-pena.com/ppa/data-referensi/"):
        self.base_url = base_url
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
    def get_provinces(self):
        """Get all provinces from the main page"""
        try:
            url = urljoin(self.base_url, "index.php")
            response = self.session.get(url)
            response.raise_for_status()
            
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
    
    def crawl_all_data(self):
        """Crawl all provinces and their Kabupaten/Kota"""
        print("Starting extended crawl...")
        
        # Get all provinces
        provinces = self.get_provinces()
        print(f"Found {len(provinces)} provinces")
        
        all_data = {
            'provinces': provinces,
            'kabupaten_kota': [],
            'summary': {
                'total_provinces': len(provinces),
                'total_kabupaten_kota': 0
            }
        }
        
        # For each province, get its Kabupaten/Kota
        for province in provinces:
            try:
                kabupaten_kota = self.get_kabupaten_kota(
                    province['full_url'], 
                    province['name']
                )
                all_data['kabupaten_kota'].extend(kabupaten_kota)
                
                # Add rate limiting to be respectful
                time.sleep(1)
                
            except Exception as e:
                print(f"Error processing province {province['name']}: {e}")
                continue
        
        all_data['summary']['total_kabupaten_kota'] = len(all_data['kabupaten_kota'])
        
        return all_data
    
    def save_to_csv(self, data, filename='extended_data.csv'):
        """Save the crawled data to CSV files"""
        # Save provinces
        provinces_file = filename.replace('.csv', '_provinces.csv')
        with open(provinces_file, 'w', newline='', encoding='utf-8') as f:
            if data['provinces']:
                writer = csv.DictWriter(f, fieldnames=data['provinces'][0].keys())
                writer.writeheader()
                writer.writerows(data['provinces'])
        
        # Save Kabupaten/Kota
        kabupaten_file = filename.replace('.csv', '_kabupaten_kota.csv')
        with open(kabupaten_file, 'w', newline='', encoding='utf-8') as f:
            if data['kabupaten_kota']:
                writer = csv.DictWriter(f, fieldnames=data['kabupaten_kota'][0].keys())
                writer.writeheader()
                writer.writerows(data['kabupaten_kota'])
        
        print(f"Data saved to {provinces_file} and {kabupaten_file}")
    
    def save_to_json(self, data, filename='extended_data.json'):
        """Save the crawled data to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")

def main():
    crawler = ExtendedProvinceCrawler()
    
    # Crawl all data
    data = crawler.crawl_all_data()
    
    # Display summary
    print("\n" + "="*50)
    print("CRAWLING SUMMARY")
    print("="*50)
    print(f"Total Provinces: {data['summary']['total_provinces']}")
    print(f"Total Kabupaten/Kota: {data['summary']['total_kabupaten_kota']}")
    
    # Show sample data
    if data['kabupaten_kota']:
        print("\nSample Kabupaten/Kota data:")
        for item in data['kabupaten_kota'][:5]:
            print(f"- {item['name']} ({item['province']}) | {item['href']}")
    
    # Save data
    crawler.save_to_csv(data)
    crawler.save_to_json(data)
    
    print("\nExtended crawling completed successfully!")

if __name__ == "__main__":
    main()