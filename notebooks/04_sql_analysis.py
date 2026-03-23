"""
SQL Analysis Script for Construction Project Data
Generates SQL database and executes analytical queries
"""

import pandas as pd
import sqlite3

def create_sql_database():
    """Create SQLite database from cleaned data"""
    print("Creating SQL database...")
    
    # Load cleaned data
    try:
        df = pd.read_csv('../data/cleaned_construction_data.csv')
        print(f"Data loaded successfully. Shape: {df.shape}")
    except FileNotFoundError:
        print("Error: Cleaned data file not found!")
        return None, None
    
    # Create SQLite database
    conn = sqlite3.connect('../data/construction_projects.db')
    
    # Load data to database
    df.to_sql('construction_projects', conn, if_exists='replace', index=False)
    
    print("Database created successfully: construction_projects.db")
    
    return conn, df

def execute_sql_query(conn, query, description):
    """Execute a SQL query and return results"""
    print(f"\n=== {description} ===")
    print(f"Query:\n{query}")
    
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        
        # Get column names
        column_names = [description[0] for description in cursor.description]
        
        # Convert to DataFrame for better display
        df_result = pd.DataFrame(rows, columns=column_names)
        
        print(f"Results ({len(df_result)} rows):")
        print(df_result)
        
        return df_result
    except Exception as e:
        print(f"Error executing query: {e}")
        return None

