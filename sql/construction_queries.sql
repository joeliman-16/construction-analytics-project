-- Construction Project Analysis SQL Queries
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
