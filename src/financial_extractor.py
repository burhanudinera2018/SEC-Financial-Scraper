"""
Ekstraktor data keuangan dari laporan 10-K
Menggunakan pattern matching untuk menemukan metrik kunci
"""
from bs4 import BeautifulSoup
import re
import json
import os
from typing import Dict, List, Optional

class FinancialExtractor:
    def __init__(self):
        # Pattern untuk mencari metrik keuangan
        self.patterns = {
            'revenue': [
                r'total\s+revenues?',
                r'revenues?',
                r'sales',
                r'total\s+sales',
                r'net\s+sales'
            ],
            'net_income': [
                r'net\s+income',
                r'net\s+earnings',
                r'net\s+profit',
                r'net\s+loss',
                r'net\s+income\s+\(loss\)'
            ],
            'total_assets': [
                r'total\s+assets',
                r'assets'
            ],
            'total_liabilities': [
                r'total\s+liabilities',
                r'liabilities'
            ],
            'cash_and_equivalents': [
                r'cash\s+and\s+cash\s+equivalents',
                r'cash\s+equivalents'
            ],
            'operating_income': [
                r'operating\s+income',
                r'income\s+from\s+operations'
            ],
            'gross_profit': [
                r'gross\s+profit',
                r'gross\s+margin'
            ]
        }
        
        # Pattern untuk angka (mendukung berbagai format)
        self.number_pattern = r'\$?\s*([0-9,]+(?:\.\d+)?)\s*(million|billion|thousand)?'
    
    def extract_numbers(self, text: str) -> List[float]:
        """Ekstrak angka dari teks"""
        numbers = []
        
        # Cari pola angka dengan unit (million, billion)
        matches = re.findall(r'\$?\s*([0-9,]+(?:\.\d+)?)\s*(million|billion|thousand)?', text, re.IGNORECASE)
        
        for num_str, unit in matches:
            # Bersihkan koma
            num = float(num_str.replace(',', ''))
            
            # Konversi ke nilai absolut
            if unit and 'million' in unit.lower():
                num *= 1_000_000
            elif unit and 'billion' in unit.lower():
                num *= 1_000_000_000
            elif unit and 'thousand' in unit.lower():
                num *= 1_000
            
            numbers.append(num)
        
        return numbers
    
    def find_section(self, soup: BeautifulSoup, section_title: str) -> Optional[str]:
        """Cari section tertentu dalam dokumen"""
        # Cari berdasarkan teks header
        patterns = [
            f'.*{section_title}.*',
            f'.*{section_title.lower()}.*',
            f'.*financial.*{section_title}.*'
        ]
        
        for pattern in patterns:
            # Cari tag yang mungkin mengandung section title
            headers = soup.find_all(['h1', 'h2', 'h3', 'h4', 'strong', 'b'], 
                                   string=re.compile(pattern, re.IGNORECASE))
            
            if headers:
                # Ambil konten setelah header
                section_content = []
                next_elem = headers[0].find_next()
                
                while next_elem and next_elem.name not in ['h1', 'h2', 'h3', 'h4']:
                    if next_elem.string:
                        section_content.append(next_elem.get_text())
                    next_elem = next_elem.find_next()
                
                return ' '.join(section_content)
        
        return None
    
    def extract_metric(self, text: str, patterns: List[str]) -> Optional[float]:
        """Ekstrak metrik tertentu dari teks"""
        for pattern in patterns:
            # Cari baris yang mengandung pattern
            lines = text.split('\n')
            for line in lines:
                if re.search(pattern, line, re.IGNORECASE):
                    numbers = self.extract_numbers(line)
                    if numbers:
                        # Ambil angka pertama yang ditemukan
                        return numbers[0]
        return None
    
    def extract_from_html(self, html_path: str) -> Dict:
        """Ekstrak semua metrik dari file HTML"""
        try:
            with open(html_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            full_text = soup.get_text()
            
            results = {}
            
            # Coba cari di section Financial Statements
            financial_section = self.find_section(soup, 'financial statements') or full_text
            
            # Ekstrak setiap metrik
            for metric, patterns in self.patterns.items():
                value = self.extract_metric(financial_section, patterns)
                if value:
                    results[metric] = value
                else:
                    results[metric] = None
            
            return results
            
        except Exception as e:
            print(f"Error extracting from {html_path}: {e}")
            return {}
    
    def extract_all(self, metadata_path: str = 'data/raw/filing_metadata.json'):
        """
        Ekstrak data dari semua filing yang sudah didownload
        """
        # Load metadata
        with open(metadata_path, 'r') as f:
            filings = json.load(f)
        
        all_data = []
        
        for filing in filings:
            if filing.get('html_path') and os.path.exists(filing['html_path']):
                print(f"📊 Extracting {filing['ticker']} {filing['year']}...")
                
                financials = self.extract_from_html(filing['html_path'])
                
                all_data.append({
                    'ticker': filing['ticker'],
                    'company': filing['company'],
                    'year': filing['year'],
                    'filing_date': filing['filing_date'],
                    **financials
                })
        
        # Simpan hasil ekstraksi
        os.makedirs('data/processed', exist_ok=True)
        
        with open('data/processed/extracted_data.json', 'w') as f:
            json.dump(all_data, f, indent=2)
        
        return all_data