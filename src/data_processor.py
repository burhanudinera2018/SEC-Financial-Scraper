"""
Data processor untuk membersihkan dan menyiapkan data
"""
import pandas as pd
import json
import os
from typing import Dict, List

class DataProcessor:
    def __init__(self, extracted_data_path: str = 'data/processed/extracted_data.json'):
        self.data_path = extracted_data_path
        self.df = None
        
    def load_data(self) -> pd.DataFrame:
        """Load data dari JSON ke DataFrame"""
        with open(self.data_path, 'r') as f:
            data = json.load(f)
        
        self.df = pd.DataFrame(data)
        
        # Konversi tipe data
        numeric_cols = ['revenue', 'net_income', 'total_assets', 'total_liabilities',
                       'cash_and_equivalents', 'operating_income', 'gross_profit']
        
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        
        return self.df
    
    def clean_data(self) -> pd.DataFrame:
        """Bersihkan data"""
        if self.df is None:
            self.load_data()
        
        # Drop rows dengan semua nilai NaN
        self.df = self.df.dropna(how='all')
        
        # Fill NaN dengan 0 untuk kolom numerik
        numeric_cols = self.df.select_dtypes(include=['float64', 'int64']).columns
        self.df[numeric_cols] = self.df[numeric_cols].fillna(0)
        
        return self.df
    
    def calculate_ratios(self) -> pd.DataFrame:
        """Hitung rasio keuangan"""
        if self.df is None:
            self.clean_data()
        
        # Profit Margin
        self.df['profit_margin'] = (self.df['net_income'] / self.df['revenue'] * 100).round(2)
        
        # Asset Turnover (jika ada data assets)
        if 'total_assets' in self.df.columns:
            self.df['asset_turnover'] = (self.df['revenue'] / self.df['total_assets']).round(2)
        
        # Debt to Equity (jika ada)
        if 'total_liabilities' in self.df.columns and 'total_assets' in self.df.columns:
            equity = self.df['total_assets'] - self.df['total_liabilities']
            self.df['debt_to_equity'] = (self.df['total_liabilities'] / equity).round(2)
        
        # Revenue Growth
        self.df = self.df.sort_values(['ticker', 'year'])
        self.df['revenue_growth'] = self.df.groupby('ticker')['revenue'].pct_change() * 100
        self.df['revenue_growth'] = self.df['revenue_growth'].round(2)
        
        return self.df
    
    def save_to_csv(self, output_path: str = 'data/processed/financial_data.csv'):
        """Simpan ke CSV"""
        if self.df is None:
            self.calculate_ratios()
        
        self.df.to_csv(output_path, index=False)
        print(f"✅ Data saved to {output_path}")
    
    def save_to_json(self, output_path: str = 'data/processed/financial_data.json'):
        """Simpan ke JSON (format untuk chatbot)"""
        if self.df is None:
            self.calculate_ratios()
        
        # Konversi ke format yang mudah dibaca chatbot
        result = []
        for ticker in self.df['ticker'].unique():
            company_data = self.df[self.df['ticker'] == ticker].sort_values('year')
            
            company_info = {
                'ticker': ticker,
                'company': company_data.iloc[0]['company'],
                'years': company_data['year'].tolist(),
                'financials': {}
            }
            
            # Kolom yang ingin disertakan
            financial_cols = ['revenue', 'net_income', 'profit_margin', 'revenue_growth']
            
            for col in financial_cols:
                if col in company_data.columns:
                    company_info['financials'][col] = dict(zip(
                        company_data['year'], 
                        company_data[col].tolist()
                    ))
            
            result.append(company_info)
        
        with open(output_path, 'w') as f:
            json.dump(result, f, indent=2)
        
        print(f"✅ Data saved to {output_path}")
    
    def get_summary(self) -> Dict:
        """Dapatkan ringkasan data"""
        if self.df is None:
            self.calculate_ratios()
        
        summary = {
            'total_companies': self.df['ticker'].nunique(),
            'years_covered': sorted(self.df['year'].unique()),
            'total_records': len(self.df),
            'metrics_available': list(self.df.select_dtypes(include=['float64']).columns),
            'data_quality': {
                col: self.df[col].notna().sum() / len(self.df) * 100
                for col in self.df.columns if col not in ['ticker', 'company', 'year', 'filing_date']
            }
        }
        
        return summary