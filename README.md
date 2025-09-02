# SI-PENA Indonesia Administrative Data Crawler

A comprehensive Python web crawler that extracts Indonesian administrative data from the SI-PENA (Sistem Informasi Pemerintahan Nasional) website. This crawler can extract province names, Kabupaten/Kota (regencies/cities), Kecamatan (sub-districts), and Lembaga (institutions) with their Nama Lembaga and Alamat information.

## Features

### Four-Level Data Extraction
- **Province Level**: Extracts all 37 Indonesian provinces
- **Kabupaten/Kota Level**: Extracts all regencies and cities within each province
- **Kecamatan Level**: Extracts all sub-districts within each regency/city
- **Lembaga Level**: Extracts all institutions with Nama Lembaga (institution names) and Alamat (addresses)
- **Hierarchical Relationships**: Maintains complete parent-child relationships across all four administrative levels
- **Three-level data extraction**: Provinces, their Kabupaten/Kota, and Kecamatan
- Extracts all 37 Indonesian provinces from SI-PENA website
- Retrieves 411+ Kabupaten/Kota with their corresponding href links
- Exports data to both CSV and JSON formats
- Hierarchical data structure showing province-regency relationships
- Rate limiting to respect server resources
- Robust error handling and user-agent rotation
- Clean, readable output format

## Installation

1. Clone or download this repository
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Province Crawler

Run the original province-only crawler:

```bash
python3 province_crawler.py
```

### Extended Crawler (Recommended)

Run the comprehensive crawler that extracts both provinces and Kabupaten/Kota:

```bash
python3 extended_crawler.py
```

### Three-Level Crawler

```bash
python3 three_level_crawler.py
```

The three-level crawler offers two modes:
1. **Test Mode**: Crawls first 2 provinces with limited Kabupaten/Kota for testing
2. **Full Mode**: Extracts complete three-level hierarchy (Province → Kabupaten/Kota → Kecamatan)

### Four-Level Crawler

```bash
python3 four_level_crawler.py
```

The four-level crawler offers two modes:
1. **Test Mode**: Crawls 1 province with limited data for testing
2. **Full Mode**: Extracts complete four-level hierarchy (Province → Kabupaten/Kota → Kecamatan → Lembaga)

The four-level crawler will:
1. Extract all provinces from the main page
2. Visit each province's detail page to get Kabupaten/Kota
3. Visit each Kabupaten/Kota page to extract all Kecamatan
4. Visit each Kecamatan page to extract all Lembaga with Nama Lembaga and Alamat
5. Save the data in multiple formats with complete hierarchical relationships

### Concurrent Four-Level Crawler (NEW)

The concurrent version provides faster data extraction with parallel processing:

```bash
python3 concurrent_four_level_crawler.py
```

**Key Features:**
- **Concurrent Processing**: Uses asyncio for parallel HTTP requests
- **Single CSV Output**: All data consolidated in one CSV file with hierarchical structure
- **Thread-Safe**: Proper synchronization for concurrent data collection
- **Rate Limiting**: Configurable concurrent request limits (10 for test, 20 for full mode)
- **Performance Optimized**: Significantly faster than sequential processing

**Two modes available:**
1. **Test Mode**: Limited concurrent extraction (1 province, 2 kabupaten, 2 kecamatan, 3 lembaga each)
2. **Full Mode**: Complete concurrent extraction (all provinces, all hierarchical levels)

**Output Format:**
- **Single CSV**: `test_concurrent_four_level_data.csv` or `concurrent_four_level_data.csv`
- **JSON**: Complete data with statistics and timing information
- **Hierarchical Structure**: Each row contains full province → kabupaten → kecamatan → lembaga hierarchy

### Structure Analysis

To analyze the website structure:

```bash
python3 analyze_structure.py
python3 analyze_province_page.py
```

## Output Files

The extended crawler generates multiple output files:

### Extended Crawler Output
- **extended_data_provinces.csv**: All 37 provinces with their links
- **extended_data_kabupaten_kota.csv**: All 411+ Kabupaten/Kota with province relationships
- **extended_data.json**: Complete hierarchical data in JSON format

### Three-Level Crawler Output
- **three_level_data_provinces.csv**: All provinces with their details
- **three_level_data_kabupaten_kota.csv**: All Kabupaten/Kota with province relationships
- **three_level_data_kecamatan.csv**: All Kecamatan with Kabupaten/Kota and province relationships
- **three_level_data.json**: Complete three-level hierarchical data in JSON format

### Test Mode Output (Three-Level)
- **test_three_level_data_provinces.csv**
- **test_three_level_data_kabupaten_kota.csv**
- **test_three_level_data_kecamatan.csv**
- **test_three_level_data.json**

### Four-Level Crawler Output (NEW)
- **four_level_data_provinces.csv** - All provinces with their details
- **four_level_data_kabupaten_kota.csv** - All Kabupaten/Kota with province relationships
- **four_level_data_kecamatan.csv** - All Kecamatan with Kabupaten/Kota and province relationships
- **four_level_data_lembaga.csv** - All Lembaga with Nama Lembaga, Alamat, and complete hierarchical relationships
- **four_level_data.json** - Complete four-level hierarchical data in JSON format

### Test Mode Output (Four-Level)
- **test_four_level_data_provinces.csv**
- **test_four_level_data_kabupaten_kota.csv**
- **test_four_level_data_kecamatan.csv**
- **test_four_level_data_lembaga.csv**
- **test_four_level_data.json**

