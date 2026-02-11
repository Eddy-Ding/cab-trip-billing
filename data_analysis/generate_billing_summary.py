import pandas as pd
import numpy as np

def generate_billing_summary():
    """Generate a comprehensive billing summary report comparing original and corrected data."""
    df_original = pd.read_csv('csv/cleaned_cab_trips.csv')
    df_corrected = pd.read_csv('csv/corrected_cab_trips.csv')
    df_errors = pd.read_csv('csv/billing_errors.csv')

    df_original['TOTAL'] = pd.to_numeric(df_original['TOTAL'], errors='coerce')
    df_corrected['TOTAL'] = pd.to_numeric(df_corrected['TOTAL'], errors='coerce')

    df_original['PICKUP DATE'] = pd.to_datetime(df_original['PICKUP DATE'], errors='coerce')
    df_corrected['PICKUP DATE'] = pd.to_datetime(df_corrected['PICKUP DATE'], errors='coerce')
    df_errors['date'] = pd.to_datetime(df_errors['date'], errors='coerce')

    original_total = df_original['TOTAL'].sum()
    corrected_total = df_corrected['TOTAL'].sum()
    difference = original_total - corrected_total

    error_summary = df_errors.groupby('error').agg({
        'booking_id': 'count',
        'overcharge': 'sum'
    }).rename(columns={'booking_id': 'count', 'overcharge': 'total_amount'})

    total_overcharge = df_errors[df_errors['overcharge'] > 0]['overcharge'].sum()
    total_undercharge = abs(df_errors[df_errors['overcharge'] < 0]['overcharge'].sum())
    net_adjustment = df_errors['overcharge'].sum()

    date_min = df_original['PICKUP DATE'].min()
    date_max = df_original['PICKUP DATE'].max()

    drivers_with_errors = df_errors['driver_name'].nunique()

    report_lines = []

    report_lines.append("REPORTING PERIOD:")
    report_lines.append(f"  From: {date_min.strftime('%B %d, %Y')}")
    report_lines.append(f"  To: {date_max.strftime('%B %d, %Y')}")
    report_lines.append(f"  Total trips: {len(df_original)}")
    report_lines.append("")

    report_lines.append("FINANCIAL SUMMARY:")
    report_lines.append(f"  Original amount billed: ${original_total:,.2f}")
    report_lines.append(f"  Corrected amount: ${corrected_total:,.2f}")
    report_lines.append(f"  Total adjustment: ${difference:,.2f}")
    report_lines.append("")

    report_lines.append("ERROR TYPE BREAKDOWN:")
    
    error_summary_sorted = error_summary.copy()
    error_summary_sorted['sort_key'] = error_summary_sorted.index.map(
        lambda x: 'zzz' if x == 'Under minimum charge' else x
    )
    error_summary_sorted = error_summary_sorted.sort_values('sort_key')
    
    for error_type, row in error_summary_sorted.iterrows():
        count = int(row['count'])
        amount = row['total_amount']
        if amount >= 0:
            report_lines.append(f"  {error_type}: {count} instance(s), ${amount:,.2f} overcharge")
        else:
            report_lines.append(f"  {error_type}: {count} instance(s), ${abs(amount):,.2f} undercharge")

    with open('reports/billing_summary_report.txt', 'w') as f:
        f.write('\n'.join(report_lines))
    
    return report_lines

if __name__ == "__main__":
    generate_billing_summary()
