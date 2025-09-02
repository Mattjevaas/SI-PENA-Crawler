#!/usr/bin/env python3

import requests
from bs4 import BeautifulSoup
import time

def analyze_kabupaten_page(kabupaten_url):
    """
    Analyze the structure of a Kabupaten/Kota detail page to understand
    how Kecamatan data is organized.
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        print(f"Analyzing: {kabupaten_url}")
        response = requests.get(kabupaten_url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all table rows with data
        rows = soup.find_all('tr', class_='nk-tb-item')
        print(f"Found {len(rows)} data rows")
        
        kecamatan_data = []
        
        for i, row in enumerate(rows[1:6]):  # Skip header, analyze first 5 rows
            cells = row.find_all('td')
            if len(cells) >= 2:
                # Check for links in the second cell (name column)
                name_cell = cells[1]
                name = name_cell.get_text(strip=True)
                
                # Look for href link
                link_element = name_cell.find('a')
                href = link_element['href'] if link_element else None
                
                print(f"Row {i+1}: {name}")
                print(f"  Link: {href}")
                print(f"  Cells: {len(cells)}")
                
                if href:
                    kecamatan_data.append({
                        'name': name,
                        'href': href
                    })
        
        return kecamatan_data
        
    except Exception as e:
        print(f"Error analyzing kabupaten page: {e}")
        return []

if __name__ == "__main__":
    # Test with a Kabupaten from Aceh
    test_url = "https://si-pena.com/ppa/data-referensi/data-lembaga-kotakab.php?p=11&kk=11.12"
    results = analyze_kabupaten_page(test_url)
    
    print(f"\nFound {len(results)} Kecamatan with links:")
    for item in results:
        print(f"- {item['name']}: {item['href']}")
    
    # Test with another Kabupaten to see pattern
    print("\n" + "="*50)
    print("Testing another Kabupaten...")
    test_url2 = "https://si-pena.com/ppa/data-referensi/data-lembaga-kotakab.php?p=11&kk=11.06"
    results2 = analyze_kabupaten_page(test_url2)
    
    print(f"\nFound {len(results2)} Kecamatan with links:")
    for item in results2:
        print(f"- {item['name']}: {item['href']}")