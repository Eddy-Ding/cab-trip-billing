import pandas as pd

def calculate_key_metrics():
    """Calculate key metrics by campus and program for regular tracking."""
    df = pd.read_csv('csv/cleaned_cab_trips.csv')
    df['TOTAL'] = pd.to_numeric(df['TOTAL'], errors='coerce')
    df['DISTANCE MILES'] = pd.to_numeric(df['DISTANCE MILES'], errors='coerce')
    df['PICKUP DATE'] = pd.to_datetime(df['PICKUP DATE'], errors='coerce')
    
    df['CAMPUS'] = df['SCHOOL'].str.strip()
    
    report_lines = []
    report_lines.append("KEY METRICS FOR CAB PROGRAM MONITORING")
    report_lines.append("")
    
    # Cost Per Student Trip
    report_lines.append("METRIC 1: COST PER STUDENT TRIP")
    report_lines.append("")
    
    for program in ['GENED', 'SPED', 'HHM']:
        program_data = df[(df['PROGRAM'] == program) & (df['TOTAL'] > 0)]
        if len(program_data) == 0:
            continue
        
        avg_cost = program_data['TOTAL'].mean()
        report_lines.append(f"{program}: ${avg_cost:.2f} per trip")
        report_lines.append(f"  By campus:")
        
        campus_costs = program_data.groupby('CAMPUS')['TOTAL'].mean().sort_values(ascending=False)
        for campus, cost in campus_costs.items():
            report_lines.append(f"    {campus}: ${cost:.2f}")
    
    report_lines.append("")
    
    # No-Show Rate
    report_lines.append("METRIC 2: NO-SHOW RATE (%)")
    report_lines.append("")
    
    for program in ['GENED', 'SPED', 'HHM']:
        program_data = df[df['PROGRAM'] == program]
        if len(program_data) == 0:
            continue
        
        noshow_rate = (len(program_data[program_data['STATUS'] == 'NOSHOW']) / len(program_data)) * 100
        noshow_count = len(program_data[program_data['STATUS'] == 'NOSHOW'])
        report_lines.append(f"{program}: {noshow_rate:.1f}% ({noshow_count} no-shows)")
        report_lines.append(f"  By campus:")
        
        campus_noshow = program_data.groupby('CAMPUS').apply(
            lambda x: (len(x[x['STATUS'] == 'NOSHOW']) / len(x)) * 100 if len(x) > 0 else 0,
            include_groups=False
        ).sort_values(ascending=False)
        for campus, rate in campus_noshow.items():
            campus_count = len(program_data[(program_data['CAMPUS'] == campus) & (program_data['STATUS'] == 'NOSHOW')])
            report_lines.append(f"    {campus}: {rate:.1f}% ({campus_count} no-shows)")
    
    report_lines.append("")
    
    # Average Trip Distance
    report_lines.append("METRIC 3: AVERAGE TRIP DISTANCE (miles)")
    report_lines.append("")
    
    for program in ['GENED', 'SPED', 'HHM']:
        program_data = df[(df['PROGRAM'] == program) & (df['DISTANCE MILES'].notna()) & (df['DISTANCE MILES'] > 0)]
        if len(program_data) == 0:
            continue
        
        avg_distance = program_data['DISTANCE MILES'].mean()
        report_lines.append(f"{program}: {avg_distance:.2f} miles average")
        report_lines.append(f"  By campus:")
        
        campus_distance = program_data.groupby('CAMPUS')['DISTANCE MILES'].mean().sort_values(ascending=False)
        for campus, distance in campus_distance.items():
            report_lines.append(f"    {campus}: {distance:.2f} miles")
    
    report_lines.append("")
    
    # Trip Volume by Day of Week
    report_lines.append("METRIC 4: TRIP VOLUME BY DAY OF WEEK")
    report_lines.append("")
    
    df['DAY_OF_WEEK'] = df['PICKUP DATE'].dt.day_name()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    
    for program in ['GENED', 'SPED', 'HHM']:
        program_data = df[df['PROGRAM'] == program]
        if len(program_data) == 0:
            continue
        
        report_lines.append(f"{program}:")
        for day in day_order:
            day_trips = len(program_data[program_data['DAY_OF_WEEK'] == day])
            if day_trips > 0:
                day_pct = (day_trips / len(program_data)) * 100
                report_lines.append(f"  {day}: {day_trips} trips ({day_pct:.1f}%)")
        
        report_lines.append(f"  By campus:")
        for campus in program_data['CAMPUS'].unique():
            campus_data = program_data[program_data['CAMPUS'] == campus]
            campus_total = len(campus_data)
            report_lines.append(f"    {campus}:")
            for day in day_order:
                campus_day_trips = len(campus_data[campus_data['DAY_OF_WEEK'] == day])
                if campus_day_trips > 0:
                    report_lines.append(f"      {day}: {campus_day_trips} trips")
        
        report_lines.append("")
    
    
    with open('reports/key_metrics.txt', 'w') as f:
        f.write('\n'.join(report_lines))

if __name__ == "__main__":
    calculate_key_metrics()
