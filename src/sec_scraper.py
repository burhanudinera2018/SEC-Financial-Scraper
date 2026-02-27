"""
SEC EDGAR Scraper untuk mengambil laporan 10-K
Menggunakan pendekatan manual sesuai tugas (tanpa API berbayar)
"""
import requests
from bs4 import BeautifulSoup
import time
import os
import json
from typing import Dict, List, Optional
import re

class SECScraper:
    def __init__(self):
        self.base_url = "https://www.sec.gov"
        self.headers = {
            'User-Agent': 'Burhanudin Badiuzaman studyburhanudin@gmail.com',  # Ganti dengan email Anda
            'Accept-Encoding': 'gzip, deflate',
            'Host': 'www.sec.gov'
        }
        self.companies = {
            'AAPL': 'Apple Inc.',
            'MSFT': 'Microsoft Corporation',
            'TSLA': 'Tesla, Inc.'
        }
        
    def get_cik(self, ticker: str) -> str:
        """Convert ticker to CIK number"""
        # CIK untuk perusahaan yang umum
        cik_map = {
            'AAPL': '0000320193',
            'MSFT': '0000789019',
            'TSLA': '0001318605'
        }
        return cik_map.get(ticker.upper())
    
    def get_filing_urls(self, ticker: str, years: List[str]) -> List[Dict]:
        """
        Mendapatkan URL laporan 10-K untuk tahun tertentu
        """
        cik = self.get_cik(ticker)
        if not cik:
            return []
        
        # Format CIK untuk URL (tanpa leading zeros)
        cik_clean = cik.lstrip('0')
        
        # URL pencarian filings
        search_url = f"{self.base_url}/cgi-bin/browse-edgar"
        params = {
            'action': 'getcompany',
            'CIK': cik,
            'type': '10-K',
            'dateb': '',
            'owner': 'exclude',
            'count': '100'
        }
        
        try:
            response = requests.get(search_url, params=params, headers=self.headers)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            filings = []
            # Cari tabel dokumen
            table = soup.find('table', {'class': 'tableFile2'})
            if table:
                rows = table.find_all('tr')[1:]  # Skip header
                for row in rows:
                    cols = row.find_all('td')
                    if len(cols) >= 4:
                        filing_date = cols[3].text.strip()
                        year = filing_date.split('-')[0]
                        
                        # Filter berdasarkan tahun yang diinginkan
                        if year in years:
                            # Cari link ke dokumen
                            link = cols[1].find('a')
                            if link:
                                filing_url = self.base_url + link.get('href')
                                filings.append({
                                    'ticker': ticker,
                                    'company': self.companies[ticker],
                                    'year': year,
                                    'filing_date': filing_date,
                                    'filing_url': filing_url,
                                    'status': 'found'
                                })
            
            time.sleep(0.1)  # Rate limiting untuk SEC
            return filings
            
        except Exception as e:
            print(f"Error getting filings for {ticker}: {e}")
            return []
    
    def download_filing_html(self, filing_url: str, output_dir: str) -> Optional[str]:
        """
        Download konten HTML dari filing
        """
        try:
            response = requests.get(filing_url, headers=self.headers)
            if response.status_code == 200:
                # Parse URL untuk mendapatkan nama file
                filename = filing_url.split('/')[-1].replace('.htm', '.html')
                filepath = os.path.join(output_dir, filename)
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(response.text)
                
                time.sleep(0.1)  # Rate limiting
                return filepath
            return None
        except Exception as e:
            print(f"Error downloading filing: {e}")
            return None
    
    def scrape_all(self, years: List[str] = ['2023', '2022', '2021']):
        """
        Scrape semua perusahaan untuk tahun yang ditentukan
        """
        results = []
        
        # Buat direktori untuk raw data
        os.makedirs('data/raw', exist_ok=True)
        
        for ticker in self.companies.keys():
            print(f"\n🔍 Scraping {ticker} - {self.companies[ticker]}")
            
            # Dapatkan URL filing
            filings = self.get_filing_urls(ticker, years)
            
            for filing in filings:
                print(f"  📥 Downloading {filing['year']} 10-K...")
                
                # Download HTML
                html_path = self.download_filing_html(
                    filing['filing_url'], 
                    'data/raw'
                )
                
                if html_path:
                    filing['html_path'] = html_path
                    filing['status'] = 'downloaded'
                else:
                    filing['status'] = 'failed'
                
                results.append(filing)
            
            # Delay antar perusahaan
            time.sleep(1)
        
        # Simpan metadata
        with open('data/raw/filing_metadata.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        return results