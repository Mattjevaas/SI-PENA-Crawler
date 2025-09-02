#!/usr/bin/env python3

import requests
from bs4 import BeautifulSoup
import time

def analyze_province_page(province_url):
    """
    Analyze the structure of a province detail page to understand
    how Kabupaten/Kota data is organized.
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        print(f"Analyzing: {province_url}")
        response = requests.get(province_url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all table rows with data
        rows = soup.find_all('tr', class_='nk-tb-item')
        print(f"Found {len(rows)} data rows")
        
        kabupaten_data = []
        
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
                    kabupaten_data.append({
                        'name': name,
                        'href': href
                    })
        
        return kabupaten_data
        
    except Exception as e:
        print(f"Error analyzing province page: {e}")
        return []

if __name__ == "__main__":
    # Test with Aceh province
    test_url = "https://si-pena.com/ppa/data-referensi/data-lembaga-provinsi.php?p=11"
    results = analyze_province_page(test_url)
    
    print(f"\nFound {len(results)} Kabupaten/Kota with links:")
    for item in results:
        print(f"- {item['name']}: {item['href']}")