def sql_queries_analysis(conn):
    """Execute comprehensive SQL queries"""
    
    queries = [
        # Query 1: Top 5 highest cost projects
        {
            'query': '''
            SELECT 
                project_id,
                project_name,
                project_type,
                location,
                budget_cost_k,
                actual_cost_k,
                cost_overrun_percent,
                cost_overrun_amount_k
            FROM construction_projects
            ORDER BY actual_cost_k DESC
            LIMIT 5;
            ''',
            'description': 'Top 5 Highest Cost Projects'
        },
        
        # Query 2: Top 5 projects with highest cost overruns
        {
            'query': '''
            SELECT 
                project_id,
                project_name,
                project_type,
                location,
                budget_cost_k,
                actual_cost_k,
                cost_overrun_percent,
                cost_overrun_amount_k,
                risk_level
            FROM construction_projects
            ORDER BY cost_overrun_percent DESC
            LIMIT 5;
            ''',
            'description': 'Top 5 Projects with Highest Cost Overruns'
        },
        
        # Query 3: Monthly project trends
        {
            'query': '''
            SELECT 
                strftime('%Y-%m', start_date) AS month_year,
                COUNT(*) AS project_count,
                AVG(budget_cost_k) AS avg_budget_k,
                AVG(actual_cost_k) AS avg_actual_k,
                AVG(cost_overrun_percent) AS avg_overrun_percent,
                AVG(delay_days) AS avg_delay_days
            FROM construction_projects
            GROUP BY strftime('%Y-%m', start_date)
            ORDER BY month_year;
            ''',
            'description': 'Monthly Project Trends'
        },
        
        # Query 4: Average delay by location
        {
            'query': '''
            SELECT 
                location,
                COUNT(*) AS project_count,
                AVG(delay_days) AS avg_delay_days,
                MAX(delay_days) AS max_delay_days,
                MIN(delay_days) AS min_delay_days,
                AVG(cost_overrun_percent) AS avg_cost_overrun_percent,
                COUNT(CASE WHEN delay_days > 0 THEN 1 END) AS delayed_projects,
                ROUND(COUNT(CASE WHEN delay_days > 0 THEN 1 END) * 100.0 / COUNT(*), 2) AS delay_percentage
            FROM construction_projects
            GROUP BY location
            ORDER BY avg_delay_days DESC;
            ''',
            'description': 'Average Delay by Location'
        },
        
        # Query 5: Project performance by type
        {
            'query': '''
            SELECT 
                project_type,
                COUNT(*) AS project_count,
                AVG(budget_cost_k) AS avg_budget_k,
                AVG(actual_cost_k) AS avg_actual_k,
                AVG(cost_overrun_percent) AS avg_overrun_percent,
                AVG(delay_days) AS avg_delay_days,
                AVG(planned_duration_days) AS avg_planned_duration,
                AVG(total_duration_days) AS avg_actual_duration,
                SUM(CASE WHEN cost_overrun_percent > 0 THEN 1 END) AS projects_with_overrun,
                ROUND(SUM(CASE WHEN cost_overrun_percent > 0 THEN 1 END) * 100.0 / COUNT(*), 2) AS overrun_percentage
            FROM construction_projects
            GROUP BY project_type
            ORDER BY avg_overrun_percent DESC;
            ''',
            'description': 'Project Performance by Type'
        },
        
        # Query 6: Contractor performance ranking
        {
            'query': '''
            SELECT 
                contractor,
                COUNT(*) AS project_count,
                AVG(cost_overrun_percent) AS avg_overrun_percent,
                AVG(delay_days) AS avg_delay_days,
                SUM(budget_cost_k) AS total_budget_k,
                SUM(actual_cost_k) AS total_actual_k,
                (SUM(actual_cost_k) - SUM(budget_cost_k)) AS total_overrun_k,
                ROUND(AVG(cost_overrun_percent), 2) AS performance_score
            FROM construction_projects
            WHERE contractor != 'Unknown'
            GROUP BY contractor
            ORDER BY avg_overrun_percent ASC;
            ''',
            'description': 'Contractor Performance Ranking'
        },
        
        # Query 7: Risk analysis
        {
            'query': '''
            SELECT 
                risk_level,
                COUNT(*) AS project_count,
                AVG(cost_overrun_percent) AS avg_cost_overrun,
                AVG(delay_days) AS avg_delay_days,
                MAX(cost_overrun_percent) AS max_overrun,
                MAX(delay_days) AS max_delay,
                COUNT(CASE WHEN cost_overrun_percent > 20 THEN 1 END) AS high_overrun_projects,
                COUNT(CASE WHEN delay_days > 100 THEN 1 END) AS high_delay_projects
            FROM construction_projects
            GROUP BY risk_level
            ORDER BY avg_cost_overrun DESC;
            ''',
            'description': 'Risk Level Impact Analysis'
        },
        
        # Query 8: Seasonal analysis
        {
            'query': '''
            SELECT 
                CASE 
                    WHEN CAST(strftime('%m', start_date) AS INTEGER) IN (12, 1, 2) THEN 'Winter'
                    WHEN CAST(strftime('%m', start_date) AS INTEGER) IN (3, 4, 5) THEN 'Spring'
                    WHEN CAST(strftime('%m', start_date) AS INTEGER) IN (6, 7, 8) THEN 'Summer'
                    ELSE 'Fall'
                END AS season,
                COUNT(*) AS project_count,
                AVG(cost_overrun_percent) AS avg_overrun_percent,
                AVG(delay_days) AS avg_delay_days,
                AVG(budget_cost_k) AS avg_budget_k
            FROM construction_projects
            GROUP BY season
            ORDER BY avg_delay_days DESC;
            ''',
            'description': 'Seasonal Performance Analysis'
        },
        
        # Query 9: Budget vs Actual cost comparison
        {
            'query': '''
            SELECT 
                CASE 
                    WHEN budget_cost_k < 1000 THEN 'Small (<$1M)'
                    WHEN budget_cost_k < 5000 THEN 'Medium ($1M-$5M)'
                    WHEN budget_cost_k < 15000 THEN 'Large ($5M-$15M)'
                    ELSE 'Very Large (>$15M)'
                END AS budget_category,
                COUNT(*) AS project_count,
                AVG(cost_overrun_percent) AS avg_overrun_percent,
                AVG(delay_days) AS avg_delay_days,
                AVG(budget_cost_k) AS avg_budget_k,
                AVG(actual_cost_k) AS avg_actual_k
            FROM construction_projects
            GROUP BY budget_category
            ORDER BY avg_budget_k;
            ''',
            'description': 'Budget Size Impact Analysis'
        },
        
        # Query 10: Duplicate project detection
        {
            'query': '''
            SELECT 
                project_name,
                project_type,
                location,
                COUNT(*) AS duplicate_count,
                GROUP_CONCAT(project_id) AS project_ids
            FROM construction_projects
            GROUP BY project_name, project_type, location
            HAVING COUNT(*) > 1
            ORDER BY duplicate_count DESC;
            ''',
            'description': 'Duplicate Project Detection'
        }
    ]
    
    results = {}
    
    for query_info in queries:
        result = execute_sql_query(conn, query_info['query'], query_info['description'])
        results[query_info['description']] = result
    
    return results

