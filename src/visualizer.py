"""
Visualisasi data keuangan dengan Plotly
"""
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

class FinancialVisualizer:
    def __init__(self, df):
        self.df = df
    
    def create_revenue_chart(self):
        """Chart pendapatan per perusahaan"""
        fig = px.line(
            self.df, 
            x='year', 
            y='revenue', 
            color='ticker',
            title='📈 Tren Pendapatan (Revenue)',
            markers=True,
            labels={'year': 'Tahun', 'revenue': 'Pendapatan (USD)', 'ticker': 'Perusahaan'}
        )
        fig.update_layout(height=500)
        return fig
    
    def create_net_income_chart(self):
        """Chart laba bersih"""
        fig = px.bar(
            self.df,
            x='year',
            y='net_income',
            color='ticker',
            barmode='group',
            title='💰 Laba Bersih (Net Income)',
            labels={'year': 'Tahun', 'net_income': 'Laba Bersih (USD)', 'ticker': 'Perusahaan'}
        )
        fig.update_layout(height=500)
        return fig
    
    def create_profit_margin_chart(self):
        """Chart profit margin"""
        fig = px.line(
            self.df,
            x='year',
            y='profit_margin',
            color='ticker',
            title='📊 Profit Margin (%)',
            markers=True,
            labels={'year': 'Tahun', 'profit_margin': 'Profit Margin (%)', 'ticker': 'Perusahaan'}
        )
        fig.update_layout(height=500)
        return fig
    
    def create_growth_chart(self):
        """Chart pertumbuhan"""
        fig = px.bar(
            self.df,
            x='year',
            y='revenue_growth',
            color='ticker',
            barmode='group',
            title='📈 Pertumbuhan Pendapatan YoY (%)',
            labels={'year': 'Tahun', 'revenue_growth': 'Growth (%)', 'ticker': 'Perusahaan'}
        )
        fig.update_layout(height=500)
        return fig
    
    def create_comparison_table(self):
        """Tabel perbandingan"""
        # Pivot data untuk tampilan lebih baik
        pivot_revenue = self.df.pivot(index='ticker', columns='year', values='revenue')
        pivot_income = self.df.pivot(index='ticker', columns='year', values='net_income')
        pivot_margin = self.df.pivot(index='ticker', columns='year', values='profit_margin')
        
        return pivot_revenue, pivot_income, pivot_margin