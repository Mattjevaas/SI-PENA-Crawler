#!/usr/bin/env python3
"""
Concurrent Four-Level SI-PENA Crawler
Extracts Indonesian administrative data at four levels with concurrency:
1. Province
2. Kabupaten/Kota (Regency/City)
3. Kecamatan (Sub-district)
4. Lembaga (Institution) with Nama Lembaga and Alamat

Features:
- Concurrent/parallel processing using asyncio
- Single CSV output with all hierarchical data
- Thread-safe data collection
- Rate limiting and error handling
"""

import asyncio
import aiohttp
from bs4 import BeautifulSoup
import csv
import json
import time
from urllib.parse import urljoin
from datetime import datetime
import threading
from concurrent.futures import ThreadPoolExecutor

class ConcurrentFourLevelCrawler:
    def __init__(self, max_concurrent=10):
        self.base_url = "https://si-pena.com/ppa/data-referensi/"
        self.max_concurrent = max_concurrent
        self.semaphore = asyncio.Semaphore(max_concurrent)
        
        # Thread-safe data storage
        self.all_data = []
        self.data_lock = threading.Lock()
        
        # Statistics
        self.stats = {
            'provinces': 0,
            'kabupaten_kota': 0,
            'kecamatan': 0,
            'lembaga': 0,
            'requests': 0,
            'start_time': None,
            'end_time': None
        }
        
        # Headers for requests
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    async def fetch_page(self, session, url):
        """Fetch a page with error handling and rate limiting"""
        async with self.semaphore:
            try:
                self.stats['requests'] += 1
                async with session.get(url, headers=self.headers, timeout=30) as response:
                    response.raise_for_status()
                    content = await response.text()
                    await asyncio.sleep(0.5)  # Rate limiting - reduced for concurrency
                    return content
            except Exception as e:
                print(f"Error fetching {url}: {e}")
                return None
    
    async def extract_provinces(self, session):
        """Extract all provinces from the main page"""
        print("Extracting provinces...")
        url = "https://si-pena.com/ppa/data-referensi/"
        
        content = await self.fetch_page(session, url)
        if not content:
            return []
        
        soup = BeautifulSoup(content, 'html.parser')
        provinces = []
        
        # Find all links that contain "data-lembaga-provinsi.php"
        province_links = soup.find_all('a', href=lambda href: href and 'data-lembaga-provinsi.php' in href)
        
        for link in province_links:
            province_name = link.get_text(strip=True)
            href = link.get('href', '')
            
            # Skip empty names or generic links
            if province_name and len(province_name) > 2 and 'Provinsi' not in province_name:
                full_url = urljoin(self.base_url, href)
                
                province_data = {
                    'name': province_name,
                    'href': href,
                    'full_url': full_url
                }
                
                provinces.append(province_data)
        
        self.stats['provinces'] = len(provinces)
        print(f"Found {len(provinces)} provinces")
        return provinces
    
    async def extract_kabupaten_kota(self, session, province_data, limit=None):
        """Extract Kabupaten/Kota for a specific province"""
        print(f"Fetching Kabupaten/Kota for {province_data['name']}...")
        
        content = await self.fetch_page(session, province_data['full_url'])
        if not content:
            return []
        
        soup = BeautifulSoup(content, 'html.parser')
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
                    kabupaten_name = cells[1].get_text(strip=True)
                    
                    # Get the link
                    link = cells[1].find('a')
                    if link:
                        href = link.get('href', '')
                        full_url = urljoin(self.base_url, href)
                        
                        kabupaten_data = {
                            'name': kabupaten_name,
                            'href': href,
                            'full_url': full_url,
                            'province': province_data['name']
                        }
                        
                        kabupaten_list.append(kabupaten_data)
        
        print(f"  Found {len(kabupaten_list)} Kabupaten/Kota in {province_data['name']}")
        return kabupaten_list
    
    async def extract_kecamatan(self, session, kabupaten_data, limit=None):
        """Extract Kecamatan for a specific Kabupaten/Kota"""
        print(f"  Fetching Kecamatan for {kabupaten_data['name']}...")
        
        content = await self.fetch_page(session, kabupaten_data['full_url'])
        if not content:
            return []
        
        soup = BeautifulSoup(content, 'html.parser')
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
                    kecamatan_name = cells[1].get_text(strip=True)
                    
                    # Get the link
                    link = cells[1].find('a')
                    if link:
                        href = link.get('href', '')
                        full_url = urljoin(self.base_url, href)
                        
                        kecamatan_data = {
                            'name': kecamatan_name,
                            'href': href,
                            'full_url': full_url,
                            'kabupaten_kota': kabupaten_data['name'],
                            'province': kabupaten_data['province']
                        }
                        
                        kecamatan_list.append(kecamatan_data)
        
        print(f"    Found {len(kecamatan_list)} Kecamatan in {kabupaten_data['name']}")
        return kecamatan_list
    
    async def extract_lembaga(self, session, kecamatan_data, limit=None):
        """Extract Lembaga (institutions) for a specific Kecamatan"""
        print(f"    Fetching Lembaga for {kecamatan_data['name']}...")
        
        content = await self.fetch_page(session, kecamatan_data['full_url'])
        if not content:
            return []
        
        soup = BeautifulSoup(content, 'html.parser')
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
                    
                    # Create comprehensive record with all hierarchical data
                    lembaga_data = {
                        'level': 'lembaga',
                        'province': kecamatan_data['province'],
                        'kabupaten_kota': kecamatan_data['kabupaten_kota'],
                        'kecamatan': kecamatan_data['name'],
                        'no': no,
                        'npsn': npsn,
                        'nama_lembaga': nama_lembaga,
                        'alamat': alamat,
                        'inklusif': inklusif,
                        'kelurahan_desa': kelurahan,
                        'status': status,
                        'detail_link': detail_link,
                        'extracted_at': datetime.now().isoformat()
                    }
                    
                    lembaga_list.append(lembaga_data)
        
        # Thread-safe addition to main data collection
        with self.data_lock:
            self.all_data.extend(lembaga_list)
        
        print(f"      Found {len(lembaga_list)} Lembaga in {kecamatan_data['name']}")
        return lembaga_list
    
    async def process_kecamatan(self, session, kecamatan_data, limit=None):
        """Process a single kecamatan (extract lembaga)"""
        lembaga_list = await self.extract_lembaga(session, kecamatan_data, limit)
        self.stats['lembaga'] += len(lembaga_list)
        return lembaga_list
    
    async def process_kabupaten(self, session, kabupaten_data, limit_kecamatan=None, limit_lembaga=None):
        """Process a single kabupaten (extract kecamatan and their lembaga)"""
        kecamatan_list = await self.extract_kecamatan(session, kabupaten_data, limit_kecamatan)
        self.stats['kecamatan'] += len(kecamatan_list)
        
        # Process all kecamatan concurrently
        tasks = []
        for kecamatan in kecamatan_list:
            task = self.process_kecamatan(session, kecamatan, limit_lembaga)
            tasks.append(task)
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        
        return kecamatan_list
    
    async def process_province(self, session, province_data, limit_kabupaten=None, limit_kecamatan=None, limit_lembaga=None):
        """Process a single province (extract kabupaten and their hierarchical data)"""
        kabupaten_list = await self.extract_kabupaten_kota(session, province_data, limit_kabupaten)
        self.stats['kabupaten_kota'] += len(kabupaten_list)
        
        # Process all kabupaten concurrently
        tasks = []
        for kabupaten in kabupaten_list:
            task = self.process_kabupaten(session, kabupaten, limit_kecamatan, limit_lembaga)
            tasks.append(task)
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        
        return kabupaten_list
    
    async def crawl_test_mode(self):
        """Test mode: crawl limited data for testing"""
        print("Running in CONCURRENT TEST MODE...")
        print("Limited to first 1 province, 2 kabupaten each, 2 kecamatan each, 3 lembaga each")
        
        self.stats['start_time'] = datetime.now()
        
        async with aiohttp.ClientSession() as session:
            provinces = await self.extract_provinces(session)
            if not provinces:
                return False
            
            # Limit to first province for testing
            test_provinces = provinces[:1]
            
            # Process provinces concurrently (though only 1 in test mode)
            tasks = []
            for province in test_provinces:
                task = self.process_province(session, province, 
                                           limit_kabupaten=2, 
                                           limit_kecamatan=2, 
                                           limit_lembaga=3)
                tasks.append(task)
            
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
        
        self.stats['end_time'] = datetime.now()
        return True
    
    async def crawl_full_mode(self):
        """Full mode: crawl all data concurrently"""
        print("Running in CONCURRENT FULL MODE...")
        print("This will process all data with concurrent requests")
        
        self.stats['start_time'] = datetime.now()
        
        async with aiohttp.ClientSession() as session:
            provinces = await self.extract_provinces(session)
            if not provinces:
                return False
            
            # Process all provinces concurrently
            tasks = []
            for province in provinces:
                task = self.process_province(session, province)
                tasks.append(task)
            
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
        
        self.stats['end_time'] = datetime.now()
        return True
    
    def save_single_csv(self, filename="concurrent_four_level_data.csv"):
        """Save all data to a single CSV file with hierarchical structure"""
        if not self.all_data:
            print("No data to save")
            return
        
        # Define CSV headers
        headers = [
            'level', 'province', 'kabupaten_kota', 'kecamatan',
            'no', 'npsn', 'nama_lembaga', 'alamat', 'inklusif',
            'kelurahan_desa', 'status', 'detail_link', 'extracted_at'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(self.all_data)
        
        print(f"Data saved to {filename}")
    
    def save_json_file(self, filename="concurrent_four_level_data.json"):
        """Save all data to a JSON file"""
        # Convert datetime objects to strings for JSON serialization
        stats_copy = self.stats.copy()
        if stats_copy.get('start_time'):
            stats_copy['start_time'] = stats_copy['start_time'].isoformat()
        if stats_copy.get('end_time'):
            stats_copy['end_time'] = stats_copy['end_time'].isoformat()
        
        data = {
            'data': self.all_data,
            'statistics': stats_copy,
            'total_records': len(self.all_data)
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"Data saved to {filename}")
    
    def print_summary(self):
        """Print crawling summary"""
        duration = None
        if self.stats['start_time'] and self.stats['end_time']:
            duration = self.stats['end_time'] - self.stats['start_time']
        
        print("\n" + "=" * 60)
        print("CONCURRENT FOUR-LEVEL CRAWLING SUMMARY")
        print("=" * 60)
        print(f"Total Provinces: {self.stats['provinces']}")
        print(f"Total Kabupaten/Kota: {self.stats['kabupaten_kota']}")
        print(f"Total Kecamatan: {self.stats['kecamatan']}")
        print(f"Total Lembaga: {self.stats['lembaga']}")
        print(f"Total Records in CSV: {len(self.all_data)}")
        print(f"Total HTTP Requests: {self.stats['requests']}")
        print(f"Max Concurrent Requests: {self.max_concurrent}")
        
        if duration:
            print(f"Total Duration: {duration}")
            if self.stats['requests'] > 0:
                avg_time = duration.total_seconds() / self.stats['requests']
                print(f"Average Time per Request: {avg_time:.2f} seconds")
        
        if self.all_data:
            print("\nSample Lembaga data:")
            for i, lembaga in enumerate(self.all_data[:5]):
                print(f"- {lembaga['nama_lembaga']} ({lembaga['kecamatan']}, {lembaga['kabupaten_kota']}, {lembaga['province']})")
                print(f"  Alamat: {lembaga['alamat'][:100]}{'...' if len(lembaga['alamat']) > 100 else ''}")

async def main():
    print("SI-PENA Concurrent Four-Level Crawler")
    print("Extracts: Province -> Kabupaten/Kota -> Kecamatan -> Lembaga data")
    print("Features: Concurrent processing + Single CSV output")
    print()
    
    print("Choose mode:")
    print("1. Test mode (1 province, limited data, concurrent)")
    print("2. Full crawl (all data, concurrent - WARNING: Very intensive!)")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    # Configure concurrency level
    max_concurrent = 10 if choice == "1" else 20
    crawler = ConcurrentFourLevelCrawler(max_concurrent=max_concurrent)
    
    print(f"\nStarting concurrent four-level crawl with max {max_concurrent} concurrent requests...")
    
    if choice == "1":
        success = await crawler.crawl_test_mode()
        csv_filename = "test_concurrent_four_level_data.csv"
        json_filename = "test_concurrent_four_level_data.json"
    else:
        success = await crawler.crawl_full_mode()
        csv_filename = "concurrent_four_level_data.csv"
        json_filename = "concurrent_four_level_data.json"
    
    if success:
        crawler.print_summary()
        
        print(f"\nSaving data to single CSV file...")
        crawler.save_single_csv(csv_filename)
        
        print(f"Saving data to JSON file...")
        crawler.save_json_file(json_filename)
        
        print(f"\nConcurrent four-level crawling completed successfully!")
        print(f"All data consolidated in: {csv_filename}")
    else:
        print("\nCrawling failed!")

if __name__ == "__main__":
    asyncio.run(main())