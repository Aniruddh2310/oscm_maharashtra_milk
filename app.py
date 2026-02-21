"""
Streamlit Dashboard — Maharashtra Milk Supply Network Analysis
Reads raw data from data_cleaned.xlsx and computes everything live.
All assumptions are adjustable via sidebar sliders.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import math

# ─── PAGE CONFIG ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Maharashtra Milk Supply Dashboard",
    page_icon="🥛",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CUSTOM CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }
    
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 1rem;
    }
    
    /* Metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }
    div[data-testid="stMetric"] label {
        color: #a0aec0 !important;
        font-size: 0.8rem !important;
        font-weight: 500 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #e2e8f0 !important;
        font-size: 1.6rem !important;
        font-weight: 700 !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
        font-size: 0.85rem !important;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f23 0%, #1a1a2e 100%);
    }
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #7c83ff !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 8px 20px;
        font-weight: 600;
    }
    
    /* Headers */
    h1 {
        background: linear-gradient(90deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700 !important;
    }
    
    /* Divider */
    hr {
        border-color: rgba(255,255,255,0.06) !important;
    }

    /* Dataframe */
    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
    }
</style>
""", unsafe_allow_html=True)

# ─── DISTRICT COORDINATES ────────────────────────────────────────────────
DISTRICT_COORDS = {
    'Pune': (18.5204, 73.8567), 'Sangli': (16.8524, 74.5815),
    'Satara': (17.6805, 74.0183), 'Solapur': (17.6599, 75.9064),
    'Kolhapur': (16.7050, 74.2433), 'Ahmednagar': (19.0948, 74.7480),
    'Nashik': (19.9975, 73.7898), 'Jalgaon': (21.0077, 75.5626),
    'Dhule': (20.9042, 74.7749), 'Nandurbar': (21.3700, 74.2394),
    'Chh. Sambhajinagar': (19.8762, 75.3433), 'Jalna': (19.8347, 75.8816),
    'Beed': (18.9891, 75.7601), 'Parbhani': (19.2610, 76.7748),
    'Hingoli': (19.7173, 77.1500), 'Nanded': (19.1383, 77.3210),
    'Dharashiv': (18.1860, 76.0400), 'Latur': (18.3968, 76.5604),
    'Thane': (19.2183, 72.9781), 'Raigad': (18.5158, 73.1822),
    'Ratnagiri': (16.9902, 73.3120), 'Sindhudurg': (16.3489, 73.7556),
    'Amravati': (20.9320, 77.7523), 'Akola': (20.7002, 77.0082),
    'Washim': (20.1120, 77.1330), 'Buldhana': (20.5293, 76.1842),
    'Yavatmal': (20.3899, 78.1307), 'Nagpur': (21.1458, 79.0882),
    'Wardha': (20.7453, 78.6022), 'Bhandara': (21.1669, 79.6508),
    'Gondia': (21.4602, 80.1920), 'Chandrapur': (19.9615, 79.2961),
    'Gadchiroli': (20.1809, 80.0000),
}

DISTRIBUTION_COLS = [
    'Total Pouch Sale', 'Total Retail Sale', 'Total Outerstate Sale',
    'Total Bi-Products', 'Total Conversion', 'Co.op to Mahanand'
]

# ─── COLOR PALETTE ────────────────────────────────────────────────────────
COLORS = {
    'surplus': '#00d2a0',
    'deficit': '#ff6b6b',
    'balanced': '#a0aec0',
    'high': '#ff4757',
    'moderate': '#ffa502',
    'low': '#2ed573',
    'primary': '#667eea',
    'secondary': '#764ba2',
    'bg_card': '#1a1a2e',
    'accent': '#7c83ff',
}

IMBALANCE_COLORS = {
    'High Surplus': '#00d2a0',
    'Moderate Surplus': '#00b894',
    'Balanced / Low Imbalance': '#636e72',
    'Moderate Deficit': '#fdcb6e',
    'High Deficit': '#ff6b6b',
}

RISK_COLORS = {
    'High Risk': '#ff4757',
    'Moderate Risk': '#ffa502',
    'Low Risk': '#2ed573',
}

PLOTLY_TEMPLATE = "plotly_dark"


# ═══════════════════════════════════════════════════════════════════════════
# DATA LOADING & COMPUTATION
# ═══════════════════════════════════════════════════════════════════════════

