"""
Honey-Things: Real-Time Threat Intelligence Dashboard
IEEE National Expo Project - Phase 3

This Streamlit dashboard provides advanced visualizations of honeypot data:
- Live Attack Feed (scrolling table)
- Password Complexity Heatmap
- Attacker Origin Distribution (geographic simulation)
- Attack Timeline and Statistics
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
from pathlib import Path
import re

# Import configuration
from config.settings import (
    DASHBOARD_TITLE,
    DASHBOARD_SUBTITLE,
    REFRESH_INTERVAL,
    LIVE_FEED_ROWS,
    HEATMAP_TOP_N,
    ATTACKER_COUNTRIES
)

# Page configuration
st.set_page_config(
    page_title="Honey-Things Dashboard",
    page_icon="🍯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for IEEE-level styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #FF4B4B;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #1e3a8a 0%, #7c3aed 100%);
        border-radius: 10px;
        margin-bottom: 1rem;
        color: white;
    }
    .sub-header {
        font-size: 1.2rem;
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .alert-box {
        background: #FEE;
        border-left: 4px solid #F33;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 5px;
    }
    div[data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Constants
LOG_FILE = Path(__file__).parent / "data" / "attack_log.csv"


@st.cache_data(ttl=REFRESH_INTERVAL)
def load_attack_data():
    """
    Load attack data from CSV log file.
    
    Returns:
        pd.DataFrame: Attack data with processed columns
    """
    try:
        if not LOG_FILE.exists():
            return pd.DataFrame(columns=['timestamp', 'ip_address', 'port', 'command', 'password_attempted'])
        
        df = pd.read_csv(LOG_FILE)
        
        # Convert timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Extract country from IP (simulated)
        df['country'] = df['ip_address'].apply(extract_country_from_ip)
        
        return df
    
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()


def extract_country_from_ip(ip):
    """
    Extract country code from simulated IP address.
    
    Args:
        ip (str): IP address
        
    Returns:
        str: Country code or 'Unknown'
    """
    # Extract first octet
    try:
        first_octet = int(ip.split('.')[0])
        
        # Map IP ranges to countries (based on our simulation)
        ip_country_map = {
            202: "CN", 218: "CN",
            109: "RU", 91: "RU",
            192: "US", 172: "US",
            177: "BR", 189: "BR",
            103: "IN", 117: "IN",
            113: "VN", 116: "VN",
            121: "KR", 175: "KR",
            87: "DE", 92: "DE",
            90: "FR", 88: "FR",
            81: "GB", 86: "GB"
        }
        
        return ip_country_map.get(first_octet, "Unknown")
    
    except:
        return "Unknown"


def create_live_feed(df):
    """
    Create a live attack feed table.
    
    Args:
        df (pd.DataFrame): Attack data
    """
    st.subheader("🔴 Live Attack Feed")
    
    if df.empty:
        st.info("No attacks recorded yet. Start the attacker simulation.")
        return
    
    # Get recent attacks
    recent = df.tail(LIVE_FEED_ROWS).sort_values('timestamp', ascending=False)
    
    # Format display
    display_df = recent[['timestamp', 'ip_address', 'country', 'password_attempted']].copy()
    display_df['timestamp'] = display_df['timestamp'].dt.strftime('%H:%M:%S')
    display_df.columns = ['Time', 'IP Address', 'Origin', 'Password Tried']
    
    # Display with color coding
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=400
    )


def create_password_heatmap(df):
    """
    Create a password complexity heatmap.
    
    Args:
        df (pd.DataFrame): Attack data
    """
    st.subheader("🔥 Password Complexity Heatmap")
    
    if df.empty or df['password_attempted'].isna().all():
        st.info("No password data available yet.")
        return
    
    # Count password attempts
    password_counts = df[df['password_attempted'] != 'N/A']['password_attempted'].value_counts().head(HEATMAP_TOP_N)
    
    if password_counts.empty:
        st.info("No passwords recorded yet.")
        return
    
    # Create horizontal bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=password_counts.index[::-1],
        x=password_counts.values[::-1],
        orientation='h',
        marker=dict(
            color=password_counts.values[::-1],
            colorscale='Reds',
            showscale=True,
            colorbar=dict(title="Attempts")
        ),
        text=password_counts.values[::-1],
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Attempts: %{x}<extra></extra>'
    ))
    
    fig.update_layout(
        title="Top 20 Most Common Passwords Attempted",
        xaxis_title="Number of Attempts",
        yaxis_title="Password",
        height=500,
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12)
    )
    
    st.plotly_chart(fig, use_container_width=True)


def create_country_distribution(df):
    """
    Create attacker origin distribution chart.
    
    Args:
        df (pd.DataFrame): Attack data
    """
    st.subheader("🌍 Attacker Origin Distribution")
    
    if df.empty:
        st.info("No geographic data available yet.")
        return
    
    # Count attacks by country
    country_counts = df['country'].value_counts()
    
    # Map to full country names
    country_data = []
    for code, count in country_counts.items():
        if code in ATTACKER_COUNTRIES:
            country_data.append({
                'Country': ATTACKER_COUNTRIES[code]['name'],
                'Code': code,
                'Attacks': count
            })
    
    if not country_data:
        st.info("No country data available.")
        return
    
    country_df = pd.DataFrame(country_data)
    
    # Create pie chart
    fig = px.pie(
        country_df,
        values='Attacks',
        names='Country',
        title='Attack Distribution by Country',
        hole=0.4,
        color_discrete_sequence=px.colors.sequential.RdBu
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Attacks: %{value}<br>Percentage: %{percent}<extra></extra>'
    )
    
    fig.update_layout(
        height=450,
        showlegend=True,
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12)
    )
    
    st.plotly_chart(fig, use_container_width=True)


def create_attack_timeline(df):
    """
    Create attack timeline chart.
    
    Args:
        df (pd.DataFrame): Attack data
    """
    st.subheader("📈 Attack Timeline")
    
    if df.empty:
        st.info("No timeline data available yet.")
        return
    
    # Group by minute
    df['minute'] = df['timestamp'].dt.floor('T')
    timeline = df.groupby('minute').size().reset_index(name='attacks')
    
    # Create line chart
    fig = px.line(
        timeline,
        x='minute',
        y='attacks',
        title='Attacks per Minute',
        markers=True,
        line_shape='spline'
    )
    
    fig.update_traces(
        line_color='#FF4B4B',
        marker=dict(size=8, color='#FF4B4B')
    )
    
    fig.update_layout(
        xaxis_title="Time",
        yaxis_title="Number of Attacks",
        height=350,
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=True, gridcolor='lightgray'),
        yaxis=dict(showgrid=True, gridcolor='lightgray')
    )
    
    st.plotly_chart(fig, use_container_width=True)


def main():
    """
    Main dashboard application.
    """
    # Header
    st.markdown(f'<div class="main-header">{DASHBOARD_TITLE}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">{DASHBOARD_SUBTITLE}</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Dashboard Controls")
        
        # Auto-refresh toggle
        auto_refresh = st.checkbox("Auto-refresh", value=True)
        
        if auto_refresh:
            refresh_rate = st.slider(
                "Refresh Rate (seconds)",
                min_value=1,
                max_value=10,
                value=REFRESH_INTERVAL
            )
        
        st.divider()
        
        # Information
        st.header("📊 System Info")
        st.info("""
        **Honeypot Status:** Active  
        **Port:** 9999  
        **Device:** SMART-CAM-X200  
        **Log File:** attack_log.csv
        """)
        
        st.divider()
        
        # Clear log button
        if st.button("🗑️ Clear Attack Log", type="secondary"):
            if LOG_FILE.exists():
                LOG_FILE.unlink()
                st.success("Attack log cleared!")
                time.sleep(1)
                st.rerun()
        
        st.divider()
        
        st.caption("IEEE National Expo 2025")
        st.caption("Honey-Things Project")
    
    # Load data
    df = load_attack_data()
    
    # Statistics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🎯 Total Attacks",
            value=len(df),
            delta=f"+{len(df.tail(10))}" if len(df) > 10 else None
        )
    
    with col2:
        unique_ips = df['ip_address'].nunique() if not df.empty else 0
        st.metric(
            label="🌐 Unique IPs",
            value=unique_ips
        )
    
    with col3:
        unique_passwords = df[df['password_attempted'] != 'N/A']['password_attempted'].nunique() if not df.empty else 0
        st.metric(
            label="🔑 Passwords Tried",
            value=unique_passwords
        )
    
    with col4:
        countries = df['country'].nunique() if not df.empty else 0
        st.metric(
            label="🗺️ Countries",
            value=countries
        )
    
    st.divider()
    
    # Main content - 2 columns
    col_left, col_right = st.columns([1, 1])
    
    with col_left:
        create_live_feed(df)
        st.divider()
        create_attack_timeline(df)
    
    with col_right:
        create_password_heatmap(df)
        st.divider()
        create_country_distribution(df)
    
    # Auto-refresh
    if auto_refresh:
        time.sleep(refresh_rate)
        st.rerun()


if __name__ == "__main__":
    main()
