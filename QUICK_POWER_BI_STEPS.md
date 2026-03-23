# ⚡ Power BI Dashboard - 5 Minute Quick Start

## 🎯 Step 1: Load Data (1 Minute)

1. **Open Power BI Desktop**
2. **Click "Get Data"** → **"Excel workbook"**
3. **Navigate to**: `data/cleaned_construction_data.xlsx`
4. **Select the file** → **Click "Load"**

## 📊 Step 2: Create Key Measures (2 Minutes)

### In Power BI Desktop:
1. **Right-click** on your table name → **"New measure"**
2. **Copy and paste** these DAX formulas:

```dax
Total Projects = COUNTROWS('cleaned_construction_data')
Average Cost Overrun % = AVERAGE('cleaned_construction_data'[cost_overrun_percent])
Average Delay Days = AVERAGE('cleaned_construction_data'[delay_days])
Total Budget Cost = SUM('cleaned_construction_data'[budget_cost_k])
Total Actual Cost = SUM('cleaned_construction_data'[actual_cost_k])
Success Rate = DIVIDE(COUNTROWS(FILTER('cleaned_construction_data', 'cleaned_construction_data'[cost_overrun_percent] <= 5 && 'cleaned_construction_data'[delay_days] <= 30)), COUNTROWS('cleaned_construction_data'))
```

3. **Format each measure**:
   - Total Projects: #,0
   - Average Cost Overrun %: 0.0%
   - Average Delay Days: #,0
   - Total Budget Cost: $#,0.0,,M
   - Total Actual Cost: $#,0.0,,M
   - Success Rate: 0.0%

## 📈 Step 3: Create Executive Dashboard (2 Minutes)

### Create KPI Cards (Top Row):
1. **Select "Card" visual**
2. **Add measure**: [Total Projects]
3. **Repeat for**: [Average Cost Overrun %], [Average Delay Days], [Total Actual Cost], [Success Rate]

### Create Main Visuals:
1. **Pie Chart**: 
   - Legend: project_type
   - Values: project_id (Count)
   - Title: "Projects by Type"

2. **Bar Chart**:
   - Axis: project_type
   - Values: [Average Cost Overrun %]
   - Title: "Cost Overrun by Project Type"

3. **Bar Chart**:
   - Axis: location
   - Values: [Average Delay Days]
   - Title: "Average Delay by Location"

4. **Line Chart**:
   - Axis: start_date
   - Values: [Total Projects]
   - Title: "Projects Over Time"

## 🎨 Step 4: Add Filters (30 Seconds)

1. **Add "Slicer" visual**
2. **Field**: project_type
3. **Repeat for**: location, risk_level, contractor

## ✅ Expected Results

Your dashboard will show:
- **550 Total Projects**
- **12.3% Average Cost Overrun**
- **95 Days Average Delay**
- **$6.8M Total Portfolio Value**
- **26.4% Success Rate**

## 🎯 You're Done!

**Save your work**: File → Save As → "Construction_Dashboard.pbix"

You now have a professional construction project analytics dashboard!