@st.cache_data
def load_raw_data():
    """Load and prepare raw data from cleaned Excel."""
    df = pd.read_excel('data_cleaned.xlsx')
    districts = df[df['Row_Type'] == 'District'].copy()
    districts.reset_index(drop=True, inplace=True)
    districts['Distribution'] = districts[DISTRIBUTION_COLS].sum(axis=1).round(2)
    districts.rename(columns={'Total Procurement': 'Procurement'}, inplace=True)
    districts['Latitude'] = districts['District'].map(lambda d: DISTRICT_COORDS.get(d, (None, None))[0])
    districts['Longitude'] = districts['District'].map(lambda d: DISTRICT_COORDS.get(d, (None, None))[1])
    return districts


def compute_part_a(df):
    """Part A: Demand-Supply Gap Analysis."""
    df = df.copy()
    df['Net'] = (df['Procurement'] - df['Distribution']).round(2)
    df['Status'] = df['Net'].apply(lambda x: 'Surplus' if x > 0 else ('Deficit' if x < 0 else 'Balanced'))
    df['Imbalance_%'] = np.where(
        df['Distribution'] == 0,
        np.where(df['Procurement'] == 0, 0, 100),
        (df['Net'].abs() / df['Distribution'] * 100).round(2)
    )
    conditions = [
        (df['Net'] > 0) & (df['Imbalance_%'] > 20),
        (df['Net'] > 0) & (df['Imbalance_%'].between(5, 20, inclusive='both')),
        (df['Net'] < 0) & (df['Imbalance_%'].between(5, 20, inclusive='both')),
        (df['Net'] < 0) & (df['Imbalance_%'] > 20),
    ]
    choices = ['High Surplus', 'Moderate Surplus', 'Moderate Deficit', 'High Deficit']
    df['Imbalance_Category'] = np.select(conditions, choices, default='Balanced / Low Imbalance')
    return df


def compute_part_b(df, cushion_factor, growth_rate, bottleneck_threshold):
    """Part B: Capacity Planning."""
    df = df.copy()
    df['Effective_Capacity'] = (df['Procurement'] * cushion_factor).round(2)
    df['Capacity_Utilization_%'] = np.where(
        df['Effective_Capacity'] == 0, 0,
        (df['Procurement'] / df['Effective_Capacity'] * 100).round(2)
    )
    df['Capacity_Cushion_%'] = (100 - df['Capacity_Utilization_%']).round(2)
    df['Bottleneck_Flag'] = np.where(df['Capacity_Utilization_%'] >= bottleneck_threshold, 'Yes', 'No')

    conditions = [
        (df['Imbalance_Category'] == 'High Surplus') & (df['Capacity_Utilization_%'] >= 90),
        (df['Capacity_Utilization_%'] >= 85) | (df['Imbalance_Category'] == 'High Deficit'),
    ]
    df['Operational_Risk'] = np.select(conditions, ['High Risk', 'Moderate Risk'], default='Low Risk')

    df['Future_Distribution'] = (df['Distribution'] * (1 + growth_rate)).round(2)
    df['Required_Capacity_Future'] = (df['Future_Distribution'] * cushion_factor).round(2)
    df['Additional_Capacity_Required'] = (df['Required_Capacity_Future'] - df['Effective_Capacity']).clip(lower=0).round(2)
    return df


def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    return round(R * 2 * math.asin(math.sqrt(a)), 2)


def compute_part_c(df):
    """Part C: Location Analysis — COG."""
    df = df.copy()
    valid = df.dropna(subset=['Latitude', 'Longitude'])
    total_dist = valid['Distribution'].sum()
    cog_lat = round((valid['Latitude'] * valid['Distribution']).sum() / total_dist, 4)
    cog_lon = round((valid['Longitude'] * valid['Distribution']).sum() / total_dist, 4)
    df['Distance_to_COG_km'] = df.apply(
        lambda r: haversine(r['Latitude'], r['Longitude'], cog_lat, cog_lon)
        if pd.notna(r['Latitude']) else None, axis=1
    )
    return df, cog_lat, cog_lon


# ═══════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════

st.sidebar.markdown("## 🥛 Milk Supply Dashboard")
st.sidebar.markdown("**Maharashtra — July 2025**")
st.sidebar.divider()

