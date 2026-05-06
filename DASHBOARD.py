import streamlit as st
import pandas as pd
import plotly.express as px

# PAGE CONFIG

st.set_page_config(
    page_title="Real Estate Analytics Dashboard",
    layout="wide"
)

# LOAD DATA

st.cache_data
def load_data():
    df = pd.read_csv("cleaned_real_estate_data.csv")
    return df

df = load_data()

# INDIAN CURRENCY FORMAT

def format_indian_currency(num):

    num = float(num)

    if num >= 10000000:
        return f"{num/10000000:.2f} Cr"

    elif num >= 100000:
        return f"{num/100000:.2f} L"

    else:
        return f"{num:,.0f}"

# TITLE

st.title("🏠 Real Estate Analytics Dashboard")

st.markdown("""
Interactive analytics dashboard for:
- Investors
- Buyers
- Real Estate Businesses

Analyze:
- Property pricing
- Investment opportunities
- City trends
- Infrastructure impact
- Property comparison
""")

# SIDEBAR FILTERS

st.sidebar.header("🔍 Filters")

# CITY FILTER
selected_city = st.sidebar.multiselect(
    "Select City",
    sorted(df['City'].dropna().unique())
)

# STATE FILTER
selected_state = st.sidebar.multiselect(
    "Select State",
    sorted(df['State'].dropna().unique())
)

# PROPERTY TYPE FILTER
selected_property = st.sidebar.multiselect(
    "Select Property Type",
    sorted(df['Property_Type'].dropna().unique())
)

# BHK FILTER
selected_bhk = st.sidebar.multiselect(
    "Select BHK",
    sorted(df['BHK'].dropna().unique())
)

# OWNER TYPE FILTER
selected_owner = st.sidebar.multiselect(
    "Select Owner Type",
    sorted(df['Owner_Type'].dropna().unique())
)

# AVAILABILITY FILTER
selected_availability = st.sidebar.multiselect(
    "Availability Status",
    sorted(df['Availability_Status'].dropna().unique())
)

# PRICE RANGE
price_range = st.sidebar.slider(
    "Price Range (Lakhs)",
    int(df['Price_in_Lakhs'].min()),
    int(df['Price_in_Lakhs'].max()),
    (
        int(df['Price_in_Lakhs'].min()),
        int(df['Price_in_Lakhs'].max())
    )
)

# SIZE RANGE
size_range = st.sidebar.slider(
    "Size Range (SqFt)",
    int(df['Size_in_SqFt'].min()),
    int(df['Size_in_SqFt'].max()),
    (
        int(df['Size_in_SqFt'].min()),
        int(df['Size_in_SqFt'].max())
    )
)

# APPLY FILTERS

filtered_df = df.copy()

if selected_city:
    filtered_df = filtered_df[
        filtered_df['City'].isin(selected_city)
    ]

if selected_state:
    filtered_df = filtered_df[
        filtered_df['State'].isin(selected_state)
    ]

if selected_property:
    filtered_df = filtered_df[
        filtered_df['Property_Type'].isin(selected_property)
    ]

if selected_bhk:
    filtered_df = filtered_df[
        filtered_df['BHK'].isin(selected_bhk)
    ]

if selected_owner:
    filtered_df = filtered_df[
        filtered_df['Owner_Type'].isin(selected_owner)
    ]

if selected_availability:
    filtered_df = filtered_df[
        filtered_df['Availability_Status'].isin(selected_availability)
    ]

filtered_df = filtered_df[
    (filtered_df['Price_in_Lakhs'] >= price_range[0]) &
    (filtered_df['Price_in_Lakhs'] <= price_range[1])
]

filtered_df = filtered_df[
    (filtered_df['Size_in_SqFt'] >= size_range[0]) &
    (filtered_df['Size_in_SqFt'] <= size_range[1])
]

# EMPTY DATA CHECK

