#!/usr/bin/env python3
"""
Kecamatan Page Structure Analyzer
Analyzes the HTML structure of Kecamatan detail pages to identify Nama Lembaga and Alamat data.
"""

import requests
from bs4 import BeautifulSoup
import time

def analyze_kecamatan_page(url):
    """
    Analyze the structure of a Kecamatan detail page
    """
    try:
        print(f"\nAnalyzing: {url}")
        
        # Add headers to mimic a real browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        print(f"Status Code: {response.status_code}")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for tables that might contain Lembaga data
        tables = soup.find_all('table')
        print(f"Found {len(tables)} tables")
        
        for i, table in enumerate(tables):
            print(f"\n--- Table {i+1} ---")
            rows = table.find_all('tr')
            print(f"Rows in table: {len(rows)}")
            
            # Check first few rows for structure
            for j, row in enumerate(rows[:5]):
                cells = row.find_all(['td', 'th'])
                print(f"  Row {j+1}: {len(cells)} cells")
                
                for k, cell in enumerate(cells):
                    text = cell.get_text(strip=True)
                    if text:
                        print(f"    Cell {k+1}: {text[:50]}{'...' if len(text) > 50 else ''}")
                    
                    # Check for links
                    links = cell.find_all('a')
                    if links:
                        for link in links:
                            href = link.get('href', '')
                            link_text = link.get_text(strip=True)
                            print(f"      Link: {link_text} -> {href}")
        
        # Look for specific patterns that might indicate Lembaga data
        print("\n--- Looking for Lembaga patterns ---")
        
        # Search for text containing "Lembaga", "Nama", "Alamat"
        lembaga_elements = soup.find_all(text=lambda text: text and any(word in text.lower() for word in ['lembaga', 'nama', 'alamat']))
        print(f"Found {len(lembaga_elements)} elements containing Lembaga/Nama/Alamat keywords")
        
        for elem in lembaga_elements[:10]:  # Show first 10
            print(f"  Text: {elem.strip()[:100]}{'...' if len(elem.strip()) > 100 else ''}")
        
        return True
        
    except requests.RequestException as e:
        print(f"Error fetching {url}: {e}")
        return False
    except Exception as e:
        print(f"Error analyzing {url}: {e}")
        return False

def main():
    """
    Test the analyzer with sample Kecamatan URLs
    """
    print("Kecamatan Page Structure Analyzer")
    print("=" * 50)
    
    # Sample Kecamatan URLs from our test data
    test_urls = [
        "https://si-pena.com/ppa/data-referensi/data-lembaga-kecamatan.php?p=11&kk=11.12&kc=11.12.01",  # Blang Pidie
        "https://si-pena.com/ppa/data-referensi/data-lembaga-kecamatan.php?p=11&kk=11.06&kc=11.06.03",  # Indrapuri
        "https://si-pena.com/ppa/data-referensi/data-lembaga-kecamatan.php?p=51&kk=51.03&kc=51.03.01"   # Sample from Bali
    ]
    
    for url in test_urls:
        success = analyze_kecamatan_page(url)
        if success:
            print(f"\n✓ Successfully analyzed: {url}")
        else:
            print(f"\n✗ Failed to analyze: {url}")
        
        # Add delay between requests
        time.sleep(2)
    
    print("\nAnalysis completed!")

if __name__ == "__main__":
    main()