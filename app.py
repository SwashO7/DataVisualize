# Indian Kids Screen Time Dashboard
# A comprehensive Streamlit web application for analyzing screen time habits of Indian children

import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from collections import Counter

# Set page configuration
st.set_page_config(
    page_title="Indian Kids Screen Time Dashboard",
    page_icon="📱",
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
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and cache the dataset"""
    try:
        df = pd.read_csv("finaldataanalys.csv")
        return df
    except FileNotFoundError:
        st.error("❌ CSV file 'finaldataanalys.csv' not found. Please ensure the file is in the same directory as this script.")
        st.stop()
    except Exception as e:
        st.error(f"❌ Error loading data: {str(e)}")
        st.stop()

def process_health_impacts(health_impacts_series):
    """Process the Health_Impacts column to count individual impacts"""
    all_impacts = []
    for impacts in health_impacts_series.dropna():
        if impacts != 'none' and impacts != '':
            # Split by comma and clean each impact
            individual_impacts = [impact.strip() for impact in impacts.split(',')]
            # Filter out 'none' values that might appear after splitting
            individual_impacts = [impact for impact in individual_impacts if impact != 'none' and impact != '']
            all_impacts.extend(individual_impacts)
    
    # Count occurrences
    impact_counts = Counter(all_impacts)
    return impact_counts

def main():
    # Load data
    df = load_data()
    
    # Main title
    st.markdown('<h1 class="main-header">Indian Kids Screen Time Dashboard</h1>', unsafe_allow_html=True)
    
    # Sidebar for filters
    st.sidebar.header("🔧 Dashboard Filters")
    st.sidebar.markdown("---")
    
    # Age filter
    min_age, max_age = int(df['Age'].min()), int(df['Age'].max())
    age_range = st.sidebar.slider(
        "📅 Select Age Range",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age),
        step=1
    )
    
    # Gender filter
    gender_options = df['Gender'].unique().tolist()
    selected_genders = st.sidebar.multiselect(
        "👥 Select Gender",
        options=gender_options,
        default=gender_options
    )
    
    # Location filter
    location_options = df['Urban_or_Rural'].unique().tolist()
    selected_locations = st.sidebar.multiselect(
        "🏙️ Select Location Type",
        options=location_options,
        default=location_options
    )
    
    # Apply filters
    filtered_df = df[
        (df['Age'] >= age_range[0]) & 
        (df['Age'] <= age_range[1]) & 
        (df['Gender'].isin(selected_genders)) & 
        (df['Urban_or_Rural'].isin(selected_locations))
    ]
    
    # Check if filtered data is empty
    if filtered_df.empty:
        st.warning("⚠️ No data matches the selected filters. Please adjust your selection.")
        return
    
    # Key Performance Indicators
    st.markdown("## 📊 Key Performance Indicators")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_children = len(filtered_df)
        st.metric(
            label="👶 Total Children Surveyed",
            value=f"{total_children:,}",
            help="Total number of children in the filtered dataset"
        )
    
    with col2:
        avg_screen_time = filtered_df['Avg_Daily_Screen_Time_hr'].mean()
        st.metric(
            label="⏰ Average Daily Screen Time",
            value=f"{avg_screen_time:.2f} hrs",
            help="Mean daily screen time for filtered children"
        )
    
    with col3:
        exceeding_limit = (filtered_df['Exceeded_Recommended_Limit'].sum() / len(filtered_df)) * 100
        st.metric(
            label="⚠️ Exceeding Recommended Limit",
            value=f"{exceeding_limit:.1f}%",
            help="Percentage of children exceeding recommended screen time limits"
        )
    
    st.markdown("---")
    
    # Visualizations
    st.markdown("## 📈 Data Visualizations")
    
    # Row 1: Screen Time Distribution and Device Usage
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 Distribution of Daily Screen Time")
        fig_hist = px.histogram(
            filtered_df,
            x='Avg_Daily_Screen_Time_hr',
            nbins=30,
            title="Daily Screen Time Distribution",
            labels={'Avg_Daily_Screen_Time_hr': 'Daily Screen Time (hours)', 'count': 'Number of Children'},
            color_discrete_sequence=['#1f77b4']
        )
        fig_hist.update_layout(
            showlegend=False,
            height=400
        )
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with col2:
        st.markdown("### 📱 Screen Time by Primary Device")
        device_counts = filtered_df['Primary_Device'].value_counts()
        fig_bar = px.bar(
            x=device_counts.index,
            y=device_counts.values,
            title="Primary Device Usage Distribution",
            labels={'x': 'Primary Device', 'y': 'Number of Children'},
            color=device_counts.values,
            color_continuous_scale='viridis'
        )
        fig_bar.update_layout(
            showlegend=False,
            height=400
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    
    # Row 2: Health Impacts
    st.markdown("### 🏥 Top 5 Health Impacts")
    
    # Process health impacts
    impact_counts = process_health_impacts(filtered_df['Health_Impacts'])
    
    if impact_counts:
        # Get top 5 health impacts
        top_5_impacts = dict(impact_counts.most_common(5))
        
        fig_health = px.bar(
            x=list(top_5_impacts.values()),
            y=list(top_5_impacts.keys()),
            orientation='h',
            title="Most Frequently Reported Health Impacts",
            labels={'x': 'Number of Reports', 'y': 'Health Impact'},
            color=list(top_5_impacts.values()),
            color_continuous_scale='reds'
        )
        fig_health.update_layout(
            showlegend=False,
            height=400,
            yaxis={'categoryorder': 'total ascending'}
        )
        st.plotly_chart(fig_health, use_container_width=True)
    else:
        st.info("No health impacts reported in the filtered data.")
    
    # Row 3: Screen Time by Age and Location
    st.markdown("### 📦 Screen Time by Age and Location")
    
    fig_box = px.box(
        filtered_df,
        x='Age',
        y='Avg_Daily_Screen_Time_hr',
        color='Urban_or_Rural',
        title="Screen Time Distribution by Age and Location Type",
        labels={
            'Age': 'Age (years)',
            'Avg_Daily_Screen_Time_hr': 'Daily Screen Time (hours)',
            'Urban_or_Rural': 'Location Type'
        }
    )
    fig_box.update_layout(height=500)
    st.plotly_chart(fig_box, use_container_width=True)
    
    # Row 4: Interactive Scatter Plot
    st.markdown("### 🎯 Interactive Scatter Plot: Age vs Screen Time")
    
    fig_scatter = px.scatter(
        filtered_df,
        x='Age',
        y='Avg_Daily_Screen_Time_hr',
        color='Gender',
        hover_data={
            'Primary_Device': True,
            'Urban_or_Rural': True,
            'Exceeded_Recommended_Limit': True,
            'Age': True,
            'Avg_Daily_Screen_Time_hr': ':.2f'
        },
        title="Age vs Daily Screen Time (Colored by Gender)",
        labels={
            'Age': 'Age (years)',
            'Avg_Daily_Screen_Time_hr': 'Daily Screen Time (hours)',
            'Gender': 'Gender'
        },
        opacity=0.7
    )
    fig_scatter.update_layout(height=500)
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    # Additional insights section
    st.markdown("---")
    st.markdown("## 💡 Key Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Dataset Overview:**
        - Total children in dataset: {:,}
        - Age range: {} to {} years
        - Locations: Urban and Rural areas
        - Primary devices tracked: Smartphone, Laptop, TV, Tablet
        """.format(
            len(df),
            df['Age'].min(),
            df['Age'].max()
        ))
    
    with col2:
        if not filtered_df.empty:
            avg_by_gender = filtered_df.groupby('Gender')['Avg_Daily_Screen_Time_hr'].mean()
            avg_by_location = filtered_df.groupby('Urban_or_Rural')['Avg_Daily_Screen_Time_hr'].mean()
            
            st.markdown("""
            **Filtered Data Insights:**
            - Average screen time by gender:
              - Male: {:.2f} hours
              - Female: {:.2f} hours
            - Average screen time by location:
              - Urban: {:.2f} hours
              - Rural: {:.2f} hours
            """.format(
                avg_by_gender.get('male', 0),
                avg_by_gender.get('female', 0),
                avg_by_location.get('urban', 0),
                avg_by_location.get('rural', 0)
            ))
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>📱 Indian Kids Screen Time Dashboard | Built with Streamlit & Plotly</p>
        <p>Data visualization for understanding children's digital habits and health impacts</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()