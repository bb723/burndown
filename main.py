import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import pandas as pd
from data import compute_running_balance, get_projects, get_capital_sources, clear_all_cash_events, clear_inflow_events

# Page configuration
st.set_page_config(
    page_title="Burndown - Capital Tracking",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .kpi-card {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        padding: 1.5rem;
        border-radius: 0.75rem;
        border-left: 4px solid #3498db;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: white;
    }
    .kpi-card h3 {
        color: #ecf0f1;
        margin-bottom: 0.5rem;
        font-size: 1.1rem;
        font-weight: 500;
    }
    .kpi-card h2 {
        margin: 0;
        font-weight: bold;
    }
    .stButton > button {
        width: 100%;
    }
    /* Custom date input formatting */
    .stDateInput > div > div > input {
        font-family: monospace;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.markdown('<h1 class="main-header">💰 Burndown Capital Tracker</h1>', unsafe_allow_html=True)
    
    # Get the running balance data
    df = compute_running_balance(initial_budget=0)  # Start with 0, let capital sources define the starting balance
    
    # Display current available capital KPI
    if not df.empty:
        current_balance = df['balance'].iloc[-1]
        balance_color = "green" if current_balance >= 0 else "red"
        
        st.markdown(f"""
        <div class="kpi-card">
            <h3>Current Available Capital</h3>
            <h2 style="color: {balance_color}; font-size: 2rem;">${current_balance:,.2f}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    # Add management buttons
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🗑️ Clear All Cash Events", type="secondary", help="Remove all recorded cash events to reset the projection"):
            if clear_all_cash_events():
                st.success("All cash events cleared! Refresh to see changes.")
                st.rerun()
            else:
                st.error("Failed to clear cash events.")
    
    with col2:
        if st.button("💰 Clear Inflow Events", type="secondary", help="Remove all recorded inflow events"):
            if clear_inflow_events():
                st.success("All inflow events cleared! Refresh to see changes.")
                st.rerun()
            else:
                st.error("Failed to clear inflow events.")
    
    with col3:
        if st.button("💰 Add Capital Source", type="primary", help="Add a new capital source to define your starting balance"):
            st.switch_page("pages/2_Sources_of_Capital.py")
    
    # Create the capital balance chart
    if not df.empty and len(df) > 1:
        create_capital_chart(df)
    else:
        st.info("💡 **Getting Started**: Add capital sources to define your starting balance and projected inflows. Add projects to see projected outflows. Visit the 'Sources of Capital' and 'Projects' pages to get started.")

def create_capital_chart(df):
    """Create the capital balance line chart with hover tooltips"""
    
    # Filter out initial balance for chart display
    chart_df = df[df['type'] != 'initial'].copy()
    
    if chart_df.empty:
        st.info("No cash events to display. Add some inflows or outflows to see the chart.")
        return
    
    # Create separate traces for actual and projected events
    actual_events = chart_df[chart_df['is_actual'] == True]
    projected_events = chart_df[chart_df['is_actual'] == False]
    
    # Note: No actual inflows since we removed inflow history
    actual_outflows = actual_events[actual_events['type'] == 'outflow']
    projected_inflows = projected_events[projected_events['type'] == 'inflow']
    projected_outflows = projected_events[projected_events['type'] == 'outflow']
    
    # Create the figure
    fig = go.Figure()
    
    # Add the main balance line
    fig.add_trace(go.Scatter(
        x=df['event_date'],
        y=df['balance'],
        mode='lines+markers',
        name='Capital Balance',
        line=dict(color='#3498db', width=4, shape='spline'),
        marker=dict(
            size=10,
            color='#2980b9',
            line=dict(color='#1f4e79', width=2),
            opacity=0.8
        ),
        hovertemplate=create_hover_template(df)[0],
        customdata=create_hover_template(df)[1],
        showlegend=True
    ))
    

    
    # Add actual outflow markers
    if not actual_outflows.empty:
        fig.add_trace(go.Scatter(
            x=actual_outflows['event_date'],
            y=actual_outflows['balance'],
            mode='markers',
            name='Actual Outflows',
            marker=dict(
                symbol='x',
                size=16,
                color='#e74c3c',
                line=dict(color='#c0392b', width=2),
                opacity=0.9
            ),
            hovertemplate=create_hover_template(actual_outflows)[0],
            customdata=create_hover_template(actual_outflows)[1],
            showlegend=True
        ))
    
    # Add projected inflow markers
    if not projected_inflows.empty:
        fig.add_trace(go.Scatter(
            x=projected_inflows['event_date'],
            y=projected_inflows['balance'],
            mode='markers',
            name='Projected Inflows',
            marker=dict(
                symbol='circle',
                size=12,
                color='#2ecc71',
                line=dict(color='#27ae60', width=1.5),
                opacity=0.7
            ),
            hovertemplate=create_hover_template(projected_inflows)[0],
            customdata=create_hover_template(projected_inflows)[1],
            showlegend=True
        ))
    
    # Add projected outflow markers
    if not projected_outflows.empty:
        fig.add_trace(go.Scatter(
            x=projected_outflows['event_date'],
            y=projected_outflows['balance'],
            mode='markers',
            name='Projected Outflows',
            marker=dict(
                symbol='square',
                size=12,
                color='#e67e22',
                line=dict(color='#d35400', width=1.5),
                opacity=0.7
            ),
            hovertemplate=create_hover_template(projected_outflows)[0],
            customdata=create_hover_template(projected_outflows)[1],
            showlegend=True
        ))
    
    # Update layout
    fig.update_layout(
        title={
            'text': 'Capital Balance Over Time',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20}
        },
        xaxis_title='Date',
        yaxis_title='Capital Balance ($)',
        hovermode='closest',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        height=600
    )
    
    # Add range slider and customize date format
    fig.update_layout(
        xaxis=dict(
            rangeslider=dict(visible=True),
            type="date",
            tickformat="%m/%d/%Y",
            tickformatstops=[
                dict(dtickrange=[None, None], value="%m/%d/%Y")
            ]
        )
    )
    
    # Display the chart
    st.plotly_chart(fig, use_container_width=True)
    
    # Add legend toggle functionality
    col1, col2, col3 = st.columns(3)
    with col1:
        show_actual_outflows = st.checkbox("Show Actual Outflows", value=True, key="show_actual_outflows")
    with col2:
        show_projected_inflows = st.checkbox("Show Projected Inflows", value=True, key="show_projected_inflows")
    with col3:
        show_projected_outflows = st.checkbox("Show Projected Outflows", value=True, key="show_projected_outflows")
    
    # Filter chart based on legend toggles
    if not all([show_actual_outflows, show_projected_inflows, show_projected_outflows]):
        filtered_df = chart_df.copy()
        if not show_actual_outflows:
            filtered_df = filtered_df[~((filtered_df['type'] == 'outflow') & (filtered_df['is_actual'] == True))]
        if not show_projected_inflows:
            filtered_df = filtered_df[~((filtered_df['type'] == 'inflow') & (filtered_df['is_actual'] == False))]
        if not show_projected_outflows:
            filtered_df = filtered_df[~((filtered_df['type'] == 'outflow') & (filtered_df['is_actual'] == False))]
        
        if not filtered_df.empty:
            create_filtered_chart(filtered_df)

def create_hover_template(df):
    """Create custom hover template for the chart"""
    template = (
        "<b>%{x|%m/%d/%Y}</b><br>" +
        "Balance: $%{y:,.2f}<br>" +
        "Event: %{customdata[0]}<br>" +
        "Type: %{customdata[1]}<br>" +
        "Amount: %{customdata[2]}<br>"
    )
    
    # Add project/source/property/stage information if available
    if 'project_name' in df.columns and 'source_name' in df.columns:
        template += (
            "Project: %{customdata[3]}<br>" +
            "Property: %{customdata[4]}<br>" +
            "Stage: %{customdata[5]}<br>" +
            "Source: %{customdata[6]}<br>"
        )
    
    template += "<extra></extra>"
    
    # Prepare custom data
    custom_data = []
    for _, row in df.iterrows():
        amount_str = f"+${row['amount']:,.2f}" if row['amount'] >= 0 else f"-${abs(row['amount']):,.2f}"
        project_name = row.get('project_name', 'N/A') if pd.notna(row.get('project_name')) else 'N/A'
        property_name = row.get('property_name', 'N/A') if pd.notna(row.get('property_name')) else 'N/A'
        stage_name = row.get('stage_name', 'N/A') if pd.notna(row.get('stage_name')) else 'N/A'
        source_name = row.get('source_name', 'N/A') if pd.notna(row.get('source_name')) else 'N/A'
        
        custom_data.append([
            row['description'],
            row['type'].title(),
            amount_str,
            project_name,
            property_name,
            stage_name,
            source_name
        ])
    
    return template, custom_data

def create_filtered_chart(df):
    """Create a filtered version of the chart based on legend toggles"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['event_date'],
        y=df['balance'],
        mode='lines+markers',
        name='Filtered Balance',
        line=dict(color='#1f77b4', width=3),
        marker=dict(size=8),
        hovertemplate=create_hover_template(df)[0],
        customdata=create_hover_template(df)[1]
    ))
    
    fig.update_layout(
        title='Filtered Capital Balance',
        xaxis_title='Date',
        yaxis_title='Capital Balance ($)',
        xaxis=dict(
            tickformat="%m/%d/%Y",
            tickformatstops=[
                dict(dtickrange=[None, None], value="%m/%d/%Y")
            ]
        ),
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main() 