st.sidebar.markdown("### ⚙️ Assumptions")
cushion_factor = st.sidebar.slider(
    "Capacity Cushion Factor",
    min_value=1.00, max_value=1.50, value=1.10, step=0.05,
    help="Multiplier on procurement to estimate effective capacity"
)
growth_rate = st.sidebar.slider(
    "Demand Growth Rate (%)",
    min_value=0, max_value=50, value=15, step=5,
    help="Projected future demand growth"
) / 100.0
bottleneck_threshold = st.sidebar.slider(
    "Bottleneck Threshold (%)",
    min_value=70, max_value=100, value=90, step=5,
    help="Utilization % above which a district is flagged as bottleneck"
)

st.sidebar.divider()
st.sidebar.markdown(
    "📄 Built from `data_cleaned.xlsx`  \n"
    "All values in **Lakhs/Day**"
)

# ─── COMPUTE ─────────────────────────────────────────────────────────────
raw = load_raw_data()
df = compute_part_a(raw)
df = compute_part_b(df, cushion_factor, growth_rate, bottleneck_threshold)
df, cog_lat, cog_lon = compute_part_c(df)


# ═══════════════════════════════════════════════════════════════════════════
# TABS
# ═══════════════════════════════════════════════════════════════════════════

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview",
    "⚖️ Demand-Supply Gap",
    "🏭 Capacity Planning",
    "📍 Location Analysis"
])


