
import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="Afficionado Coffee Roasters",
    page_icon="☕",
    layout="wide"
)

# -----------------------------------
# CUSTOM DESIGN
# -----------------------------------

st.markdown("""
<style>
.main {
    background-color: #F8F7F3;
}
h1, h2, h3 {
    color: #263C32;
}
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E6E2D8;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------------
# LOAD DATASET
# -----------------------------------

@st.cache_data
def load_data():
    data = pd.read_csv("Afficionado_Cleaned_Data.csv")

    data['transaction_hour'] = pd.to_numeric(
        data['transaction_hour'], errors='coerce'
    )

    data['revenue'] = pd.to_numeric(
        data['revenue'], errors='coerce'
    )

    data['transaction_qty'] = pd.to_numeric(
        data['transaction_qty'], errors='coerce'
    )

    data = data.dropna(
        subset=[
            'transaction_hour',
            'revenue',
            'transaction_qty',
            'store_location'
        ]
    )

    return data

df = load_data()

# -----------------------------------
# SIDEBAR
# -----------------------------------

st.sidebar.title("☕ Coffee Analytics")

st.sidebar.markdown("### Dashboard Filters")

stores = sorted(df['store_location'].unique())

selected_stores = st.sidebar.multiselect(
    "Select Store Location",
    stores,
    default=stores
)

selected_hours = st.sidebar.slider(
    "Select Hour Range",
    min_value=0,
    max_value=23,
    value=(0, 23)
)

metric_choice = st.sidebar.selectbox(
    "Select Performance Metric",
    ["Revenue", "Quantity", "Transactions"]
)

# -----------------------------------
# FILTER DATA
# -----------------------------------

filtered_df = df[
    (df['store_location'].isin(selected_stores)) &
    (df['transaction_hour'].between(
        selected_hours[0], selected_hours[1]
    ))
]

# -----------------------------------
# HEADER
# -----------------------------------

st.title("☕ Afficionado Coffee Roasters")
st.subheader("Sales Trend and Time-Based Performance Analysis")

st.markdown(
    "Explore sales performance, hourly demand "
    "and store-level business insights."
)

st.divider()

if filtered_df.empty:

    st.warning("No records found. Please change your filters.")

    st.stop()

# -----------------------------------
# KPI CALCULATIONS
# -----------------------------------

total_revenue = filtered_df['revenue'].sum()

total_transactions = filtered_df[
    'transaction_id'
].nunique()

total_quantity = filtered_df[
    'transaction_qty'
].sum()

total_stores = filtered_df[
    'store_location'
].nunique()

# -----------------------------------
# KPI CARDS
# -----------------------------------

st.markdown("### Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"{total_revenue:,.2f}"
)

col2.metric(
    "Transactions",
    f"{total_transactions:,}"
)

col3.metric(
    "Quantity Sold",
    f"{total_quantity:,}"
)

col4.metric(
    "Store Locations",
    total_stores
)

st.divider()

# -----------------------------------
# SELECT ANALYSIS VALUE
# -----------------------------------

if metric_choice == "Revenue":
    value_column = "revenue"
    value_label = "Revenue"

elif metric_choice == "Quantity":
    value_column = "transaction_qty"
    value_label = "Quantity Sold"

else:
    value_column = "transaction_id"
    value_label = "Transactions"

# -----------------------------------
# HOURLY SALES ANALYSIS
# -----------------------------------

st.markdown("### Hourly Performance Analysis")

hourly_data = filtered_df.groupby(
    'transaction_hour'
).agg(
    Revenue=('revenue', 'sum'),
    Quantity=('transaction_qty', 'sum'),
    Transactions=('transaction_id', 'count')
).reset_index()

if metric_choice == "Revenue":
    hourly_value = "Revenue"
elif metric_choice == "Quantity":
    hourly_value = "Quantity"
else:
    hourly_value = "Transactions"

fig_hourly = px.line(
    hourly_data,
    x='transaction_hour',
    y=hourly_value,
    markers=True,
    title=f"Hourly {value_label} Trend",
    template="plotly_white"
)

fig_hourly.update_layout(
    xaxis_title="Hour of Day",
    yaxis_title=value_label,
    xaxis=dict(dtick=1)
)

st.plotly_chart(
    fig_hourly,
    use_container_width=True
)

# -----------------------------------
# STORE PERFORMANCE
# -----------------------------------

st.markdown("### Store-wise Performance")

store_data = filtered_df.groupby(
    'store_location'
).agg(
    Revenue=('revenue', 'sum'),
    Quantity=('transaction_qty', 'sum'),
    Transactions=('transaction_id', 'count')
).reset_index()

fig_store = px.bar(
    store_data,
    x='store_location',
    y=hourly_value,
    color='store_location',
    title=f"Store-wise {value_label}",
    template="plotly_white"
)

fig_store.update_layout(
    xaxis_title="Store Location",
    yaxis_title=value_label,
    showlegend=False
)

st.plotly_chart(
    fig_store,
    use_container_width=True
)

# -----------------------------------
# TIME PERIOD ANALYSIS
# -----------------------------------

st.markdown("### Time Period Performance")

period_data = filtered_df.groupby(
    'time_period'
).agg(
    Revenue=('revenue', 'sum'),
    Quantity=('transaction_qty', 'sum'),
    Transactions=('transaction_id', 'count')
).reindex(
    ['Morning', 'Afternoon', 'Evening', 'Late Hours']
).reset_index()

fig_period = px.bar(
    period_data,
    x='time_period',
    y=hourly_value,
    color='time_period',
    title=f"{value_label} by Time Period",
    template="plotly_white"
)

st.plotly_chart(
    fig_period,
    use_container_width=True
)

# -----------------------------------
# STORE-WISE HOURLY HEATMAP
# -----------------------------------

st.markdown("### Store-wise Hourly Demand Heatmap")

heatmap_data = filtered_df.pivot_table(
    index='store_location',
    columns='transaction_hour',
    values='transaction_id',
    aggfunc='count',
    fill_value=0
)

fig_heatmap = px.imshow(
    heatmap_data,
    text_auto=True,
    aspect="auto",
    color_continuous_scale="YlOrBr",
    labels={
        "x": "Hour of Day",
        "y": "Store Location",
        "color": "Transactions"
    },
    title="Hourly Transactions Across Store Locations"
)

st.plotly_chart(
    fig_heatmap,
    use_container_width=True
)

# -----------------------------------
# DETAILED DATA TABLE
# -----------------------------------

st.markdown("### Detailed Store Performance")

st.dataframe(
    store_data,
    use_container_width=True
)

# -----------------------------------
# FOOTER
# -----------------------------------

st.divider()

st.markdown("""
<center>
<p>Afficionado Coffee Roasters | Sales Analytics Dashboard</p>
<p>Developed as a Unified Mentor Data Analytics Project</p>
</center>
""", unsafe_allow_html=True)
