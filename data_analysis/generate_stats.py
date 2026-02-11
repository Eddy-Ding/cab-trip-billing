import pandas as pd
import numpy as np

def generate_summary_statistics():
    """Generate comprehensive summary statistics for cab trip data."""
    df = pd.read_csv('csv/cleaned_cab_trips.csv')
    df['TOTAL'] = pd.to_numeric(df['TOTAL'], errors='coerce')
    df['PICKUP DATE'] = pd.to_datetime(df['PICKUP DATE'], errors='coerce')
    
    report_lines = []
    report_lines.append("CAB TRIP DATA - SUMMARY STATISTICS")
    report_lines.append("")
    
    # OVERALL TRIP STATISTICS
    report_lines.append("1. OVERALL TRIP STATISTICS")
    total_trips = len(df)
    total_cost = df['TOTAL'].sum()
    avg_cost_per_trip = df[df['TOTAL'] > 0]['TOTAL'].mean()
    
    report_lines.append(f"Total trips recorded: {total_trips}")
    report_lines.append(f"Date range: {df['PICKUP DATE'].min().strftime('%m/%d/%Y')} to {df['PICKUP DATE'].max().strftime('%m/%d/%Y')}")
    report_lines.append(f"Total amount billed: ${total_cost:,.2f}")
    report_lines.append(f"Average cost per charged trip: ${avg_cost_per_trip:.2f}")
    
    # TRIP STATUS BREAKDOWN
    report_lines.append("")
    report_lines.append("2. TRIP STATUS BREAKDOWN")
    status_counts = df['STATUS'].value_counts()
    status_pct = df['STATUS'].value_counts(normalize=True) * 100
    
    for status in status_counts.index:
        count = status_counts[status]
        pct = status_pct[status]
        cost = df[df['STATUS'] == status]['TOTAL'].sum()
        report_lines.append(f"{status}: {count} trips ({pct:.1f}%) - ${cost:,.2f} billed")
    
    noshow_rate = (status_counts.get('NOSHOW', 0) / total_trips) * 100
    report_lines.append(f"\nNo-show rate: {noshow_rate:.1f}%")
    
    # COST ANALYSIS
    report_lines.append("")
    report_lines.append("3. COST ANALYSIS")
    charged_trips = df[df['TOTAL'] > 0]
    
    report_lines.append(f"Average charge per trip: ${charged_trips['TOTAL'].mean():.2f}")
    
    at_minimum = len(charged_trips[charged_trips['TOTAL'] == 30.0])
    pct_minimum = (at_minimum / len(charged_trips)) * 100
    report_lines.append(f"Trips charged at $30 minimum: {at_minimum} ({pct_minimum:.1f}%)")
    
    # MULTI-STUDENT TRIP EFFICIENCY
    report_lines.append("")
    report_lines.append("4. MULTI-STUDENT TRIP EFFICIENCY")
    
    booking_data = df.groupby(['BOOKING ID', 'PICKUP DATE', 'PICKUP TIME']).agg({
        'CUSTOMER NAME': 'count',
        'TOTAL': 'max',
        'STATUS': lambda x: 'COMPLETED' if 'COMPLETED' in x.values else 'NOSHOW'
    }).reset_index()
    booking_data.columns = ['BOOKING ID', 'PICKUP DATE', 'PICKUP TIME', 'NUM_STUDENTS', 'TOTAL_CHARGE', 'STATUS']
    
    # Filter to completed trips with charges
    completed_bookings = booking_data[(booking_data['STATUS'] == 'COMPLETED') & (booking_data['TOTAL_CHARGE'] > 0)]
    
    single_student = completed_bookings[completed_bookings['NUM_STUDENTS'] == 1]
    multi_student = completed_bookings[completed_bookings['NUM_STUDENTS'] > 1]

    total_bookings = len(completed_bookings)
    multi_pct = (len(multi_student) / total_bookings * 100) if total_bookings > 0 else 0

    single_avg_cost = single_student['TOTAL_CHARGE'].mean() if len(single_student) > 0 else 0
    multi_avg_cost = multi_student['TOTAL_CHARGE'].mean() if len(multi_student) > 0 else 0
    multi_avg_per_student = (multi_student['TOTAL_CHARGE'] / multi_student['NUM_STUDENTS']).mean() if len(multi_student) > 0 else 0
    
    # Calculate savings
    total_students_in_multi = 0
    actual_cost = 0
    if_separate_cost = 0
    total_savings = 0
    savings_pct = 0
    if len(multi_student) > 0:
        total_students_in_multi = multi_student['NUM_STUDENTS'].sum()
        actual_cost = multi_student['TOTAL_CHARGE'].sum()
        if_separate_cost = total_students_in_multi * single_avg_cost
        total_savings = if_separate_cost - actual_cost
        savings_pct = (total_savings / if_separate_cost * 100) if if_separate_cost > 0 else 0

    
    report_lines.append(f"Multi-student bookings: {len(multi_student)} ({multi_pct:.1f}%)")
    report_lines.append(f"Average students per multi-student booking: {multi_student['NUM_STUDENTS'].mean():.2f}" if len(multi_student) > 0 else "Average students per multi-student booking: 0.00")
    report_lines.append(f"Cost per student (multi-student): ${multi_avg_per_student:.2f}")
    report_lines.append(f"Total savings from consolidation: ${total_savings:,.2f} ({savings_pct:.1f}%)")
    
    # PROGRAM DISTRIBUTION
    report_lines.append("")
    report_lines.append("5. PROGRAM DISTRIBUTION")
    
    for program in ['GENED', 'SPED', 'HHM']:
        program_data = df[df['PROGRAM'] == program]
        program_trips = len(program_data)
        program_pct = (program_trips / total_trips) * 100
        program_cost = program_data['TOTAL'].sum()
        cost_pct = (program_cost / total_cost) * 100
        
        report_lines.append(f"{program}: {program_trips} trips ({program_pct:.1f}%) - ${program_cost:,.2f} ({cost_pct:.1f}% of total cost)")
    
    
    with open('reports/summary_statistics.txt', 'w') as f:
        f.write('\n'.join(report_lines))

if __name__ == "__main__":
    generate_summary_statistics()
