import requests
from bs4 import BeautifulSoup
import re

def analyze_website_structure():
    """Analyze the HTML structure of the target website"""
    url = "https://si-pena.com/ppa/data-referensi/index.php"
    
    try:
        # Add headers to mimic a real browser request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        print(f"Fetching data from: {url}")
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        print(f"Status Code: {response.status_code}")
        print(f"Content Length: {len(response.content)} bytes")
        
        # Parse HTML with BeautifulSoup
        soup = BeautifulSoup(response.content, 'html.parser')
        
        print("\n=== ANALYZING HTML STRUCTURE ===")
        
        # Look for tables
        tables = soup.find_all('table')
        print(f"\nFound {len(tables)} table(s)")
        
        # Look for links
        links = soup.find_all('a', href=True)
        print(f"Found {len(links)} link(s)")
        
        # Look for province-related content
        province_patterns = ['provinsi', 'province', 'wilayah', 'daerah']
        
        print("\n=== SEARCHING FOR PROVINCE-RELATED CONTENT ===")
        for pattern in province_patterns:
            elements = soup.find_all(text=re.compile(pattern, re.IGNORECASE))
            if elements:
                print(f"\nFound '{pattern}' in {len(elements)} text elements:")
                for i, elem in enumerate(elements[:5]):  # Show first 5
                    print(f"  {i+1}. {elem.strip()[:100]}...")
        
        # Look for table rows that might contain province data
        rows = soup.find_all('tr')
        print(f"\nFound {len(rows)} table row(s)")
        
        if rows:
            print("\n=== ANALYZING TABLE STRUCTURE ===")
            for i, row in enumerate(rows[:10]):  # Analyze first 10 rows
                cells = row.find_all(['td', 'th'])
                if cells:
                    print(f"\nRow {i+1}: {len(cells)} cells")
                    for j, cell in enumerate(cells[:5]):  # Show first 5 cells
                        text = cell.get_text(strip=True)
                        links_in_cell = cell.find_all('a', href=True)
                        if text or links_in_cell:
                            print(f"  Cell {j+1}: '{text[:50]}...' | Links: {len(links_in_cell)}")
                            for link in links_in_cell:
                                print(f"    -> {link.get('href')} | Text: '{link.get_text(strip=True)[:30]}...'")
        
        # Look for specific patterns that might indicate province links
        print("\n=== SEARCHING FOR POTENTIAL PROVINCE LINKS ===")
        potential_links = []
        for link in links:
            href = link.get('href', '')
            text = link.get_text(strip=True)
            
            # Check if link might be province-related
            if any(pattern in href.lower() or pattern in text.lower() 
                   for pattern in ['provinsi', 'province', 'wilayah', 'daerah', 'data-referensi']):
                potential_links.append((href, text))
        
        if potential_links:
            print(f"Found {len(potential_links)} potential province links:")
            for href, text in potential_links[:10]:  # Show first 10
                print(f"  -> {href} | Text: '{text[:50]}...'")
        else:
            print("No obvious province links found. Let's check all links:")
            for i, link in enumerate(links[:20]):  # Show first 20 links
                href = link.get('href', '')
                text = link.get_text(strip=True)
                print(f"  {i+1}. {href} | Text: '{text[:50]}...'")
        
        return soup
        
    except requests.RequestException as e:
        print(f"Error fetching the website: {e}")
        return None
    except Exception as e:
        print(f"Error analyzing structure: {e}")
        return None

if __name__ == "__main__":
    analyze_website_structure()