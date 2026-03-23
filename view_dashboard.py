"""
Interactive Dashboard Viewer
Run this script to see an interactive dashboard of key results
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from IPython.display import display, HTML
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def create_interactive_dashboard():
    """Create an interactive dashboard summary"""
    
    # Load the data
    try:
        df = pd.read_csv('../data/cleaned_construction_data.csv')
        print("✅ Data loaded successfully!")
    except:
        print("❌ Error loading data. Make sure you're in the notebooks directory.")
        return
    
    # Create dashboard layout
    fig = plt.figure(figsize=(20, 16))
    fig.suptitle('🏗️ CONSTRUCTION PROJECT PERFORMANCE DASHBOARD', fontsize=24, fontweight='bold', color='darkblue')
    
    # KPI Cards - Top Row
    plt.subplot(4, 4, 1)
    total_projects = len(df)
    plt.text(0.5, 0.7, f'{total_projects:,}', ha='center', va='center', 
             fontsize=20, fontweight='bold', color='blue')
    plt.text(0.5, 0.3, 'Total Projects', ha='center', va='center', fontsize=12)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    plt.subplot(4, 4, 2)
    avg_overrun = df['cost_overrun_percent'].mean()
    plt.text(0.5, 0.7, f'{avg_overrun:.1f}%', ha='center', va='center', 
             fontsize=20, fontweight='bold', color='red')
    plt.text(0.5, 0.3, 'Avg Cost Overrun', ha='center', va='center', fontsize=12)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    plt.subplot(4, 4, 3)
    avg_delay = df['delay_days'].mean()
    plt.text(0.5, 0.7, f'{avg_delay:.0f}', ha='center', va='center', 
             fontsize=20, fontweight='bold', color='orange')
    plt.text(0.5, 0.3, 'Avg Delay (Days)', ha='center', va='center', fontsize=12)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    plt.subplot(4, 4, 4)
    total_cost = df['actual_cost_k'].sum() / 1000
    plt.text(0.5, 0.7, f'${total_cost:.1f}M', ha='center', va='center', 
             fontsize=20, fontweight='bold', color='green')
    plt.text(0.5, 0.3, 'Total Actual Cost', ha='center', va='center', fontsize=12)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    # Project Type Distribution
    plt.subplot(4, 4, 5)
    type_counts = df['project_type'].value_counts()
    plt.pie(type_counts.values, labels=type_counts.index, autopct='%1.1f%%')
    plt.title('Project Types')
    
    # Risk Level Distribution
    plt.subplot(4, 4, 6)
    risk_counts = df['risk_level'].value_counts()
    colors = ['#e74c3c', '#f39c12', '#2ecc71']
    plt.pie(risk_counts.values, labels=risk_counts.index, autopct='%1.1f%%', colors=colors)
    plt.title('Risk Levels')
    
    # Status Distribution
    plt.subplot(4, 4, 7)
    status_counts = df['status'].value_counts()
    colors = ['#2ecc71', '#f39c12']
    plt.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%', colors=colors)
    plt.title('Project Status')
    
    # Top Locations
    plt.subplot(4, 4, 8)
    top_locations = df['location'].value_counts().head(5)
    sns.barplot(x=top_locations.values, y=top_locations.index, palette='viridis')
    plt.title('Top 5 Locations')
    plt.xlabel('Projects')
    
    # Cost Overrun by Project Type
    plt.subplot(4, 4, 9)
    overrun_by_type = df.groupby('project_type')['cost_overrun_percent'].mean().sort_values()
    sns.barplot(x=overrun_by_type.values, y=overrun_by_type.index, palette='Reds')
    plt.title('Avg Cost Overrun by Type')
    plt.xlabel('Overrun %')
    
    # Delay by Project Type
    plt.subplot(4, 4, 10)
    delay_by_type = df.groupby('project_type')['delay_days'].mean().sort_values()
    sns.barplot(x=delay_by_type.values, y=delay_by_type.index, palette='Oranges')
    plt.title('Avg Delay by Type')
    plt.xlabel('Days')
    
    # Cost Overrun by Risk Level
    plt.subplot(4, 4, 11)
    risk_overrun = df.groupby('risk_level')['cost_overrun_percent'].mean()
    sns.barplot(x=risk_overrun.index, y=risk_overrun.values, palette='Reds')
    plt.title('Cost Overrun by Risk')
    plt.ylabel('Overrun %')
    
    # Delay by Risk Level
    plt.subplot(4, 4, 12)
    risk_delay = df.groupby('risk_level')['delay_days'].mean()
    sns.barplot(x=risk_delay.index, y=risk_delay.values, palette='Oranges')
    plt.title('Delay by Risk')
    plt.ylabel('Days')
    
    # Monthly Trend
    plt.subplot(4, 4, 13)
    df['start_date'] = pd.to_datetime(df['start_date'])
    monthly_trend = df.groupby(df['start_date'].dt.to_period('M')).size()
    monthly_trend.tail(12).plot(kind='line', marker='o')
    plt.title('Monthly Project Trend')
    plt.xlabel('Month')
    plt.ylabel('Projects')
    plt.xticks(rotation=45)
    
    # Cost Overrun Trend
    plt.subplot(4, 4, 14)
    yearly_overrun = df.groupby(df['start_date'].dt.year)['cost_overrun_percent'].mean()
    yearly_overrun.plot(kind='line', marker='s', color='red')
    plt.title('Cost Overrun Trend')
    plt.xlabel('Year')
    plt.ylabel('Overrun %')
    
    # Delay Trend
    plt.subplot(4, 4, 15)
    yearly_delay = df.groupby(df['start_date'].dt.year)['delay_days'].mean()
    yearly_delay.plot(kind='line', marker='^', color='orange')
    plt.title('Delay Trend')
    plt.xlabel('Year')
    plt.ylabel('Days')
    
    # Success Rate
    plt.subplot(4, 4, 16)
    successful_projects = df[(df['cost_overrun_percent'] <= 5) & (df['delay_days'] <= 30)].shape[0]
    success_rate = successful_projects / len(df) * 100
    plt.text(0.5, 0.7, f'{success_rate:.1f}%', ha='center', va='center', 
             fontsize=20, fontweight='bold', color='purple')
    plt.text(0.5, 0.3, 'Success Rate', ha='center', va='center', fontsize=12)
    plt.text(0.5, 0.1, '(≤5% overrun & ≤30 days)', ha='center', va='center', fontsize=8)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    plt.tight_layout()
    plt.savefig('../outputs/interactive_dashboard.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Print key insights
    print("\n" + "="*60)
    print("🎯 KEY INSIGHTS FROM YOUR DASHBOARD")
    print("="*60)
    print(f"📊 Total Projects Analyzed: {total_projects:,}")
    print(f"💰 Average Cost Overrun: {avg_overrun:.1f}%")
    print(f"⏱️ Average Delay: {avg_delay:.0f} days")
    print(f"📈 Total Portfolio Value: ${total_cost:.1f}M")
    print(f"🎯 Overall Success Rate: {success_rate:.1f}%")
    print(f"⚠️ Projects with Delays: {(df['delay_days'] > 0).sum()} ({(df['delay_days'] > 0).mean()*100:.1f}%)")
    print(f"📋 Projects Over Budget: {(df['cost_overrun_percent'] > 0).sum()} ({(df['cost_overrun_percent'] > 0).mean()*100:.1f}%)")
    
    print("\n🏆 Top Performing Project Types:")
    for i, (ptype, overrun) in enumerate(overrun_by_type.head(3).items()):
        delay = delay_by_type[ptype]
        print(f"   {i+1}. {ptype}: {overrun:.1f}% overrun, {delay:.0f} days delay")
    
    print("\n⚠️ Worst Performing Project Types:")
    for i, (ptype, overrun) in enumerate(overrun_by_type.tail(3).items()):
        delay = delay_by_type[ptype]
        print(f"   {i+1}. {ptype}: {overrun:.1f}% overrun, {delay:.0f} days delay")
    
    print("\n📍 Top Locations by Project Count:")
    for i, (location, count) in enumerate(top_locations.head(3).items()):
        print(f"   {i+1}. {location}: {count} projects")
    
    print("\n🎲 Risk Impact Analysis:")
    for risk in ['Low', 'Medium', 'High']:
        if risk in risk_overrun.index:
            print(f"   {risk} Risk: {risk_overrun[risk]:.1f}% overrun, {risk_delay[risk]:.0f} days delay")
    
    print("\n✅ Interactive dashboard saved as: ../outputs/interactive_dashboard.png")
    print("="*60)

if __name__ == "__main__":
    create_interactive_dashboard()