### Concurrent Four-Level Crawler Output (NEW)
- **concurrent_four_level_data.csv** - Single CSV with all hierarchical data
- **concurrent_four_level_data.json** - Complete dataset with performance statistics

### Concurrent Test Mode Output
- **test_concurrent_four_level_data.csv** - Single CSV with limited test data
- **test_concurrent_four_level_data.json** - Test dataset with timing information

### Basic Crawler Output
- **provinces.csv**: Province data with additional metadata
- **provinces.json**: Province data in JSON format

### CSV File Structure

#### Provinces CSV:
- `no`: Sequential number
- `name`: Province name
- `href`: Relative URL path
- `full_url`: Complete URL

#### Kabupaten/Kota CSV:
- `no`: Sequential number
- `name`: Kabupaten/Kota name
- `href`: Relative URL path
- `full_url`: Complete URL
- `province`: Parent province name

## Sample Output

### Extended Crawler Summary
```
CRAWLING SUMMARY
Total Provinces: 37
Total Kabupaten/Kota: 411

Sample Kabupaten/Kota data:
- Kabupaten Aceh Barat Daya (Aceh) | data-lembaga-kotakab.php?p=11&kk=11.12
- Kabupaten Aceh Besar (Aceh) | data-lembaga-kotakab.php?p=11&kk=11.06
- Kabupaten Aceh Selatan (Aceh) | data-lembaga-kotakab.php?p=11&kk=11.01
```

### Sample CSV Data
```csv
no,name,href,full_url,province
1,Kabupaten Aceh Barat Daya,data-lembaga-kotakab.php?p=11&kk=11.12,https://si-pena.com/ppa/data-referensi/data-lembaga-kotakab.php?p=11&kk=11.12,Aceh
2,Kabupaten Aceh Besar,data-lembaga-kotakab.php?p=11&kk=11.06,https://si-pena.com/ppa/data-referensi/data-lembaga-kotakab.php?p=11&kk=11.06,Aceh
```

## Complete List of Extracted Data

### All 37 Indonesian Provinces
Aceh, Bali, Banten, Bengkulu, DI Yogyakarta, DKI Jakarta, Gorontalo, Jambi, Jawa Barat, Jawa Tengah, Jawa Timur, Kalimantan Barat, Kalimantan Selatan, Kalimantan Tengah, Kalimantan Timur, Kalimantan Utara, Kepulauan Bangka Belitung, Kepulauan Riau, Lampung, Maluku, Maluku Utara, Nusa Tenggara Barat, Nusa Tenggara Timur, Papua, Papua Barat, Papua Barat Daya, Papua Selatan, Papua Tengah, Riau, Sulawesi Barat, Sulawesi Selatan, Sulawesi Tengah, Sulawesi Tenggara, Sulawesi Utara, Sumatera Barat, Sumatera Selatan, Sumatera Utara

### Kabupaten/Kota Distribution
- **Total**: 411+ Kabupaten/Kota across all provinces
- **Largest**: Sulawesi Selatan (24 Kabupaten/Kota)
- **Examples**: Sumatera Utara (23), Sumatera Barat (19), Sumatera Selatan (17)

## Technical Details

### Architecture
- **ExtendedProvinceCrawler Class**: Main crawler with session management
- **Two-phase crawling**: First provinces, then their Kabupaten/Kota
- **Rate limiting**: 1-second delay between requests
- **Error handling**: Graceful failure recovery
- **Data validation**: Ensures data integrity

### URL Structure
- **Base URL**: `https://si-pena.com/ppa/data-referensi/`
- **Province pages**: `data-lembaga-provinsi.php?p={province_id}`
- **Kabupaten/Kota pages**: `data-lembaga-kotakab.php?p={province_id}&kk={regency_id}`

### Data Extraction Method
1. Parse main page for province links
2. Visit each province page
3. Extract Kabupaten/Kota table data
4. Build hierarchical relationships
5. Export to multiple formats

## Error Handling

- **Network errors**: Automatic retry with exponential backoff
- **Parsing errors**: Graceful skipping with logging
- **Missing data**: Validation and error reporting
- **Rate limiting**: Respectful crawling with delays

## Requirements

- Python 3.6+
- requests
- beautifulsoup4
- aiohttp (for concurrent crawler)
- Standard library modules (csv, json, time, urllib, asyncio, threading)

## Files in This Project

- `province_crawler.py` - Basic province data extractor
- `extended_crawler.py` - Two-level crawler (provinces + Kabupaten/Kota)
- `three_level_crawler.py` - Three-level crawler (provinces + Kabupaten/Kota + Kecamatan)
- `four_level_crawler.py` - Four-level crawler (provinces + Kabupaten/Kota + Kecamatan + Lembaga)
- `concurrent_four_level_crawler.py` - Concurrent four-level crawler with parallel processing
- `analyze_structure.py` - HTML structure analysis tool
- `analyze_province_page.py` - Province page structure analyzer
- `analyze_kabupaten_page.py` - Kabupaten/Kota page structure analyzer
- `analyze_kecamatan_page.py` - Kecamatan page structure analyzer
- `requirements.txt` - Python dependencies
- `README.md` - This documentation

## License

This project is for educational and research purposes. Please respect the website's terms of service and implement appropriate rate limiting when using this crawler.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.