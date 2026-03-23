"""
Construction Project Data Visualization Script
Creates comprehensive visualizations for project analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

# Set style for better visualizations
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

# Create output directory for visualizations
os.makedirs('../outputs/visualizations', exist_ok=True)

def load_data():
    """Load the cleaned construction dataset"""
    try:
        df = pd.read_csv('../data/cleaned_construction_data.csv')
        # Convert date columns back to datetime
        date_cols = ['start_date', 'completion_date']
        for col in date_cols:
            df[col] = pd.to_datetime(df[col])
        print(f"Data loaded successfully. Shape: {df.shape}")
        return df
    except FileNotFoundError:
        print("Error: Cleaned data file not found!")
        return None

def plot_cost_vs_budget_comparison(df):
    """Create cost vs budget comparison visualization"""
    plt.figure(figsize=(12, 8))
    
    # Scatter plot with regression line
    plt.subplot(2, 2, 1)
    sns.scatterplot(data=df, x='budget_cost_k', y='actual_cost_k', 
                    hue='project_type', alpha=0.6, s=50)
    plt.plot([df['budget_cost_k'].min(), df['budget_cost_k'].max()], 
             [df['budget_cost_k'].min(), df['budget_cost_k'].max()], 
             'r--', label='Perfect Budget')
    plt.xlabel('Budget Cost ($K)')
    plt.ylabel('Actual Cost ($K)')
    plt.title('Budget vs Actual Cost by Project Type')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Cost overrun distribution
    plt.subplot(2, 2, 2)
    sns.histplot(df['cost_overrun_percent'], bins=30, kde=True, alpha=0.7)
    plt.axvline(df['cost_overrun_percent'].mean(), color='red', 
                linestyle='--', label=f'Mean: {df["cost_overrun_percent"].mean():.1f}%')
    plt.xlabel('Cost Overrun (%)')
    plt.ylabel('Frequency')
    plt.title('Cost Overrun Distribution')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Cost overrun by project type
    plt.subplot(2, 2, 3)
    overrun_by_type = df.groupby('project_type')['cost_overrun_percent'].mean().sort_values()
    sns.barplot(x=overrun_by_type.values, y=overrun_by_type.index, palette='viridis')
    plt.xlabel('Average Cost Overrun (%)')
    plt.ylabel('Project Type')
    plt.title('Average Cost Overrun by Project Type')
    plt.grid(True, alpha=0.3)
    
    # Overrun categories
    plt.subplot(2, 2, 4)
    overrun_counts = df['overrun_category'].value_counts()
    colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc']
    plt.pie(overrun_counts.values, labels=overrun_counts.index, autopct='%1.1f%%', 
            colors=colors, startangle=90)
    plt.title('Cost Overrun Categories')
    
    plt.tight_layout()
    plt.savefig('../outputs/visualizations/cost_vs_budget_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("Cost vs Budget visualization saved")

def plot_delay_analysis(df):
    """Create delay analysis visualizations"""
    plt.figure(figsize=(15, 10))
    
    # Delay distribution
    plt.subplot(2, 3, 1)
    sns.histplot(df['delay_days'], bins=30, kde=True, alpha=0.7)
    plt.axvline(df['delay_days'].mean(), color='red', 
                linestyle='--', label=f'Mean: {df["delay_days"].mean():.1f} days')
    plt.xlabel('Delay Days')
    plt.ylabel('Frequency')
    plt.title('Delay Distribution')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Average delay by project type
    plt.subplot(2, 3, 2)
    delay_by_type = df.groupby('project_type')['delay_days'].mean().sort_values()
    sns.barplot(x=delay_by_type.values, y=delay_by_type.index, palette='plasma')
    plt.xlabel('Average Delay (Days)')
    plt.ylabel('Project Type')
    plt.title('Average Delay by Project Type')
    plt.grid(True, alpha=0.3)
    
    # Delay by location
    plt.subplot(2, 3, 3)
    delay_by_location = df.groupby('location')['delay_days'].mean().sort_values()
    sns.barplot(x=delay_by_location.values, y=delay_by_location.index, palette='coolwarm')
    plt.xlabel('Average Delay (Days)')
    plt.ylabel('Location')
    plt.title('Average Delay by Location')
    plt.grid(True, alpha=0.3)
    
    # Delay categories
    plt.subplot(2, 3, 4)
    delay_counts = df['delay_category'].value_counts()
    colors = ['#ff6b6b', '#ffd93d', '#6bcf7f', '#4ecdc4', '#95e1d3']
    plt.pie(delay_counts.values, labels=delay_counts.index, autopct='%1.1f%%', 
            colors=colors, startangle=90)
    plt.title('Delay Categories')
    
    # Delay vs Cost Overrun correlation
    plt.subplot(2, 3, 5)
    sns.scatterplot(data=df, x='delay_days', y='cost_overrun_percent', 
                    hue='risk_level', alpha=0.6, s=50)
    plt.xlabel('Delay Days')
    plt.ylabel('Cost Overrun (%)')
    plt.title('Delay vs Cost Overrun')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Projects with/without delays
    plt.subplot(2, 3, 6)
    has_delay = df['delay_days'] > 0
    delay_status = ['Has Delay' if x else 'No Delay' for x in has_delay]
    delay_status_counts = pd.Series(delay_status).value_counts()
    sns.barplot(x=delay_status_counts.index, y=delay_status_counts.values, palette='pastel')
    plt.xlabel('Delay Status')
    plt.ylabel('Number of Projects')
    plt.title('Projects with vs Without Delays')
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../outputs/visualizations/delay_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("Delay analysis visualization saved")

def plot_trends_over_time(df):
    """Create time-based trend visualizations"""
    plt.figure(figsize=(15, 10))
    
    # Projects by month
    plt.subplot(2, 3, 1)
    df['year_month'] = df['start_date'].dt.to_period('M')
    monthly_projects = df.groupby('year_month').size()
    monthly_projects.plot(kind='line', marker='o')
    plt.xlabel('Month')
    plt.ylabel('Number of Projects')
    plt.title('Projects Started by Month')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    # Average cost overrun by year
    plt.subplot(2, 3, 2)
    yearly_overrun = df.groupby(df['start_date'].dt.year)['cost_overrun_percent'].mean()
    yearly_overrun.plot(kind='line', marker='s', color='red')
    plt.xlabel('Year')
    plt.ylabel('Average Cost Overrun (%)')
    plt.title('Average Cost Overrun by Year')
    plt.grid(True, alpha=0.3)
    
    # Average delay by year
    plt.subplot(2, 3, 3)
    yearly_delay = df.groupby(df['start_date'].dt.year)['delay_days'].mean()
    yearly_delay.plot(kind='line', marker='^', color='orange')
    plt.xlabel('Year')
    plt.ylabel('Average Delay (Days)')
    plt.title('Average Delay by Year')
    plt.grid(True, alpha=0.3)
    
    # Seasonal patterns
    plt.subplot(2, 3, 4)
    df['season'] = df['start_date'].dt.month.map({12: 'Winter', 1: 'Winter', 2: 'Winter',
                                                   3: 'Spring', 4: 'Spring', 5: 'Spring',
                                                   6: 'Summer', 7: 'Summer', 8: 'Summer',
                                                   9: 'Fall', 10: 'Fall', 11: 'Fall'})
    seasonal_overrun = df.groupby('season')['cost_overrun_percent'].mean()
    sns.barplot(x=seasonal_overrun.index, y=seasonal_overrun.values, palette='cool')
    plt.xlabel('Season')
    plt.ylabel('Average Cost Overrun (%)')
    plt.title('Cost Overrun by Season')
    plt.grid(True, alpha=0.3)
    
    # Quarterly trends
    plt.subplot(2, 3, 5)
    quarterly_projects = df.groupby('start_quarter').size()
    quarter_labels = ['Q1', 'Q2', 'Q3', 'Q4']
    sns.barplot(x=quarter_labels, y=quarterly_projects.values, palette='viridis')
    plt.xlabel('Quarter')
    plt.ylabel('Number of Projects')
    plt.title('Projects by Quarter')
    plt.grid(True, alpha=0.3)
    
    # Total budget by year
    plt.subplot(2, 3, 6)
    yearly_budget = df.groupby(df['start_date'].dt.year)['budget_cost_k'].sum()
    yearly_actual = df.groupby(df['start_date'].dt.year)['actual_cost_k'].sum()
    
    x = range(len(yearly_budget.index))
    width = 0.35
    
    plt.bar([i - width/2 for i in x], yearly_budget.values, width, label='Budget', alpha=0.7)
    plt.bar([i + width/2 for i in x], yearly_actual.values, width, label='Actual', alpha=0.7)
    plt.xlabel('Year')
    plt.ylabel('Total Cost ($K)')
    plt.title('Total Budget vs Actual Cost by Year')
    plt.xticks(x, yearly_budget.index)
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../outputs/visualizations/trends_over_time.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("Trends over time visualization saved")

def plot_risk_and_contractor_analysis(df):
    """Create risk and contractor performance visualizations"""
    plt.figure(figsize=(15, 10))
    
    # Risk level distribution
    plt.subplot(2, 3, 1)
    risk_counts = df['risk_level'].value_counts()
    colors = ['#ff6b6b', '#ffd93d', '#6bcf7f']
    plt.pie(risk_counts.values, labels=risk_counts.index, autopct='%1.1f%%', 
            colors=colors, startangle=90)
    plt.title('Risk Level Distribution')
    
    # Cost overrun by risk level
    plt.subplot(2, 3, 2)
    risk_overrun = df.groupby('risk_level')['cost_overrun_percent'].mean()
    sns.barplot(x=risk_overrun.index, y=risk_overrun.values, palette='Reds')
    plt.xlabel('Risk Level')
    plt.ylabel('Average Cost Overrun (%)')
    plt.title('Cost Overrun by Risk Level')
    plt.grid(True, alpha=0.3)
    
    # Delay by risk level
    plt.subplot(2, 3, 3)
    risk_delay = df.groupby('risk_level')['delay_days'].mean()
    sns.barplot(x=risk_delay.index, y=risk_delay.values, palette='Oranges')
    plt.xlabel('Risk Level')
    plt.ylabel('Average Delay (Days)')
    plt.title('Delay by Risk Level')
    plt.grid(True, alpha=0.3)
    
    # Contractor performance (excluding 'Unknown')
    plt.subplot(2, 3, 4)
    contractor_data = df[df['contractor'] != 'Unknown'].copy()
    contractor_overrun = contractor_data.groupby('contractor')['cost_overrun_percent'].mean().sort_values()
    sns.barplot(x=contractor_overrun.values, y=contractor_overrun.index, palette='coolwarm')
    plt.xlabel('Average Cost Overrun (%)')
    plt.ylabel('Contractor')
    plt.title('Contractor Performance (Cost Overrun)')
    plt.grid(True, alpha=0.3)
    
    # Contractor delay performance
    plt.subplot(2, 3, 5)
    contractor_delay = contractor_data.groupby('contractor')['delay_days'].mean().sort_values()
    sns.barplot(x=contractor_delay.values, y=contractor_delay.index, palette='viridis')
    plt.xlabel('Average Delay (Days)')
    plt.ylabel('Contractor')
    plt.title('Contractor Performance (Delay)')
    plt.grid(True, alpha=0.3)
    
    # Risk level by project type
    plt.subplot(2, 3, 6)
    risk_by_type = pd.crosstab(df['project_type'], df['risk_level'], normalize='index') * 100
    risk_by_type.plot(kind='bar', stacked=True, colormap='Set3')
    plt.xlabel('Project Type')
    plt.ylabel('Percentage (%)')
    plt.title('Risk Level Distribution by Project Type')
    plt.legend(title='Risk Level')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../outputs/visualizations/risk_and_contractor_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("Risk and contractor analysis visualization saved")

def plot_correlation_heatmap(df):
    """Create correlation heatmap"""
    plt.figure(figsize=(12, 8))
    
    # Select numeric columns for correlation
    numeric_cols = ['budget_cost_k', 'actual_cost_k', 'delay_days', 'labor_cost_k', 
                   'material_cost_k', 'cost_overrun_percent', 'planned_duration_days', 
                   'total_duration_days']
    
    # Calculate correlation matrix
    corr_matrix = df[numeric_cols].corr()
    
    # Create heatmap
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, 
                square=True, fmt='.2f', cbar_kws={'shrink': 0.8})
    plt.title('Correlation Matrix of Key Variables')
    plt.tight_layout()
    plt.savefig('../outputs/visualizations/correlation_heatmap.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("Correlation heatmap saved")

def plot_project_size_analysis(df):
    """Create project size analysis visualizations"""
    plt.figure(figsize=(15, 8))
    
    # Create budget categories
    df['budget_category'] = pd.cut(df['budget_cost_k'], 
                                  bins=[0, 1000, 5000, 15000, float('inf')],
                                  labels=['Small (<$1M)', 'Medium ($1M-$5M)', 
                                         'Large ($5M-$15M)', 'Very Large (>$15M)'])
    
    # Performance by budget size
    plt.subplot(2, 3, 1)
    budget_overrun = df.groupby('budget_category')['cost_overrun_percent'].mean()
    sns.barplot(x=budget_overrun.index, y=budget_overrun.values, palette='Blues')
    plt.xlabel('Budget Category')
    plt.ylabel('Average Cost Overrun (%)')
    plt.title('Cost Overrun by Budget Size')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    # Delay by budget size
    plt.subplot(2, 3, 2)
    budget_delay = df.groupby('budget_category')['delay_days'].mean()
    sns.barplot(x=budget_delay.index, y=budget_delay.values, palette='Reds')
    plt.xlabel('Budget Category')
    plt.ylabel('Average Delay (Days)')
    plt.title('Delay by Budget Size')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    # Project count by budget size
    plt.subplot(2, 3, 3)
    budget_count = df['budget_category'].value_counts()
    sns.barplot(x=budget_count.index, y=budget_count.values, palette='Greens')
    plt.xlabel('Budget Category')
    plt.ylabel('Number of Projects')
    plt.title('Project Count by Budget Size')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    # Duration vs Budget
    plt.subplot(2, 3, 4)
    sns.scatterplot(data=df, x='budget_cost_k', y='total_duration_days', 
                    hue='project_type', alpha=0.6, s=50)
    plt.xlabel('Budget Cost ($K)')
    plt.ylabel('Total Duration (Days)')
    plt.title('Duration vs Budget')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Cost efficiency by budget size
    plt.subplot(2, 3, 5)
    budget_efficiency = df.groupby('budget_category')['cost_efficiency_ratio'].mean()
    sns.barplot(x=budget_efficiency.index, y=budget_efficiency.values, palette='Purples')
    plt.xlabel('Budget Category')
    plt.ylabel('Average Cost Efficiency Ratio')
    plt.title('Cost Efficiency by Budget Size')
    plt.axhline(y=1, color='red', linestyle='--', label='Perfect Efficiency')
    plt.legend()
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    # Labor vs Material cost ratio
    plt.subplot(2, 3, 6)
    df['labor_ratio'] = df['labor_cost_k'] / df['actual_cost_k']
    sns.boxplot(data=df, x='budget_category', y='labor_ratio', palette='Set2')
    plt.xlabel('Budget Category')
    plt.ylabel('Labor Cost Ratio')
    plt.title('Labor Cost Ratio by Budget Size')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../outputs/visualizations/project_size_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("Project size analysis visualization saved")

def create_dashboard_summary(df):
    """Create a dashboard summary with key metrics"""
    plt.figure(figsize=(16, 12))
    
    # Title
    plt.suptitle('Construction Project Performance Dashboard', fontsize=20, fontweight='bold')
    
    # Key KPIs
    plt.subplot(3, 4, 1)
    total_projects = len(df)
    plt.text(0.5, 0.7, f'{total_projects:,}', ha='center', va='center', 
             fontsize=24, fontweight='bold', color='blue')
    plt.text(0.5, 0.3, 'Total Projects', ha='center', va='center', fontsize=12)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    plt.subplot(3, 4, 2)
    avg_overrun = df['cost_overrun_percent'].mean()
    plt.text(0.5, 0.7, f'{avg_overrun:.1f}%', ha='center', va='center', 
             fontsize=24, fontweight='bold', color='red')
    plt.text(0.5, 0.3, 'Avg Cost Overrun', ha='center', va='center', fontsize=12)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    plt.subplot(3, 4, 3)
    avg_delay = df['delay_days'].mean()
    plt.text(0.5, 0.7, f'{avg_delay:.0f}', ha='center', va='center', 
             fontsize=24, fontweight='bold', color='orange')
    plt.text(0.5, 0.3, 'Avg Delay (Days)', ha='center', va='center', fontsize=12)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    plt.subplot(3, 4, 4)
    total_cost = df['actual_cost_k'].sum() / 1000  # Convert to millions
    plt.text(0.5, 0.7, f'${total_cost:.1f}M', ha='center', va='center', 
             fontsize=24, fontweight='bold', color='green')
    plt.text(0.5, 0.3, 'Total Actual Cost', ha='center', va='center', fontsize=12)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    # Project type distribution
    plt.subplot(3, 4, 5)
    type_counts = df['project_type'].value_counts()
    plt.pie(type_counts.values, labels=type_counts.index, autopct='%1.1f%%')
    plt.title('Project Types')
    
    # Status distribution
    plt.subplot(3, 4, 6)
    status_counts = df['status'].value_counts()
    colors = ['#2ecc71', '#f39c12']
    plt.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%', colors=colors)
    plt.title('Project Status')
    
    # Risk level distribution
    plt.subplot(3, 4, 7)
    risk_counts = df['risk_level'].value_counts()
    colors = ['#e74c3c', '#f39c12', '#2ecc71']
    plt.pie(risk_counts.values, labels=risk_counts.index, autopct='%1.1f%%', colors=colors)
    plt.title('Risk Levels')
    
    # Top locations
    plt.subplot(3, 4, 8)
    top_locations = df['location'].value_counts().head(5)
    sns.barplot(x=top_locations.values, y=top_locations.index, palette='viridis')
    plt.title('Top 5 Locations')
    plt.xlabel('Projects')
    
    # Monthly trend
    plt.subplot(3, 4, 9)
    monthly_trend = df.groupby(df['start_date'].dt.to_period('M')).size()
    monthly_trend.tail(12).plot(kind='line', marker='o')
    plt.title('Monthly Project Trend')
    plt.xlabel('Month')
    plt.ylabel('Projects')
    plt.xticks(rotation=45)
    
    # Cost overrun trend
    plt.subplot(3, 4, 10)
    yearly_overrun = df.groupby(df['start_date'].dt.year)['cost_overrun_percent'].mean()
    yearly_overrun.plot(kind='line', marker='s', color='red')
    plt.title('Cost Overrun Trend')
    plt.xlabel('Year')
    plt.ylabel('Overrun %')
    
    # Delay trend
    plt.subplot(3, 4, 11)
    yearly_delay = df.groupby(df['start_date'].dt.year)['delay_days'].mean()
    yearly_delay.plot(kind='line', marker='^', color='orange')
    plt.title('Delay Trend')
    plt.xlabel('Year')
    plt.ylabel('Days')
    
    # Performance score
    plt.subplot(3, 4, 12)
    successful_projects = df[(df['cost_overrun_percent'] <= 5) & (df['delay_days'] <= 30)].shape[0]
    success_rate = successful_projects / len(df) * 100
    plt.text(0.5, 0.7, f'{success_rate:.1f}%', ha='center', va='center', 
             fontsize=24, fontweight='bold', color='purple')
    plt.text(0.5, 0.3, 'Success Rate', ha='center', va='center', fontsize=12)
    plt.text(0.5, 0.1, '(≤5% overrun & ≤30 days)', ha='center', va='center', fontsize=8)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    plt.tight_layout()
    plt.savefig('../outputs/visualizations/dashboard_summary.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("Dashboard summary visualization saved")

def main():
    """Main function to create all visualizations"""
    print("Creating data visualizations...")
    
    # Load data
    df = load_data()
    if df is None:
        return
    
    print(f"Creating visualizations for {len(df)} projects...")
    
    # Create all visualizations
    plot_cost_vs_budget_comparison(df)
    plot_delay_analysis(df)
    plot_trends_over_time(df)
    plot_risk_and_contractor_analysis(df)
    plot_correlation_heatmap(df)
    plot_project_size_analysis(df)
    create_dashboard_summary(df)
    
    print("\nAll visualizations created successfully!")
    print("Visualizations saved in: ../outputs/visualizations/")
    
    # List created files
    import os
    viz_files = [f for f in os.listdir('../outputs/visualizations') if f.endswith('.png')]
    print(f"Created {len(viz_files)} visualization files:")
    for file in viz_files:
        print(f"  - {file}")

if __name__ == "__main__":
    main()