def advanced_sql_queries(conn):
    """Execute advanced SQL queries for deeper insights"""
    
    print("\n" + "="*60)
    print("ADVANCED SQL ANALYSIS")
    print("="*60)
    
    advanced_queries = [
        # Query 11: Correlation analysis using SQL
        {
            'query': '''
            SELECT 
                project_type,
                AVG(CASE WHEN delay_days > 0 THEN cost_overrun_percent ELSE NULL END) AS overrun_with_delay,
                AVG(CASE WHEN delay_days = 0 THEN cost_overrun_percent ELSE NULL END) overrun_without_delay,
                COUNT(CASE WHEN delay_days > 0 THEN 1 END) AS delayed_projects,
                COUNT(CASE WHEN delay_days = 0 THEN 1 END) AS on_time_projects
            FROM construction_projects
            GROUP BY project_type
            ORDER BY overrun_with_delay DESC;
            ''',
            'description': 'Delay Impact on Cost Overruns by Project Type'
        },
        
        # Query 12: Year-over-year performance
        {
            'query': '''
            SELECT 
                strftime('%Y', start_date) AS year,
                COUNT(*) AS project_count,
                AVG(cost_overrun_percent) AS avg_overrun_percent,
                AVG(delay_days) AS avg_delay_days,
                SUM(budget_cost_k) AS total_budget_k,
                SUM(actual_cost_k) AS total_actual_k,
                LAG(AVG(cost_overrun_percent)) OVER (ORDER BY strftime('%Y', start_date)) AS prev_year_overrun,
                (AVG(cost_overrun_percent) - LAG(AVG(cost_overrun_percent)) OVER (ORDER BY strftime('%Y', start_date))) AS overrun_change
            FROM construction_projects
            GROUP BY strftime('%Y', start_date)
            ORDER BY year;
            ''',
            'description': 'Year-over-Year Performance Trends'
        },
        
        # Query 13: Top performing locations
        {
            'query': '''
            SELECT 
                location,
                COUNT(*) AS project_count,
                AVG(cost_overrun_percent) AS avg_overrun_percent,
                AVG(delay_days) AS avg_delay_days,
                COUNT(CASE WHEN cost_overrun_percent <= 5 AND delay_days <= 30 THEN 1 END) AS successful_projects,
                ROUND(COUNT(CASE WHEN cost_overrun_percent <= 5 AND delay_days <= 30 THEN 1 END) * 100.0 / COUNT(*), 2) AS success_rate
            FROM construction_projects
            GROUP BY location
            HAVING project_count >= 10
            ORDER BY success_rate DESC, avg_overrun_percent ASC;
            ''',
            'description': 'Best Performing Locations'
        }
    ]
    
    results = {}
    
    for query_info in advanced_queries:
        result = execute_sql_query(conn, query_info['query'], query_info['description'])
        results[query_info['description']] = result
    
    return results

