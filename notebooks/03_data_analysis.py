"""
Construction Project Data Analysis Script
Performs comprehensive statistical analysis on construction project data
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Set style for better visualizations
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def load_cleaned_data():
    """Load the cleaned construction dataset"""
    try:
        df = pd.read_csv('../data/cleaned_construction_data.csv')
        # Convert date columns back to datetime
        date_cols = ['start_date', 'completion_date']
        for col in date_cols:
            df[col] = pd.to_datetime(df[col])
        print(f"Cleaned data loaded successfully. Shape: {df.shape}")
        return df
    except FileNotFoundError:
        print("Error: Cleaned data file not found!")
        return None

def descriptive_statistics(df):
    """Generate comprehensive descriptive statistics"""
    print("\n=== DESCRIPTIVE STATISTICS ===")
    
    # Numeric columns statistics
    numeric_cols = ['budget_cost_k', 'actual_cost_k', 'delay_days', 'labor_cost_k', 
                   'material_cost_k', 'cost_overrun_percent', 'planned_duration_days', 
                   'total_duration_days']
    
    print("\nNumeric Columns Summary:")
    print(df[numeric_cols].describe())
    
    # Categorical columns statistics
    categorical_cols = ['project_type', 'location', 'contractor', 'risk_level', 
                       'status', 'overrun_category', 'delay_category']
    
    print("\nCategorical Columns Summary:")
    for col in categorical_cols:
        print(f"\n{col}:")
        print(df[col].value_counts())
        print(f"Mode: {df[col].mode().iloc[0]}")
    
    return df[numeric_cols].describe()

def cost_overrun_analysis(df):
    """Analyze cost overruns in detail"""
    print("\n=== COST OVERRUN ANALYSIS ===")
    
    # Overall cost overrun statistics
    avg_overrun = df['cost_overrun_percent'].mean()
    median_overrun = df['cost_overrun_percent'].median()
    total_overrun_amount = df['cost_overrun_amount_k'].sum()
    
    print(f"Average cost overrun: {avg_overrun:.2f}%")
    print(f"Median cost overrun: {median_overrun:.2f}%")
    print(f"Total overrun amount: ${total_overrun_amount:.0f}K")
    
    # Cost overrun by project type
    print("\nCost Overrun by Project Type:")
    overrun_by_type = df.groupby('project_type')['cost_overrun_percent'].agg(['mean', 'median', 'count'])
    print(overrun_by_type.sort_values('mean', ascending=False))
    
    # Cost overrun by risk level
    print("\nCost Overrun by Risk Level:")
    overrun_by_risk = df.groupby('risk_level')['cost_overrun_percent'].agg(['mean', 'median', 'count'])
    print(overrun_by_risk.sort_values('mean', ascending=False))
    
    # Projects with highest cost overruns
    print("\nTop 5 Projects with Highest Cost Overruns:")
    top_overruns = df.nlargest(5, 'cost_overrun_percent')[['project_id', 'project_name', 'project_type', 
                                                          'budget_cost_k', 'actual_cost_k', 'cost_overrun_percent']]
    print(top_overruns)
    
    # Projects under budget
    under_budget = df[df['cost_overrun_percent'] < 0]
    print(f"\nProjects under budget: {len(under_budget)} ({len(under_budget)/len(df)*100:.1f}%)")
    
    return overrun_by_type, overrun_by_risk

def delay_analysis(df):
    """Analyze project delays in detail"""
    print("\n=== DELAY ANALYSIS ===")
    
    # Overall delay statistics
    avg_delay = df['delay_days'].mean()
    median_delay = df['delay_days'].median()
    max_delay = df['delay_days'].max()
    
    print(f"Average delay: {avg_delay:.1f} days")
    print(f"Median delay: {median_delay:.1f} days")
    print(f"Maximum delay: {max_delay:.1f} days")
    
    # Projects with delays vs no delays
    delayed_projects = df[df['delay_days'] > 0]
    on_time_projects = df[df['delay_days'] <= 0]
    
    print(f"\nProjects with delays: {len(delayed_projects)} ({len(delayed_projects)/len(df)*100:.1f}%)")
    print(f"On-time projects: {len(on_time_projects)} ({len(on_time_projects)/len(df)*100:.1f}%)")
    
    # Delay distribution
    print("\nDelay Category Distribution:")
    delay_dist = df['delay_category'].value_counts()
    print(delay_dist)
    
    # Average delay by project type
    print("\nAverage Delay by Project Type:")
    delay_by_type = df.groupby('project_type')['delay_days'].agg(['mean', 'median', 'count'])
    print(delay_by_type.sort_values('mean', ascending=False))
    
    # Average delay by location
    print("\nAverage Delay by Location:")
    delay_by_location = df.groupby('location')['delay_days'].agg(['mean', 'median', 'count'])
    print(delay_by_location.sort_values('mean', ascending=False))
    
    # Top 5 most delayed projects
    print("\nTop 5 Most Delayed Projects:")
    top_delays = df.nlargest(5, 'delay_days')[['project_id', 'project_name', 'project_type', 
                                               'location', 'delay_days', 'delay_category']]
    print(top_delays)
    
    return delay_by_type, delay_by_location

def correlation_analysis(df):
    """Perform correlation analysis between key variables"""
    print("\n=== CORRELATION ANALYSIS ===")
    
    # Select numeric columns for correlation
    numeric_cols = ['budget_cost_k', 'actual_cost_k', 'delay_days', 'labor_cost_k', 
                   'material_cost_k', 'cost_overrun_percent', 'planned_duration_days', 
                   'total_duration_days']
    
    # Calculate correlation matrix
    correlation_matrix = df[numeric_cols].corr()
    
    print("Correlation Matrix:")
    print(correlation_matrix.round(3))
    
    # Find strongest correlations (excluding self-correlations)
    correlations = []
    for i in range(len(correlation_matrix.columns)):
        for j in range(i+1, len(correlation_matrix.columns)):
            corr_value = correlation_matrix.iloc[i, j]
            correlations.append({
                'Variable1': correlation_matrix.columns[i],
                'Variable2': correlation_matrix.columns[j],
                'Correlation': corr_value
            })
    
    # Sort by absolute correlation value
    correlations_df = pd.DataFrame(correlations)
    correlations_df['Abs_Correlation'] = correlations_df['Correlation'].abs()
    correlations_df = correlations_df.sort_values('Abs_Correlation', ascending=False)
    
    print("\nTop 10 Strongest Correlations:")
    print(correlations_df.head(10))
    
    return correlation_matrix, correlations_df

def trend_analysis(df):
    """Analyze trends over time"""
    print("\n=== TREND ANALYSIS ===")
    
    # Projects by year
    projects_by_year = df.groupby('start_year').size()
    print("\nProjects by Start Year:")
    print(projects_by_year)
    
    # Average cost overruns by year
    overrun_by_year = df.groupby('start_year')['cost_overrun_percent'].mean()
    print("\nAverage Cost Overrun by Year:")
    print(overrun_by_year.round(2))
    
    # Average delays by year
    delay_by_year = df.groupby('start_year')['delay_days'].mean()
    print("\nAverage Delay by Year:")
    print(delay_by_year.round(1))
    
    # Projects by quarter
    projects_by_quarter = df.groupby('start_quarter').size()
    print("\nProjects by Quarter:")
    print(projects_by_quarter)
    
    return projects_by_year, overrun_by_year, delay_by_year

def contractor_performance_analysis(df):
    """Analyze contractor performance"""
    print("\n=== CONTRACTOR PERFORMANCE ANALYSIS ===")
    
    # Exclude 'Unknown' contractor
    contractor_data = df[df['contractor'] != 'Unknown'].copy()
    
    # Performance metrics by contractor
    contractor_stats = contractor_data.groupby('contractor').agg({
        'project_id': 'count',
        'cost_overrun_percent': ['mean', 'median'],
        'delay_days': ['mean', 'median'],
        'budget_cost_k': 'sum',
        'actual_cost_k': 'sum'
    }).round(2)
    
    contractor_stats.columns = ['Project_Count', 'Avg_Overrun_%', 'Median_Overrun_%', 
                               'Avg_Delay_Days', 'Median_Delay_Days', 
                               'Total_Budget_K', 'Total_Actual_K']
    
    contractor_stats['Total_Overrun_K'] = contractor_stats['Total_Actual_K'] - contractor_stats['Total_Budget_K']
    
    print("Contractor Performance Summary:")
    print(contractor_stats.sort_values('Avg_Overrun_%'))
    
    # Best and worst performing contractors
    best_contractor = contractor_stats['Avg_Overrun_%'].idxmin()
    worst_contractor = contractor_stats['Avg_Overrun_%'].idxmax()
    
    print(f"\nBest performing contractor (lowest overrun): {best_contractor}")
    print(f"Worst performing contractor (highest overrun): {worst_contractor}")
    
    return contractor_stats

def risk_analysis(df):
    """Analyze risk factors and their impact"""
    print("\n=== RISK ANALYSIS ===")
    
    # Risk level distribution
    risk_dist = df['risk_level'].value_counts()
    print("Risk Level Distribution:")
    print(risk_dist)
    
    # Impact of risk level on cost and delays
    risk_impact = df.groupby('risk_level').agg({
        'cost_overrun_percent': ['mean', 'median', 'std'],
        'delay_days': ['mean', 'median', 'std'],
        'project_id': 'count'
    }).round(2)
    
    risk_impact.columns = ['Avg_Overrun_%', 'Median_Overrun_%', 'Std_Overrun_%',
                          'Avg_Delay_Days', 'Median_Delay_Days', 'Std_Delay_Days',
                          'Project_Count']
    
    print("\nRisk Impact Analysis:")
    print(risk_impact)
    
    # Risk level by project type
    risk_by_type = pd.crosstab(df['project_type'], df['risk_level'], normalize='index') * 100
    print("\nRisk Level Distribution by Project Type (%):")
    print(risk_by_type.round(1))
    
    return risk_impact, risk_by_type

def generate_summary_insights(df):
    """Generate key business insights"""
    print("\n=== KEY BUSINESS INSIGHTS ===")
    
    insights = []
    
    # Insight 1: Overall performance
    total_projects = len(df)
    avg_overrun = df['cost_overrun_percent'].mean()
    avg_delay = df['delay_days'].mean()
    delayed_pct = (df['delay_days'] > 0).mean() * 100
    
    insights.append(f"1. Overall Performance: Out of {total_projects} projects, {delayed_pct:.1f}% experienced delays with an average delay of {avg_delay:.1f} days and average cost overrun of {avg_overrun:.1f}%")
    
    # Insight 2: Worst performing project type
    worst_type = df.groupby('project_type')['cost_overrun_percent'].mean().idxmax()
    worst_overrun = df.groupby('project_type')['cost_overrun_percent'].mean().max()
    
    insights.append(f"2. Project Type Risk: {worst_type} projects have the highest average cost overruns at {worst_overrun:.1f}%")
    
    # Insight 3: Risk level impact
    high_risk_overrun = df[df['risk_level'] == 'High']['cost_overrun_percent'].mean()
    low_risk_overrun = df[df['risk_level'] == 'Low']['cost_overrun_percent'].mean()
    
    insights.append(f"3. Risk Impact: High-risk projects have {high_risk_overrun/low_risk_overrun:.1f}x higher cost overruns than low-risk projects ({high_risk_overrun:.1f}% vs {low_risk_overrun:.1f}%)")
    
    # Insight 4: Cost vs Delay correlation
    cost_delay_corr = df['cost_overrun_percent'].corr(df['delay_days'])
    
    insights.append(f"4. Cost-Delay Relationship: There is a {cost_delay_corr:.2f} correlation between cost overruns and delays, indicating they often occur together")
    
    # Insight 5: Seasonal patterns
    avg_delay_by_quarter = df.groupby('start_quarter')['delay_days'].mean()
    worst_quarter = avg_delay_by_quarter.idxmax()
    best_quarter = avg_delay_by_quarter.idxmin()
    
    insights.append(f"5. Seasonal Patterns: Projects starting in Q{worst_quarter} have the highest delays ({avg_delay_by_quarter[worst_quarter]:.1f} days) compared to Q{best_quarter} ({avg_delay_by_quarter[best_quarter]:.1f} days)")
    
    # Insight 6: Contractor performance range
    contractor_performance = df[df['contractor'] != 'Unknown'].groupby('contractor')['cost_overrun_percent'].mean()
    performance_range = contractor_performance.max() - contractor_performance.min()
    
    insights.append(f"6. Contractor Variance: There's a {performance_range:.1f}% difference in average cost overruns between best and worst performing contractors")
    
    # Insight 7: Budget size impact
    large_projects = df[df['budget_cost_k'] > df['budget_cost_k'].median()]
    small_projects = df[df['budget_cost_k'] <= df['budget_cost_k'].median()]
    
    large_overrun = large_projects['cost_overrun_percent'].mean()
    small_overrun = small_projects['cost_overrun_percent'].mean()
    
    insights.append(f"7. Project Size Impact: Large projects (budget > ${df['budget_cost_k'].median():.0f}K) have {large_overrun:.1f}% average overruns vs {small_overrun:.1f}% for smaller projects")
    
    for insight in insights:
        print(insight)
    
    return insights

def save_analysis_results(df, insights):
    """Save analysis results to files"""
    # Save summary statistics
    summary_stats = df.describe()
    summary_stats.to_csv('../outputs/summary_statistics.csv')
    
    # Save insights
    with open('../outputs/key_insights.txt', 'w') as f:
        f.write("CONSTRUCTION PROJECT ANALYSIS - KEY INSIGHTS\n")
        f.write("=" * 50 + "\n\n")
        for i, insight in enumerate(insights, 1):
            f.write(f"{insight}\n\n")
    
    print("\nAnalysis results saved to outputs directory")

def main():
    """Main function to execute comprehensive data analysis"""
    print("Starting comprehensive data analysis...")
    
    # Load cleaned data
    df = load_cleaned_data()
    if df is None:
        return
    
    # Perform all analyses
    desc_stats = descriptive_statistics(df)
    overrun_by_type, overrun_by_risk = cost_overrun_analysis(df)
    delay_by_type, delay_by_location = delay_analysis(df)
    corr_matrix, correlations_df = correlation_analysis(df)
    projects_by_year, overrun_by_year, delay_by_year = trend_analysis(df)
    contractor_stats = contractor_performance_analysis(df)
    risk_impact, risk_by_type = risk_analysis(df)
    insights = generate_summary_insights(df)
    
    # Save results
    save_analysis_results(df, insights)
    
    print("\nComprehensive data analysis completed!")
    return df, insights

if __name__ == "__main__":
    analysis_data, key_insights = main()