# ═══════════════════════════════════════════════════════════════════════════
# TAB 1: OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown("# Overview Dashboard")
    st.markdown("*Maharashtra's district-level milk supply network at a glance*")
    st.divider()

    # Row 1: Key metrics
    c1, c2, c3, c4, c5 = st.columns(5)
    total_proc = round(df['Procurement'].sum(), 2)
    total_dist_val = round(df['Distribution'].sum(), 2)
    total_net = round(df['Net'].sum(), 2)
    surplus_count = (df['Status'] == 'Surplus').sum()
    deficit_count = (df['Status'] == 'Deficit').sum()

    c1.metric("Total Procurement", f"{total_proc:.1f} L/day")
    c2.metric("Total Distribution", f"{total_dist_val:.1f} L/day")
    c3.metric("Net Position", f"{total_net:+.1f} L/day",
              delta="Deficit" if total_net < 0 else "Surplus",
              delta_color="inverse" if total_net < 0 else "normal")
    c4.metric("Surplus Districts", f"{surplus_count} / {len(df)}")
    c5.metric("Deficit Districts", f"{deficit_count} / {len(df)}")

    st.divider()

    # Row 2: Capacity + Location
    c1, c2, c3, c4 = st.columns(4)
    bottleneck_count = (df['Bottleneck_Flag'] == 'Yes').sum()
    total_eff_cap = round(df['Effective_Capacity'].sum(), 2)
    total_add_cap = round(df['Additional_Capacity_Required'].sum(), 2)

    c1.metric("Bottleneck Districts", f"{bottleneck_count}", delta=f"≥{bottleneck_threshold}% util", delta_color="inverse")
    c2.metric("Current Eff. Capacity", f"{total_eff_cap:.1f} L/day")
    c3.metric("Additional Capacity Needed", f"{total_add_cap:.1f} L/day",
              delta=f"Under {growth_rate*100:.0f}% growth", delta_color="inverse")
    c4.metric("COG Location", f"{cog_lat}°N, {cog_lon}°E")

    st.divider()

    # Row 3: Two charts side by side
    col_left, col_right = st.columns(2)

    with col_left:
        # Status distribution donut
        status_counts = df['Status'].value_counts().reset_index()
        status_counts.columns = ['Status', 'Count']
        color_map = {'Surplus': COLORS['surplus'], 'Deficit': COLORS['deficit'], 'Balanced': COLORS['balanced']}
        fig = px.pie(status_counts, values='Count', names='Status',
                     color='Status', color_discrete_map=color_map,
                     hole=0.55, title="District Status Distribution")
        fig.update_layout(template=PLOTLY_TEMPLATE, height=380,
                          margin=dict(t=50, b=20, l=20, r=20),
                          font=dict(family="Inter"))
        fig.update_traces(textinfo='label+percent', textfont_size=13)
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        # Risk distribution donut
        risk_counts = df['Operational_Risk'].value_counts().reset_index()
        risk_counts.columns = ['Risk', 'Count']
        fig = px.pie(risk_counts, values='Count', names='Risk',
                     color='Risk', color_discrete_map=RISK_COLORS,
                     hole=0.55, title="Operational Risk Distribution")
        fig.update_layout(template=PLOTLY_TEMPLATE, height=380,
                          margin=dict(t=50, b=20, l=20, r=20),
                          font=dict(family="Inter"))
        fig.update_traces(textinfo='label+percent', textfont_size=13)
        st.plotly_chart(fig, use_container_width=True)

    # Row 4: Imbalance category bar
    cat_order = ['High Surplus', 'Moderate Surplus', 'Balanced / Low Imbalance', 'Moderate Deficit', 'High Deficit']
    cat_counts = df['Imbalance_Category'].value_counts().reindex(cat_order, fill_value=0).reset_index()
    cat_counts.columns = ['Category', 'Count']
    fig = px.bar(cat_counts, x='Category', y='Count', color='Category',
                 color_discrete_map=IMBALANCE_COLORS,
                 title="Imbalance Category Distribution")
    fig.update_layout(template=PLOTLY_TEMPLATE, height=350, showlegend=False,
                      xaxis_title="", yaxis_title="Number of Districts",
                      font=dict(family="Inter"),
                      margin=dict(t=50, b=30))
    fig.update_traces(texttemplate='%{y}', textposition='outside')
    st.plotly_chart(fig, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════
# TAB 2: DEMAND-SUPPLY GAP
# ═══════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("# Demand-Supply Gap Analysis")
    st.markdown("*Which districts produce more than they consume, and which fall short?*")
    st.divider()

    # Net surplus/deficit bar
    sorted_df = df.sort_values('Net', ascending=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=sorted_df['District'],
        x=sorted_df['Net'],
        orientation='h',
        marker_color=[COLORS['surplus'] if v > 0 else COLORS['deficit'] for v in sorted_df['Net']],
        text=[f"{v:+.2f}" for v in sorted_df['Net']],
        textposition='outside',
        textfont=dict(size=9),
    ))
    fig.add_vline(x=0, line_width=2, line_color='white', opacity=0.4)
    fig.update_layout(
        template=PLOTLY_TEMPLATE, height=max(500, len(df) * 22),
        title="Net Surplus / Deficit by District (Lakhs/Day)",
        xaxis_title="Net (Lakhs/Day)", yaxis_title="",
        font=dict(family="Inter"),
        margin=dict(l=140, r=80, t=60, b=40),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Imbalance % by division
    st.subheader("Imbalance % by Division")
    div_filter = st.multiselect("Filter by Division", options=df['Division'].unique().tolist(),
                                 default=df['Division'].unique().tolist(), key='div_filter_a')
    filtered = df[df['Division'].isin(div_filter)].sort_values('Imbalance_%', ascending=True)

    fig = px.bar(filtered, y='District', x='Imbalance_%', color='Imbalance_Category',
                 color_discrete_map=IMBALANCE_COLORS, orientation='h',
                 hover_data=['Division', 'Procurement', 'Distribution', 'Net'],
                 title="Imbalance % by District")
    fig.update_layout(template=PLOTLY_TEMPLATE, height=max(400, len(filtered) * 22),
                      font=dict(family="Inter"),
                      xaxis_title="Imbalance %", yaxis_title="",
                      legend_title="Category",
                      margin=dict(l=140, r=40, t=60, b=40))
    st.plotly_chart(fig, use_container_width=True)

    # Data table
    st.divider()
    st.subheader("📋 Full Data Table")
    display_cols = ['District', 'Division', 'Procurement', 'Distribution', 'Net', 'Status', 'Imbalance_%', 'Imbalance_Category']
    st.dataframe(df[display_cols].sort_values('Net', ascending=True),
                 use_container_width=True, hide_index=True,
                 height=400)


# ═══════════════════════════════════════════════════════════════════════════
# TAB 3: CAPACITY PLANNING
# ═══════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("# Capacity Planning")
    st.markdown(f"*Cushion: {cushion_factor:.0%} · Growth: {growth_rate:.0%} · Bottleneck: ≥{bottleneck_threshold}%*")
    st.divider()

    # Key metrics
    c1, c2, c3, c4 = st.columns(4)
    active = df[df['Procurement'] > 0]
    avg_util = round(active['Capacity_Utilization_%'].mean(), 1)
    total_future_cap = round(df['Required_Capacity_Future'].sum(), 1)

    c1.metric("Avg Utilization", f"{avg_util}%")
    c2.metric("Bottleneck Districts", f"{bottleneck_count} / {len(df)}")
    c3.metric("Future Required Capacity", f"{total_future_cap:.1f} L/day")
    c4.metric("Total Capacity Gap", f"{total_add_cap:.1f} L/day")

    st.divider()

    # Capacity gap bar chart
    need = df[df['Additional_Capacity_Required'] > 0].sort_values('Additional_Capacity_Required', ascending=True)
    if len(need) > 0:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=need['District'],
            x=need['Additional_Capacity_Required'],
            orientation='h',
            marker_color=[RISK_COLORS.get(r, COLORS['primary']) for r in need['Operational_Risk']],
            text=[f"{v:.1f}" for v in need['Additional_Capacity_Required']],
            textposition='outside',
            textfont=dict(size=9),
            hovertemplate="<b>%{y}</b><br>Additional Capacity: %{x:.2f} L/day<extra></extra>"
        ))
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            height=max(350, len(need) * 25),
            title=f"Additional Capacity Required Under {growth_rate*100:.0f}% Demand Growth",
            xaxis_title="Additional Capacity (Lakhs/Day)",
            yaxis_title="",
            font=dict(family="Inter"),
            margin=dict(l=140, r=80, t=60, b=40),
        )
        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Current vs Future capacity comparison
    st.subheader("Current Capacity vs Future Requirement")
    compare_df = df[['District', 'Effective_Capacity', 'Required_Capacity_Future']].copy()
    compare_df = compare_df.sort_values('Required_Capacity_Future', ascending=True)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=compare_df['District'], x=compare_df['Effective_Capacity'],
        name='Current Effective Capacity', orientation='h',
        marker_color=COLORS['primary'], opacity=0.8
    ))
    fig.add_trace(go.Bar(
        y=compare_df['District'], x=compare_df['Required_Capacity_Future'],
        name='Future Required Capacity', orientation='h',
        marker_color=COLORS['deficit'], opacity=0.6
    ))
    fig.update_layout(
        template=PLOTLY_TEMPLATE, barmode='overlay',
        height=max(500, len(df) * 22),
        title="Current vs Future Capacity by District",
        xaxis_title="Capacity (Lakhs/Day)", yaxis_title="",
        font=dict(family="Inter"),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, x=0),
        margin=dict(l=140, r=40, t=80, b=40),
    )
    st.plotly_chart(fig, use_container_width=True)

    # Data table
    st.divider()
    st.subheader("📋 Full Capacity Data")
    cap_cols = ['District', 'Division', 'Procurement', 'Distribution', 'Effective_Capacity',
                'Capacity_Utilization_%', 'Bottleneck_Flag', 'Operational_Risk',
                'Future_Distribution', 'Required_Capacity_Future', 'Additional_Capacity_Required']
    st.dataframe(df[cap_cols].sort_values('Additional_Capacity_Required', ascending=False),
                 use_container_width=True, hide_index=True, height=400)