if filtered_df.empty:
    st.warning("No data available for selected filters.")
    st.stop()

# KPI SECTION

st.subheader("📊 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

# TOTAL PROPERTIES
col1.metric(
    "Total Properties",
    f"{len(filtered_df):,}"
)

# AVERAGE PRICE
avg_price_rupees = filtered_df[
    'Price_in_Lakhs'
].mean() * 100000

col2.metric(
    "Average Price",
    f"₹ {format_indian_currency(avg_price_rupees)}"
)

# AVERAGE SIZE
avg_size = filtered_df[
    'Size_in_SqFt'
].mean()

col3.metric(
    "Average Size",
    f"{avg_size:,.0f} SqFt"
)

# AVG PRICE PER SQFT
avg_sqft = filtered_df[
    'Calculated_Price_per_SqFt'
].mean()

col4.metric(
    "Avg Price/SqFt",
    f"₹ {avg_sqft:,.0f}"
)

# PRICE DISTRIBUTION

st.subheader("💰 Property Price Distribution")

fig_price = px.histogram(
    filtered_df,
    x='Price_in_Lakhs',
    nbins=30,
    color_discrete_sequence=['royalblue']
)

fig_price.update_layout(
    height=450,
    xaxis_title="Price (Lakhs)",
    yaxis_title="Count"
)

st.plotly_chart(fig_price, use_container_width=True)

st.info(
    "Insight: Price distribution remains balanced across budget categories, making the dataset suitable for comparative investment analysis rather than market demand forecasting."
)

# PROPERTY SIZE DISTRIBUTION

st.subheader("📏 Property Size Distribution")

fig_size = px.histogram(
    filtered_df,
    x='Size_in_SqFt',
    nbins=30,
    color_discrete_sequence=['darkorange']
)

fig_size.update_layout(
    height=450,
    xaxis_title="Size (SqFt)",
    yaxis_title="Count"
)

st.plotly_chart(fig_size, use_container_width=True)

st.info(
    "Recommendation: Medium and luxury property segments should be analyzed separately to identify pricing efficiency and investment stability."
)

# SIZE VS PRICE ANALYSIS

st.subheader("📈 Size vs Price Analysis")

sample_df = filtered_df.sample(
    min(5000, len(filtered_df)),
    random_state=42
)

fig_scatter = px.scatter(
    sample_df,
    x='Size_in_SqFt',
    y='Price_in_Lakhs',
    color='Property_Type',
    opacity=0.5,
    hover_data=[
        'City',
        'BHK',
        'Owner_Type'
    ]
)

fig_scatter.update_layout(
    height=600,
    xaxis_title="Size (SqFt)",
    yaxis_title="Price (Lakhs)"
)

st.plotly_chart(fig_scatter, use_container_width=True)

st.info(
    "Insight: Property size alone shows weak pricing influence, indicating stronger dependency on locality, infrastructure, and amenities."
)

# PROPERTY TYPE ANALYSIS

st.subheader("🏘️ Property Type Analysis")

type_df = filtered_df.groupby(
    'Property_Type'
)['Calculated_Price_per_SqFt'].mean().reset_index()

if not type_df.empty:

    fig_type = px.bar(
        type_df,
        x='Property_Type',
        y='Calculated_Price_per_SqFt',
        color='Property_Type'
    )

    fig_type.update_layout(
        height=450,
        showlegend=False,
        xaxis_title="Property Type",
        yaxis_title="Average Price per SqFt"
    )

    st.plotly_chart(fig_type, use_container_width=True)

    st.info(
        "Recommendation: Property categories should be combined with infrastructure scoring to identify premium investment clusters more accurately."
    )

# TOP EXPENSIVE CITIES

st.subheader("🏙️ Top Expensive Cities")

city_df = filtered_df.groupby(
    'City'
)['Price_in_Lakhs'].mean().sort_values(
    ascending=False
).head(10).reset_index()

if not city_df.empty:

    fig_city = px.bar(
        city_df,
        x='Price_in_Lakhs',
        y='City',
        orientation='h',
        color='Price_in_Lakhs'
    )

    fig_city.update_layout(
        height=500,
        xaxis_title="Average Price (Lakhs)",
        yaxis_title="City"
    )

    st.plotly_chart(fig_city, use_container_width=True)

    st.info(
        "Insight: City-level pricing differences are relatively narrow, making locality-level micro-market analysis more reliable for investment targeting."
    )

# STATE ANALYSIS

st.subheader("🗺️ State-wise Price per SqFt")

state_df = filtered_df.groupby(
    'State'
)['Calculated_Price_per_SqFt'].mean().sort_values(
    ascending=False
).head(10).reset_index()

if not state_df.empty:

    fig_state = px.bar(
        state_df,
        x='Calculated_Price_per_SqFt',
        y='State',
        orientation='h',
        color='Calculated_Price_per_SqFt'
    )

    fig_state.update_layout(
        height=500,
        xaxis_title="Avg Price per SqFt",
        yaxis_title="State"
    )

    st.plotly_chart(fig_state, use_container_width=True)

    st.info(
        "Recommendation: State-level averages should not be used alone for investment decisions because locality-level variation is significantly stronger."
    )

# BHK DISTRIBUTION

st.subheader("🛏️ BHK Distribution")

bhk_df = filtered_df['BHK'].value_counts().reset_index()

bhk_df.columns = ['BHK', 'Count']

if not bhk_df.empty:

    fig_bhk = px.bar(
        bhk_df,
        x='BHK',
        y='Count',
        color='BHK'
    )

    fig_bhk.update_layout(
        height=450
    )

    st.plotly_chart(fig_bhk, use_container_width=True)

    st.info(
        "Insight: Mid-sized residential units dominate inventory distribution, reflecting stable long-term urban housing demand."
    )

# OWNER TYPE DISTRIBUTION

st.subheader("👤 Owner Type Distribution")

owner_df = filtered_df['Owner_Type'].value_counts().reset_index()

owner_df.columns = ['Owner_Type', 'Count']

if not owner_df.empty:

    fig_owner = px.pie(
        owner_df,
        names='Owner_Type',
        values='Count'
    )

    fig_owner.update_layout(
        height=500
    )

    st.plotly_chart(fig_owner, use_container_width=True)

    st.info(
        "Recommendation: Ownership categories should be integrated into fraud-risk and trust-scoring systems for smarter property verification."
    )

# AVAILABILITY STATUS

st.subheader("🏗️ Availability Status")

availability_df = filtered_df[
    'Availability_Status'
].value_counts().reset_index()

availability_df.columns = [
    'Availability_Status',
    'Count'
]

if not availability_df.empty:

    fig_availability = px.bar(
        availability_df,
        x='Availability_Status',
        y='Count',
        color='Availability_Status'
    )

    fig_availability.update_layout(
        height=450,
        showlegend=False
    )

    st.plotly_chart(fig_availability, use_container_width=True)

    st.info(
        "Insight: Balanced ready-to-move and under-construction inventory enables effective risk-adjusted investment comparison."
    )

# FILTERED DATASET

st.subheader("📋 Filtered Dataset")

st.dataframe(
    filtered_df,
    use_container_width=True
)

# DOWNLOAD BUTTON

csv = filtered_df.to_csv(index=False).encode('utf-8')

st.download_button(
    label="📥 Download Filtered Data",
    data=csv,
    file_name="filtered_real_estate_data.csv",
    mime="text/csv"
)

# FOOTER

st.markdown("---")

st.markdown("""
### Real Estate Analytics System

Built Using:
- Python
- Streamlit
- Plotly
- Pandas

Features:
- Dynamic filtering
- Interactive charts
- Investment analysis
- Property comparison
- Downloadable filtered dataset
""")