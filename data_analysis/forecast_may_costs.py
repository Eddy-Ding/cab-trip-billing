import pandas as pd
import numpy as np

def forecast_may_costs():
    """Forecast May costs by campus and program using a simple averaging methodology."""
    
    df = pd.read_csv('csv/cleaned_cab_trips.csv')
    df['TOTAL'] = pd.to_numeric(df['TOTAL'], errors='coerce')
    df['PICKUP DATE'] = pd.to_datetime(df['PICKUP DATE'], errors='coerce')
    df['CAMPUS'] = df['SCHOOL'].str.strip()
    df['MONTH'] = df['PICKUP DATE'].dt.month
    df['YEAR'] = df['PICKUP DATE'].dt.year
    df['DAY_OF_WEEK'] = df['PICKUP DATE'].dt.day_name()
    df['DATE'] = df['PICKUP DATE'].dt.date
    
    weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    df_weekdays = df[df['DAY_OF_WEEK'].isin(weekdays)]
    
    report_lines = []
    report_lines.append("MAY COST FORECAST")
    report_lines.append("")
    
    daily_costs = df_weekdays.groupby(['CAMPUS', 'PROGRAM', 'DATE'])['TOTAL'].sum().reset_index()
    daily_costs.columns = ['CAMPUS', 'PROGRAM', 'DATE', 'Daily_Cost']
    
    avg_daily = daily_costs.groupby(['CAMPUS', 'PROGRAM']).agg({
        'Daily_Cost': 'mean',
        'DATE': 'count'
    }).reset_index()
    avg_daily.columns = ['CAMPUS', 'PROGRAM', 'Avg_Daily_Cost', 'Days_Operated']
    
    campus_days = df_weekdays.groupby('CAMPUS')['DATE'].nunique().reset_index()
    campus_days.columns = ['CAMPUS', 'May_Operating_Days']
    
    avg_daily = avg_daily.merge(campus_days, on='CAMPUS')
    
    total_forecast = 0
    
    for campus in avg_daily['CAMPUS'].unique():
        campus_data = avg_daily[avg_daily['CAMPUS'] == campus]
        campus_short = campus.replace('Example Academy ', '')
        campus_forecast = 0
        
        report_lines.append(f"{campus_short}:")
        
        for _, row in campus_data.iterrows():
            program = row['PROGRAM']
            avg_daily_cost = row['Avg_Daily_Cost']
            days_operated = row['Days_Operated']
            
            program_forecast = avg_daily_cost * days_operated
            campus_forecast += program_forecast
            
            report_lines.append(f"  {program}:")
            report_lines.append(f"    Average daily cost: ${avg_daily_cost:,.2f}")
            report_lines.append(f"    Historical days operated: {int(days_operated)}")
            report_lines.append(f"    May forecast: ${program_forecast:,.2f}")
        
        total_forecast += campus_forecast
        report_lines.append(f"  Campus Total: ${campus_forecast:,.2f}")
        report_lines.append("")
    
    report_lines.append(f"TOTAL MAY FORECAST: ${total_forecast:,.2f}")
    
    with open('reports/may_forecast.txt', 'w') as f:
        f.write('\n'.join(report_lines))

if __name__ == "__main__":
    forecast_may_costs()
