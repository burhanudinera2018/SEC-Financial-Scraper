"""
Main Streamlit App untuk SEC Financial Scraper & Analyzer
Run with: streamlit run src/app.py --server.port 8504
"""
import streamlit as st
import sys
import os
import pandas as pd
import json
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.sec_scraper import SECScraper
from src.financial_extractor import FinancialExtractor
from src.data_processor import DataProcessor
from src.visualizer import FinancialVisualizer

# Page config
st.set_page_config(
    page_title="SEC Financial Scraper",
    page_icon="📊",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A8A;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2563EB;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
    }
    .info-box {
        background-color: #EFF6FF;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #3B82F6;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
if 'df' not in st.session_state:
    st.session_state.df = None

# Header
st.markdown('<p class="main-header">📊 SEC Financial Data Scraper & Analyzer</p>', unsafe_allow_html=True)
st.markdown("Ekstrak data keuangan dari laporan 10-K Microsoft, Tesla, dan Apple")

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/sec.png", width=80)
    st.markdown("## 🛠️ Control Panel")
    
    # Mode selection
    mode = st.radio(
        "Pilih Mode",
        ["🆕 Scrape New Data", "📂 Load Existing Data"]
    )
    
    if mode == "🆕 Scrape New Data":
        st.markdown("---")
        st.markdown("### Scrape Settings")
        
        years = st.multiselect(
            "Pilih Tahun",
            ['2023', '2022', '2021', '2020'],
            default=['2023', '2022', '2021']
        )
        
        if st.button("🚀 Start Scraping", type="primary", use_container_width=True):
            with st.spinner("Scraping data from SEC EDGAR..."):
                # Scrape data
                scraper = SECScraper()
                filings = scraper.scrape_all(years)
                
                # Extract financials
                extractor = FinancialExtractor()
                extracted = extractor.extract_all()
                
                # Process data
                processor = DataProcessor()
                df = processor.load_data()
                df = processor.clean_data()
                df = processor.calculate_ratios()
                
                # Save
                processor.save_to_csv()
                processor.save_to_json()
                
                st.session_state.df = df
                st.session_state.data_loaded = True
                
                st.success(f"✅ Successfully scraped {len(filings)} filings!")
    
    else:
        st.markdown("---")
        st.markdown("### Load Data")
        
        # Check if data exists
        if os.path.exists('data/processed/financial_data.csv'):
            if st.button("📂 Load Data", use_container_width=True):
                processor = DataProcessor()
                processor.load_data()
                processor.clean_data()
                processor.calculate_ratios()
                
                st.session_state.df = processor.df
                st.session_state.data_loaded = True
                
                st.success("✅ Data loaded successfully!")
        else:
            st.warning("No processed data found. Please scrape first.")

# Main content
if st.session_state.data_loaded and st.session_state.df is not None:
    df = st.session_state.df
    visualizer = FinancialVisualizer(df)
    
    # Company filters
    col1, col2 = st.columns(2)
    with col1:
        selected_companies = st.multiselect(
            "Filter Perusahaan",
            df['ticker'].unique(),
            default=df['ticker'].unique()
        )
    with col2:
        selected_years = st.multiselect(
            "Filter Tahun",
            sorted(df['year'].unique()),
            default=sorted(df['year'].unique())
        )
    
    # Filter data
    filtered_df = df[
        (df['ticker'].isin(selected_companies)) &
        (df['year'].isin(selected_years))
    ]
    
    # Metrics
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Companies",
            filtered_df['ticker'].nunique()
        )
    with col2:
        st.metric(
            "Years Covered",
            f"{filtered_df['year'].min()} - {filtered_df['year'].max()}"
        )
    with col3:
        st.metric(
            "Total Revenue (Latest)",
            f"${filtered_df[filtered_df['year'] == filtered_df['year'].max()]['revenue'].sum()/1e9:.1f}B"
        )
    with col4:
        avg_margin = filtered_df['profit_margin'].mean()
        st.metric(
            "Avg Profit Margin",
            f"{avg_margin:.1f}%"
        )
    
    # Charts
    st.markdown("---")
    st.markdown('<p class="sub-header">📈 Financial Analysis</p>', unsafe_allow_html=True)
    
    tab1, tab2, tab3, tab4 = st.tabs(["Revenue", "Net Income", "Profit Margin", "Growth"])
    
    with tab1:
        st.plotly_chart(visualizer.create_revenue_chart(), use_container_width=True)
    
    with tab2:
        st.plotly_chart(visualizer.create_net_income_chart(), use_container_width=True)
    
    with tab3:
        st.plotly_chart(visualizer.create_profit_margin_chart(), use_container_width=True)
    
    with tab4:
        st.plotly_chart(visualizer.create_growth_chart(), use_container_width=True)
    
    # Data Table
    st.markdown("---")
    st.markdown('<p class="sub-header">📋 Raw Data</p>', unsafe_allow_html=True)
    
    display_cols = ['ticker', 'year', 'revenue', 'net_income', 'profit_margin', 'revenue_growth']
    st.dataframe(
        filtered_df[display_cols].round(2),
        use_container_width=True,
        hide_index=True
    )
    
    # Export options
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            "📥 Download CSV",
            csv,
            "financial_data.csv",
            "text/csv"
        )
    
    with col2:
        # Format JSON untuk chatbot
        chatbot_json = []
        for ticker in filtered_df['ticker'].unique():
            company_data = filtered_df[filtered_df['ticker'] == ticker]
            chatbot_json.append({
                'ticker': ticker,
                'company': company_data.iloc[0]['company'],
                'financials': {
                    'revenue': dict(zip(company_data['year'], company_data['revenue'])),
                    'net_income': dict(zip(company_data['year'], company_data['net_income'])),
                    'profit_margin': dict(zip(company_data['year'], company_data['profit_margin']))
                }
            })
        
        st.download_button(
            "🤖 Download JSON (Chatbot Ready)",
            json.dumps(chatbot_json, indent=2),
            "chatbot_data.json",
            "application/json"
        )
    
    with col3:
        if st.button("📸 Screenshot Dashboard", use_container_width=True):
            st.balloons()
            st.info("Screenshot siap diambil!")

else:
    # Welcome screen
    st.markdown("""
    <div class="info-box">
        <h3>🚀 Welcome to SEC Financial Data Scraper!</h3>
        <p>Aplikasi ini akan membantu Anda:</p>
        <ul>
            <li>✅ Scrape laporan 10-K dari SEC EDGAR</li>
            <li>✅ Ekstrak data keuangan kunci (Revenue, Net Income, dll)</li>
            <li>✅ Simpan dalam format CSV/JSON untuk analisis</li>
            <li>✅ Visualisasikan tren keuangan</li>
            <li>✅ Siapkan data untuk chatbot (Tugas 2)</li>
        </ul>
        <p><strong>Companies:</strong> Apple (AAPL), Microsoft (MSFT), Tesla (TSLA)</p>
        <p><strong>Years:</strong> 2021-2023</p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("© 2024 SEC Financial Scraper | Untuk kebutuhan tugas BCG GenAI Consulting")