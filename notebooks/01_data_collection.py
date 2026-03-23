"""
Construction Project Data Collection Script
Generates a realistic construction dataset with 500+ projects
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_construction_dataset(n_projects=550):
    """
    Generate a realistic construction dataset with various project attributes
    """
    np.random.seed(42)
    random.seed(42)
    
    # Project metadata
    project_types = ['Residential', 'Commercial', 'Industrial', 'Infrastructure', 'Renovation']
    locations = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 
                 'San Antonio', 'San Diego', 'Dallas', 'San Jose']
    contractors = ['ABC Construction', 'XYZ Builders', 'Delta Contracting', 'Omega Construction', 
                   'Alpha Builders', 'Beta Construction', 'Gamma Builders', 'Epsilon Contracting']
    
    # Generate base data
    data = {
        'Project_ID': [f'PRJ_{i:04d}' for i in range(1, n_projects + 1)],
        'Project_Name': [f'Project_{i}' for i in range(1, n_projects + 1)],
        'Project_Type': np.random.choice(project_types, n_projects),
        'Location': np.random.choice(locations, n_projects),
        'Contractor': np.random.choice(contractors, n_projects),
    }
    
    # Generate dates
    start_dates = []
    for i in range(n_projects):
        days_from_start = np.random.randint(0, 1095)  # 3 years range
        start_date = datetime(2020, 1, 1) + timedelta(days=days_from_start)
        start_dates.append(start_date)
    
    data['Start_Date'] = start_dates
    
    # Generate project durations and costs
    durations = []
    budget_costs = []
    actual_costs = []
    delay_days = []
    labor_costs = []
    material_costs = []
    risk_levels = []
    
    for i in range(n_projects):
        project_type = data['Project_Type'][i]
        
        # Base duration by project type (in days)
        base_durations = {
            'Residential': np.random.randint(180, 365),
            'Commercial': np.random.randint(365, 730),
            'Industrial': np.random.randint(540, 1095),
            'Infrastructure': np.random.randint(730, 1460),
            'Renovation': np.random.randint(90, 270)
        }
        
        base_duration = base_durations[project_type]
        
        # Add some variation
        duration_variation = np.random.normal(0, 30)
        planned_duration = max(30, int(base_duration + duration_variation))
        durations.append(planned_duration)
        
        # Budget costs (in thousands)
        base_budgets = {
            'Residential': np.random.uniform(500, 2000),
            'Commercial': np.random.uniform(2000, 10000),
            'Industrial': np.random.uniform(5000, 25000),
            'Infrastructure': np.random.uniform(10000, 50000),
            'Renovation': np.random.uniform(100, 1000)
        }
        
        budget_cost = base_budgets[project_type]
        budget_costs.append(budget_cost)
        
        # Risk level affects delays and costs
        risk_prob = np.random.random()
        if risk_prob < 0.2:
            risk_level = 'Low'
            delay_factor = np.random.uniform(0.9, 1.1)
            cost_factor = np.random.uniform(0.95, 1.05)
        elif risk_prob < 0.7:
            risk_level = 'Medium'
            delay_factor = np.random.uniform(1.0, 1.3)
            cost_factor = np.random.uniform(1.0, 1.2)
        else:
            risk_level = 'High'
            delay_factor = np.random.uniform(1.2, 1.8)
            cost_factor = np.random.uniform(1.1, 1.4)
        
        risk_levels.append(risk_level)
        
        # Calculate delays
        if np.random.random() < 0.7:  # 70% of projects have delays
            delay = int(planned_duration * (delay_factor - 1))
            delay_days.append(max(0, delay))
        else:
            delay_days.append(0)
        
        # Calculate actual costs
        actual_cost = budget_cost * cost_factor
        actual_costs.append(actual_cost)
        
        # Split costs into labor and materials
        labor_ratio = np.random.uniform(0.3, 0.5)
        labor_cost = actual_cost * labor_ratio
        material_cost = actual_cost * (1 - labor_ratio)
        
        labor_costs.append(labor_cost)
        material_costs.append(material_cost)
    
    data['Planned_Duration_Days'] = durations
    data['Budget_Cost_K'] = budget_costs
    data['Actual_Cost_K'] = actual_costs
    data['Delay_Days'] = delay_days
    data['Labor_Cost_K'] = labor_costs
    data['Material_Cost_K'] = material_costs
    data['Risk_Level'] = risk_levels
    
    # Calculate derived metrics
    data['Cost_Overrun_Percent'] = [
        ((actual - budget) / budget * 100) if budget > 0 else 0 
        for actual, budget in zip(actual_costs, budget_costs)
    ]
    
    data['Total_Duration_Days'] = [
        planned + delay for planned, delay in zip(durations, delay_days)
    ]
    
    # Add some missing values to make it realistic
    missing_indices = np.random.choice(n_projects, size=int(n_projects * 0.05), replace=False)
    for idx in missing_indices:
        data['Contractor'][idx] = np.nan
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Convert dates
    df['Start_Date'] = pd.to_datetime(df['Start_Date'])
    
    # Add completion dates
    df['Completion_Date'] = df['Start_Date'] + pd.to_timedelta(df['Total_Duration_Days'], unit='D')
    
    # Add project status
    today = datetime.now()
    df['Status'] = df['Completion_Date'].apply(
        lambda x: 'Completed' if x < today else 'In Progress'
    )
    
    return df

def main():
    """Main function to generate and save the dataset"""
    print("Generating construction dataset...")
    
    # Generate dataset
    df = generate_construction_dataset(550)
    
    # Display basic information
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print("\nFirst few rows:")
    print(df.head())
    
    print("\nDataset summary:")
    print(df.describe())
    
    print("\nProject type distribution:")
    print(df['Project_Type'].value_counts())
    
    print("\nRisk level distribution:")
    print(df['Risk_Level'].value_counts())
    
    # Save to CSV
    df.to_csv('../data/raw_construction_data.csv', index=False)
    print(f"\nDataset saved to '../data/raw_construction_data.csv'")
    
    return df

if __name__ == "__main__":
    dataset = main()
