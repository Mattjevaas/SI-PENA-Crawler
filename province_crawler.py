#!/usr/bin/env python3
"""
Province Crawler for si-pena.com
Extracts province names and their corresponding href links from the data reference page.
"""

import requests
from bs4 import BeautifulSoup
import csv
import json
from urllib.parse import urljoin
import time

class ProvinceCrawler:
    def __init__(self, base_url="https://si-pena.com/ppa/data-referensi/index.php"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.provinces = []
    
    def fetch_page(self, url):
        """Fetch a web page with error handling"""
        try:
            print(f"Fetching: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def extract_provinces(self):
        """Extract province names and links from the main page"""
        response = self.fetch_page(self.base_url)
        if not response:
            return []
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all table rows
        rows = soup.find_all('tr', class_='nk-tb-item')
        print(f"Found {len(rows)} table rows")
        
        provinces = []
        
        for i, row in enumerate(rows, 1):
            try:
                # Find all cells in the row
                cells = row.find_all('td', class_='nk-tb-col')
                
                if len(cells) >= 2:
                    # The second cell typically contains the province link
                    province_cell = cells[1]
                    
                    # Look for a link in the province cell
                    link = province_cell.find('a', href=True)
                    
                    if link:
                        province_name = link.get_text(strip=True)
                        href = link.get('href')
                        
                        # Create full URL
                        full_url = urljoin(self.base_url, href)
                        
                        # Extract additional data from other cells if available
                        additional_data = {}
                        if len(cells) >= 3:
                            additional_data['total_lembaga'] = cells[2].get_text(strip=True)
                        if len(cells) >= 4:
                            additional_data['bentuk_pendidikan'] = cells[3].get_text(strip=True)
                        if len(cells) >= 5:
                            additional_data['lembaga_inklusif'] = cells[4].get_text(strip=True)
                        if len(cells) >= 6:
                            additional_data['jumlah_siswa'] = cells[5].get_text(strip=True)
                        if len(cells) >= 7:
                            additional_data['jumlah_gtk'] = cells[6].get_text(strip=True)
                        
                        province_data = {
                            'no': i,
                            'name': province_name,
                            'href': href,
                            'full_url': full_url,
                            **additional_data
                        }
                        
                        provinces.append(province_data)
                        print(f"{i:2d}. {province_name:<30} -> {href}")
                    
            except Exception as e:
                print(f"Error processing row {i}: {e}")
                continue
        
        self.provinces = provinces
        return provinces
    
    def print_results(self):
        """Print the extracted province data in a formatted way"""
        if not self.provinces:
            print("No provinces found!")
            return
        
        print("\n" + "="*80)
        print(f"EXTRACTED {len(self.provinces)} PROVINCES")
        print("="*80)
        
        for province in self.provinces:
            print(f"\n{province['no']:2d}. Province: {province['name']}")
            print(f"    Link: {province['href']}")
            print(f"    Full URL: {province['full_url']}")
            
            # Print additional data if available
            if 'total_lembaga' in province:
                print(f"    Total Lembaga: {province['total_lembaga']}")
            if 'bentuk_pendidikan' in province:
                print(f"    Bentuk Pendidikan: {province['bentuk_pendidikan'][:50]}...")
    
    def save_to_csv(self, filename="provinces.csv"):
        """Save the extracted data to a CSV file"""
        if not self.provinces:
            print("No data to save!")
            return
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['no', 'name', 'href', 'full_url', 'total_lembaga', 
                             'bentuk_pendidikan', 'lembaga_inklusif', 'jumlah_siswa', 'jumlah_gtk']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for province in self.provinces:
                    writer.writerow(province)
            
            print(f"\nData saved to {filename}")
        except Exception as e:
            print(f"Error saving to CSV: {e}")
    
    def save_to_json(self, filename="provinces.json"):
        """Save the extracted data to a JSON file"""
        if not self.provinces:
            print("No data to save!")
            return
        
        try:
            with open(filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(self.provinces, jsonfile, indent=2, ensure_ascii=False)
            
            print(f"Data saved to {filename}")
        except Exception as e:
            print(f"Error saving to JSON: {e}")
    
    def crawl(self, save_csv=True, save_json=True):
        """Main crawling method"""
        print("Starting Province Crawler...")
        print(f"Target URL: {self.base_url}")
        
        # Extract provinces
        provinces = self.extract_provinces()
        
        if provinces:
            # Print results
            self.print_results()
            
            # Save to files
            if save_csv:
                self.save_to_csv()
            if save_json:
                self.save_to_json()
            
            print(f"\nCrawling completed! Found {len(provinces)} provinces.")
        else:
            print("No provinces found. Please check the website structure.")
        
        return provinces

def main():
    """Main function to run the crawler"""
    crawler = ProvinceCrawler()
    provinces = crawler.crawl()
    
    # Print simple list for quick reference
    print("\n" + "="*50)
    print("PROVINCE LIST WITH LINKS:")
    print("="*50)
    for province in provinces:
        print(f"{province['name']:<30} | {province['href']}")

if __name__ == "__main__":
    main()