def save_sql_queries():
    """Save all SQL queries to a file for reference"""
    sql_content = """-- Construction Project Analysis SQL Queries
-- This file contains all SQL queries used in the analysis

-- 1. Top 5 Highest Cost Projects
SELECT 
    project_id,
    project_name,
    project_type,
    location,
    budget_cost_k,
    actual_cost_k,
    cost_overrun_percent,
    cost_overrun_amount_k
FROM construction_projects
ORDER BY actual_cost_k DESC
LIMIT 5;

-- 2. Top 5 Projects with Highest Cost Overruns
SELECT 
    project_id,
    project_name,
    project_type,
    location,
    budget_cost_k,
    actual_cost_k,
    cost_overrun_percent,
    cost_overrun_amount_k,
    risk_level
FROM construction_projects
ORDER BY cost_overrun_percent DESC
LIMIT 5;

-- 3. Monthly Project Trends
SELECT 
    strftime('%Y-%m', start_date) AS month_year,
    COUNT(*) AS project_count,
    AVG(budget_cost_k) AS avg_budget_k,
    AVG(actual_cost_k) AS avg_actual_k,
    AVG(cost_overrun_percent) AS avg_overrun_percent,
    AVG(delay_days) AS avg_delay_days
FROM construction_projects
GROUP BY strftime('%Y-%m', start_date)
ORDER BY month_year;

-- 4. Average Delay by Location
SELECT 
    location,
    COUNT(*) AS project_count,
    AVG(delay_days) AS avg_delay_days,
    MAX(delay_days) AS max_delay_days,
    MIN(delay_days) AS min_delay_days,
    AVG(cost_overrun_percent) AS avg_cost_overrun_percent,
    COUNT(CASE WHEN delay_days > 0 THEN 1 END) AS delayed_projects,
    ROUND(COUNT(CASE WHEN delay_days > 0 THEN 1 END) * 100.0 / COUNT(*), 2) AS delay_percentage
FROM construction_projects
GROUP BY location
ORDER BY avg_delay_days DESC;

-- 5. Project Performance by Type
SELECT 
    project_type,
    COUNT(*) AS project_count,
    AVG(budget_cost_k) AS avg_budget_k,
    AVG(actual_cost_k) AS avg_actual_k,
    AVG(cost_overrun_percent) AS avg_overrun_percent,
    AVG(delay_days) AS avg_delay_days,
    AVG(planned_duration_days) AS avg_planned_duration,
    AVG(total_duration_days) AS avg_actual_duration,
    SUM(CASE WHEN cost_overrun_percent > 0 THEN 1 END) AS projects_with_overrun,
    ROUND(SUM(CASE WHEN cost_overrun_percent > 0 THEN 1 END) * 100.0 / COUNT(*), 2) AS overrun_percentage
FROM construction_projects
GROUP BY project_type
ORDER BY avg_overrun_percent DESC;

-- 6. Contractor Performance Ranking
SELECT 
    contractor,
    COUNT(*) AS project_count,
    AVG(cost_overrun_percent) AS avg_overrun_percent,
    AVG(delay_days) AS avg_delay_days,
    SUM(budget_cost_k) AS total_budget_k,
    SUM(actual_cost_k) AS total_actual_k,
    (SUM(actual_cost_k) - SUM(budget_cost_k)) AS total_overrun_k,
    ROUND(AVG(cost_overrun_percent), 2) AS performance_score
FROM construction_projects
WHERE contractor != 'Unknown'
GROUP BY contractor
ORDER BY avg_overrun_percent ASC;

-- 7. Risk Level Impact Analysis
SELECT 
    risk_level,
    COUNT(*) AS project_count,
    AVG(cost_overrun_percent) AS avg_cost_overrun,
    AVG(delay_days) AS avg_delay_days,
    MAX(cost_overrun_percent) AS max_overrun,
    MAX(delay_days) AS max_delay,
    COUNT(CASE WHEN cost_overrun_percent > 20 THEN 1 END) AS high_overrun_projects,
    COUNT(CASE WHEN delay_days > 100 THEN 1 END) AS high_delay_projects
FROM construction_projects
GROUP BY risk_level
ORDER BY avg_cost_overrun DESC;

-- 8. Seasonal Performance Analysis
SELECT 
    CASE 
        WHEN CAST(strftime('%m', start_date) AS INTEGER) IN (12, 1, 2) THEN 'Winter'
        WHEN CAST(strftime('%m', start_date) AS INTEGER) IN (3, 4, 5) THEN 'Spring'
        WHEN CAST(strftime('%m', start_date) AS INTEGER) IN (6, 7, 8) THEN 'Summer'
        ELSE 'Fall'
    END AS season,
    COUNT(*) AS project_count,
    AVG(cost_overrun_percent) AS avg_overrun_percent,
    AVG(delay_days) AS avg_delay_days,
    AVG(budget_cost_k) AS avg_budget_k
FROM construction_projects
GROUP BY season
ORDER BY avg_delay_days DESC;

-- 9. Budget Size Impact Analysis
SELECT 
    CASE 
        WHEN budget_cost_k < 1000 THEN 'Small (<$1M)'
        WHEN budget_cost_k < 5000 THEN 'Medium ($1M-$5M)'
        WHEN budget_cost_k < 15000 THEN 'Large ($5M-$15M)'
        ELSE 'Very Large (>$15M)'
    END AS budget_category,
    COUNT(*) AS project_count,
    AVG(cost_overrun_percent) AS avg_overrun_percent,
    AVG(delay_days) AS avg_delay_days,
    AVG(budget_cost_k) AS avg_budget_k,
    AVG(actual_cost_k) AS avg_actual_k
FROM construction_projects
GROUP BY budget_category
ORDER BY avg_budget_k;

-- 10. Duplicate Project Detection
SELECT 
    project_name,
    project_type,
    location,
    COUNT(*) AS duplicate_count,
    GROUP_CONCAT(project_id) AS project_ids
FROM construction_projects
GROUP BY project_name, project_type, location
HAVING COUNT(*) > 1
ORDER BY duplicate_count DESC;
"""
    
    with open('../sql/construction_queries.sql', 'w') as f:
        f.write(sql_content)
    
    print("SQL queries saved to: ../sql/construction_queries.sql")

def main():
    """Main function to execute SQL analysis"""
    print("Starting SQL analysis...")
    
    # Create database
    conn, df = create_sql_database()
    if conn is None:
        return
    
    # Execute basic queries
    basic_results = sql_queries_analysis(conn)
    
    # Execute advanced queries
    advanced_results = advanced_sql_queries(conn)
    
    # Close connection
    conn.close()
    
    # Save SQL queries
    save_sql_queries()
    
    print("\nSQL analysis completed!")
    print("Database file: ../data/construction_projects.db")
    print("SQL queries file: ../sql/construction_queries.sql")
    
    return basic_results, advanced_results

if __name__ == "__main__":
    basic_results, advanced_results = main()
