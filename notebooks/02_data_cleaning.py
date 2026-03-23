"""
Construction Project Data Cleaning Script
Handles missing values, duplicates, and standardizes data format
"""

import pandas as pd
import numpy as np
from datetime import datetime

def load_data():
    """Load the raw construction data"""
    try:
        df = pd.read_csv('../data/raw_construction_data.csv')
        print(f"Data loaded successfully. Shape: {df.shape}")
        return df
    except FileNotFoundError:
        print("Error: Raw data file not found!")
        return None

def assess_data_quality(df):
    """Assess data quality and identify issues"""
    print("\n=== DATA QUALITY ASSESSMENT ===")
    
    # Basic info
    print(f"Dataset shape: {df.shape}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    # Missing values
    missing_values = df.isnull().sum()
    missing_percentage = (missing_values / len(df)) * 100
    
    print("\nMissing Values:")
    missing_df = pd.DataFrame({
        'Count': missing_values,
        'Percentage': missing_percentage
    })
    print(missing_df[missing_df['Count'] > 0])
    
    # Data types
    print("\nData Types:")
    print(df.dtypes)
    
    # Duplicates
    duplicates = df.duplicated().sum()
    print(f"\nDuplicate rows: {duplicates}")
    
    # Unique values in categorical columns
    categorical_cols = df.select_dtypes(include=['object']).columns
    print("\nUnique values in categorical columns:")
    for col in categorical_cols:
        unique_count = df[col].nunique()
        print(f"{col}: {unique_count} unique values")
    
    return missing_values, duplicates

def clean_data(df):
    """Clean the construction dataset"""
    print("\n=== DATA CLEANING ===")
    
    # Make a copy to avoid modifying original
    df_clean = df.copy()
    
    # 1. Handle missing values
    print("Handling missing values...")
    
    # Check for missing Contractor values
    missing_contractor = df_clean['Contractor'].isnull().sum()
    print(f"Missing Contractor values: {missing_contractor}")
    
    if missing_contractor > 0:
        # Fill missing Contractor with 'Unknown'
        df_clean['Contractor'].fillna('Unknown', inplace=True)
        print("Missing Contractor values filled with 'Unknown'")
    
    # 2. Remove duplicates
    print("\nRemoving duplicates...")
    initial_rows = len(df_clean)
    
    # Check for duplicate Project_ID
    duplicate_projects = df_clean['Project_ID'].duplicated().sum()
    print(f"Duplicate Project_IDs: {duplicate_projects}")
    
    # Remove exact duplicates
    df_clean.drop_duplicates(inplace=True)
    
    final_rows = len(df_clean)
    print(f"Removed {initial_rows - final_rows} duplicate rows")
    
    # 3. Standardize column names
    print("\nStandardizing column names...")
    
    # Convert column names to snake_case
    df_clean.columns = df_clean.columns.str.lower().str.replace(' ', '_')
    
    # 4. Convert date columns to proper datetime format
    print("\nConverting date columns...")
    
    date_columns = ['start_date', 'completion_date']
    for col in date_columns:
        if col in df_clean.columns:
            df_clean[col] = pd.to_datetime(df_clean[col])
            print(f"Converted {col} to datetime")
    
    # 5. Validate data consistency
    print("\nValidating data consistency...")
    
    # Check if completion_date is after start_date
    invalid_dates = (df_clean['completion_date'] < df_clean['start_date']).sum()
    print(f"Projects with completion_date before start_date: {invalid_dates}")
    
    if invalid_dates > 0:
        # Fix invalid dates
        mask = df_clean['completion_date'] < df_clean['start_date']
        df_clean.loc[mask, 'completion_date'] = df_clean.loc[mask, 'start_date'] + pd.to_timedelta(df_clean.loc[mask, 'total_duration_days'], unit='D')
        print("Fixed invalid completion dates")
    
    # 6. Check for negative values in numeric columns
    print("\nChecking for negative values...")
    numeric_cols = ['budget_cost_k', 'actual_cost_k', 'delay_days', 'labor_cost_k', 'material_cost_k']
    
    for col in numeric_cols:
        if col in df_clean.columns:
            negative_count = (df_clean[col] < 0).sum()
            if negative_count > 0:
                print(f"Negative values in {col}: {negative_count}")
                # Set negative values to 0
                df_clean.loc[df_clean[col] < 0, col] = 0
                print(f"Fixed negative values in {col}")
    
    # 7. Create derived columns for analysis
    print("\nCreating derived columns...")
    
    # Cost overrun amount (in thousands)
    df_clean['cost_overrun_amount_k'] = df_clean['actual_cost_k'] - df_clean['budget_cost_k']
    
    # Project duration in months
    df_clean['planned_duration_months'] = df_clean['planned_duration_days'] / 30.44
    df_clean['total_duration_months'] = df_clean['total_duration_days'] / 30.44
    
    # Delay in months
    df_clean['delay_months'] = df_clean['delay_days'] / 30.44
    
    # Cost efficiency ratio (Budget / Actual)
    df_clean['cost_efficiency_ratio'] = df_clean['budget_cost_k'] / df_clean['actual_cost_k']
    
    # Year and Month from start date
    df_clean['start_year'] = df_clean['start_date'].dt.year
    df_clean['start_month'] = df_clean['start_date'].dt.month
    df_clean['start_quarter'] = df_clean['start_date'].dt.quarter
    
    # 8. Categorize cost overruns
    print("\nCategorizing cost overruns...")
    
    def categorize_overrun(overrun_percent):
        if overrun_percent < 0:
            return 'Under Budget'
        elif overrun_percent <= 5:
            return 'On Budget'
        elif overrun_percent <= 15:
            return 'Minor Overrun'
        elif overrun_percent <= 30:
            return 'Moderate Overrun'
        else:
            return 'Major Overrun'
    
    df_clean['overrun_category'] = df_clean['cost_overrun_percent'].apply(categorize_overrun)
    
    # 9. Categorize delays
    print("\nCategorizing delays...")
    
    def categorize_delay(delay_days):
        if delay_days <= 0:
            return 'No Delay'
        elif delay_days <= 30:
            return 'Minor Delay'
        elif delay_days <= 90:
            return 'Moderate Delay'
        elif delay_days <= 180:
            return 'Significant Delay'
        else:
            return 'Major Delay'
    
    df_clean['delay_category'] = df_clean['delay_days'].apply(categorize_delay)
    
    # 10. Final validation
    print("\nFinal validation...")
    
    # Check for any remaining issues
    final_missing = df_clean.isnull().sum().sum()
    final_duplicates = df_clean.duplicated().sum()
    
    print(f"Final missing values: {final_missing}")
    print(f"Final duplicates: {final_duplicates}")
    
    return df_clean

def save_cleaned_data(df):
    """Save the cleaned dataset"""
    output_path = '../data/cleaned_construction_data.csv'
    df.to_csv(output_path, index=False)
    print(f"\nCleaned data saved to: {output_path}")
    
    # Also save as Excel for Power BI
    excel_path = '../data/cleaned_construction_data.xlsx'
    df.to_excel(excel_path, index=False)
    print(f"Cleaned data saved to: {excel_path}")

def generate_cleaning_report(df_original, df_cleaned):
    """Generate a data cleaning report"""
    print("\n=== CLEANING REPORT ===")
    
    print(f"Original dataset shape: {df_original.shape}")
    print(f"Cleaned dataset shape: {df_cleaned.shape}")
    
    print(f"\nOriginal missing values: {df_original.isnull().sum().sum()}")
    print(f"Cleaned missing values: {df_cleaned.isnull().sum().sum()}")
    
    print(f"\nOriginal duplicates: {df_original.duplicated().sum()}")
    print(f"Cleaned duplicates: {df_cleaned.duplicated().sum()}")
    
    print(f"\nColumns added: {len(df_cleaned.columns) - len(df_original.columns)}")
    print(f"New columns: {list(set(df_cleaned.columns) - set(df_original.columns))}")
    
    # Sample of cleaned data
    print("\nSample of cleaned data:")
    print(df_cleaned.head(3))

def main():
    """Main function to execute data cleaning process"""
    print("Starting data cleaning process...")
    
    # Load data
    df = load_data()
    if df is None:
        return
    
    # Assess data quality
    missing_values, duplicates = assess_data_quality(df)
    
    # Clean data
    df_clean = clean_data(df)
    
    # Save cleaned data
    save_cleaned_data(df_clean)
    
    # Generate report
    generate_cleaning_report(df, df_clean)
    
    print("\nData cleaning completed successfully!")
    return df_clean

if __name__ == "__main__":
    cleaned_data = main()
