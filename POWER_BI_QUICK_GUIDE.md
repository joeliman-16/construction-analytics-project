# 🚀 Power BI Dashboard Quick Start Guide

## ⚡ 5-Minute Dashboard Setup

### Step 1: Open Power BI & Load Data
1. **Open Power BI Desktop**
2. **Get Data** → **Excel/CSV**
3. **Select file**: `data/cleaned_construction_data.xlsx`
4. **Click Load**

### Step 2: Create Executive Dashboard (Page 1)

#### 🎯 Create KPI Cards (Top Row)
```
1. Total Projects: =COUNTROWS('cleaned_construction_data')
2. Avg Cost Overrun: =AVERAGE('cleaned_construction_data'[cost_overrun_percent])
3. Avg Delay: =AVERAGE('cleaned_construction_data'[delay_days])
4. Total Portfolio: =SUM('cleaned_construction_data'[actual_cost_k])/1000
5. Success Rate: =DIVIDE(COUNTROWS(FILTER('cleaned_construction_data', 
   'cleaned_construction_data'[cost_overrun_percent] <= 5 && 
   'cleaned_construction_data'[delay_days] <= 30)), COUNTROWS('cleaned_construction_data'))
```

#### 📊 Create Key Visuals

**Visual 1: Cost Performance**
- **Card Visual**: Total Budget vs Actual Cost
- **Donut Chart**: Cost Overrun Categories (overrun_category field)
- **Line Chart**: Monthly Cost Overrun Trend

**Visual 2: Delay Analysis**  
- **Card Visual**: Average Delay Days
- **Bar Chart**: Delay by Project Type
- **Pie Chart**: Delay Categories (delay_category field)

**Visual 3: Project Distribution**
- **Pie Chart**: Projects by Type (project_type field)
- **Bar Chart**: Projects by Location (location field)
- **Donut Chart**: Risk Levels (risk_level field)

### Step 3: Add Filters (Right Side)
- **Date Range Slicer**: start_date field
- **Project Type Slicer**: project_type field
- **Location Slicer**: location field
- **Risk Level Slicer**: risk_level field

### Step 4: Format & Style
- **Theme**: Use professional colors (Blue, Green, Orange, Red)
- **Title**: "Construction Project Performance Analytics"
- **Layout**: 3x2 grid as shown in specifications

## 🎨 Visual Settings

### Color Scheme:
- **Primary**: Blue (#2E86AB)
- **Success**: Green (#2ecc71)  
- **Warning**: Orange (#f39c12)
- **Danger**: Red (#e74c3c)

### Font Settings:
- **Titles**: Segoe UI, Bold, 16pt
- **Labels**: Segoe UI, Regular, 10pt
- **KPIs**: Segoe UI, Bold, 24pt

## 📱 Expected Results

Your dashboard will show:
- **550 Total Projects**
- **12.3% Average Cost Overrun** 
- **95 Days Average Delay**
- **$6.8M Total Portfolio Value**
- **26.4% Success Rate**

## 🔧 Quick Tips

1. **Drag and drop** fields onto visuals
2. **Use the Format pane** for styling
3. **Add interactions** between visuals
4. **Test filters** to ensure they work
5. **Save as PBIX** file when done

## 📞 Need Help?

- **Reference**: `outputs/power_bi_dashboard.md` for detailed specs
- **Data**: `data/cleaned_construction_data.xlsx` 
- **Examples**: `outputs/visualizations/` for chart ideas

## ⏱️ Time Estimate: 15-30 minutes

Once loaded, you'll have a professional dashboard showing all key construction project metrics with interactive filtering capabilities!