# ═══════════════════════════════════════════════════════════════════════════
# TAB 4: LOCATION ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("# Location Analysis")
    st.markdown("*Where to build a new processing plant — Center of Gravity + Factor Rating*")
    st.divider()

    # COG metrics
    nearest_idx = df['Distance_to_COG_km'].idxmin()
    nearest_district = df.loc[nearest_idx, 'District']
    nearest_dist = df.loc[nearest_idx, 'Distance_to_COG_km']
    avg_dist = round(df['Distance_to_COG_km'].mean(), 1)
    max_dist = round(df['Distance_to_COG_km'].max(), 1)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("COG Latitude", f"{cog_lat}°N")
    c2.metric("COG Longitude", f"{cog_lon}°E")
    c3.metric("Nearest District", nearest_district, delta=f"{nearest_dist:.1f} km")
    c4.metric("Avg Distance to COG", f"{avg_dist} km", delta=f"Max: {max_dist} km", delta_color="off")

    st.divider()

    # Map
    st.subheader("📍 District Map with Center of Gravity")
    valid = df.dropna(subset=['Latitude', 'Longitude']).copy()
    valid['Size'] = valid['Distribution'] * 3 + 5

    fig = px.scatter_mapbox(
        valid, lat='Latitude', lon='Longitude',
        size='Distribution', color='Status',
        color_discrete_map={'Surplus': COLORS['surplus'], 'Deficit': COLORS['deficit'], 'Balanced': COLORS['balanced']},
        hover_name='District',
        hover_data={'Procurement': ':.2f', 'Distribution': ':.2f', 'Net': ':+.2f',
                    'Distance_to_COG_km': ':.1f', 'Latitude': False, 'Longitude': False},
        size_max=30, zoom=5.5,
        center=dict(lat=cog_lat, lon=cog_lon),
        title="Maharashtra Districts — Bubble Size = Distribution Volume"
    )
    # Add COG marker
    fig.add_trace(go.Scattermapbox(
        lat=[cog_lat], lon=[cog_lon],
        mode='markers+text',
        marker=dict(size=18, color='#ff4757', symbol='star'),
        text=['COG'], textposition='top center',
        textfont=dict(size=14, color='#ff4757'),
        name='Center of Gravity',
        hovertemplate=f"<b>Center of Gravity</b><br>Lat: {cog_lat}<br>Lon: {cog_lon}<extra></extra>"
    ))
    fig.update_layout(
        mapbox_style="carto-darkmatter",
        height=550, margin=dict(l=0, r=0, t=50, b=0),
        font=dict(family="Inter"),
        legend=dict(orientation='h', yanchor='bottom', y=1.01, x=0),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Factor Rating
    st.subheader("⚖️ Weighted Factor Rating")

    factor_weights = {
        'Proximity to High Demand': 0.25,
        'Proximity to Surplus Districts': 0.25,
        'Infrastructure Availability': 0.20,
        'Transportation Connectivity': 0.15,
        'Land Cost Advantage': 0.15,
    }

    # Load factor scores from Part C
    try:
        factor_df = pd.read_excel('Part_C_Location_Optimization.xlsx', sheet_name='Factor Rating Model')
    except FileNotFoundError:
        factor_df = None

    if factor_df is not None and len(factor_df) > 0:
        col_l, col_r = st.columns([3, 2])

        with col_l:
            # Stacked bar of factor scores
            factor_cols = list(factor_weights.keys())
            fig = go.Figure()
            bar_colors = ['#ff6b6b', '#667eea', '#ffa502', '#2ed573', '#a55eea']
            sorted_fdf = factor_df.sort_values('Weighted_Score', ascending=True)

            for i, (factor, weight) in enumerate(factor_weights.items()):
                fig.add_trace(go.Bar(
                    y=sorted_fdf['District'],
                    x=sorted_fdf[factor] * weight,
                    name=f"{factor} ({weight:.0%})",
                    orientation='h',
                    marker_color=bar_colors[i],
                ))
            fig.update_layout(
                template=PLOTLY_TEMPLATE, barmode='stack',
                height=350, title="Factor Score Breakdown by Candidate",
                xaxis_title="Weighted Score", yaxis_title="",
                font=dict(family="Inter"),
                legend=dict(font=dict(size=9), orientation='h', y=-0.25),
                margin=dict(l=120, r=20, t=50, b=100),
            )
            st.plotly_chart(fig, use_container_width=True)

        with col_r:
            st.markdown("**Factor Weights**")
            for f, w in factor_weights.items():
                st.markdown(f"- {f}: **{w:.0%}**")
            st.markdown("")
            st.markdown(f"🏆 **Winner: {factor_df.iloc[0]['District']}** (Score: {factor_df.iloc[0]['Weighted_Score']:.2f}/10)")

        st.dataframe(factor_df, use_container_width=True, hide_index=True)
    else:
        st.info("Factor rating data not found. Run Part C analysis first.")

    # Distance table
    st.divider()
    st.subheader("📋 Distance to COG")
    dist_cols = ['District', 'Division', 'Latitude', 'Longitude', 'Distribution', 'Distance_to_COG_km']
    st.dataframe(df[dist_cols].dropna().sort_values('Distance_to_COG_km'),
                 use_container_width=True, hide_index=True, height=400)
