import pandas as pd
import numpy as np
from clean_cab_data import clean_data

FIRST_PICKUP_FEE = 2.50
SUBSEQUENT_PICKUP_FEE = 6.00
MILEAGE_RATE = 2.25
MINIMUM_CHARGE = 30.00

def calculate_expected_fare(booking_group):
    """Calculate expected fare for a booking group based on pricing rules."""
    booking_group = booking_group.sort_values('CUSTOMER NAME')
    completed = booking_group[booking_group['STATUS'] == 'COMPLETED']
    
    if len(completed) == 0:
        return None
    
    distance_rows = completed[completed['DISTANCE MILES'].notna()]
    fare_row = None
    if len(distance_rows) > 0:
        fare_row = distance_rows.iloc[-1]
    
    if fare_row is None or pd.isna(fare_row['DISTANCE MILES']):
        return None
    
    distance = fare_row['DISTANCE MILES']

    num_pickups = len(booking_group)
    
    mileage_fee = distance * MILEAGE_RATE
    
    pickup_fee = FIRST_PICKUP_FEE
    if num_pickups > 1:
        pickup_fee = FIRST_PICKUP_FEE + (SUBSEQUENT_PICKUP_FEE * (num_pickups - 1))
    
    total = mileage_fee + pickup_fee
    expected_total = max(total, MINIMUM_CHARGE)
    
    return {
        'distance': distance,
        'num_pickups': num_pickups,
        'mileage_fee': round(mileage_fee, 2),
        'pickup_fee': round(pickup_fee, 2),
        'subtotal': round(total, 2),
        'expected_total': round(expected_total, 2),
        'actual_total': fare_row['TOTAL']
    }

def analyze_billing_errors(df):
    """Analyze the cleaned data for billing errors."""
    errors = []
    
    df['PICKUP DATE'] = pd.to_datetime(df['PICKUP DATE'], errors='coerce')
    
    # Check for duplicate students in same booking (causes overcharge in pickup fees)
    dup_cols = ['BOOKING ID', 'PICKUP DATE', 'PICKUP TIME', 'CUSTOMER NAME', 'STATUS']
    duplicates = df[df.duplicated(subset=dup_cols, keep=False)]
    if len(duplicates) > 0:
        for booking_id in duplicates['BOOKING ID'].unique():
            dup_group = duplicates[duplicates['BOOKING ID'] == booking_id]
            
            num_duplicates = len(dup_group) - len(dup_group['CUSTOMER NAME'].unique())
            overcharge_amount = num_duplicates * SUBSEQUENT_PICKUP_FEE
            
            errors.append({
                'error': 'Duplicate student counted in pickup fee',
                'booking_id': booking_id,
                'date': dup_group.iloc[0]['PICKUP DATE'],
                'driver_name': dup_group.iloc[0]['DRIVER NAME'],
                'customers': ', '.join(dup_group['CUSTOMER NAME'].unique()),
                'charged': 0.0,
                'expected': 0.0,
                'overcharge': overcharge_amount
            })
    
    # Check for incorrect mileage rate (only when PU FEE is also present)
    mileage_errors = df[(df['M FEE'].notna()) & (df['PU FEE'].notna()) & (df['DISTANCE MILES'].notna()) & (df['DISTANCE MILES'] > 0)]
    for idx, row in mileage_errors.iterrows():
        calculated_rate = row['M FEE'] / row['DISTANCE MILES']
        if abs(calculated_rate - MILEAGE_RATE) > 0.01:
            expected_m_fee = row['DISTANCE MILES'] * MILEAGE_RATE
            overcharge = row['M FEE'] - expected_m_fee
            errors.append({
                'error': f'Wrong mileage rate (${calculated_rate:.2f}/mile instead of ${MILEAGE_RATE:.2f}/mile)',
                'booking_id': row['BOOKING ID'],
                'date': row['PICKUP DATE'],
                'driver_name': row['DRIVER NAME'],
                'customer': row['CUSTOMER NAME'],
                'distance': row['DISTANCE MILES'],
                'charged': row['M FEE'],
                'expected': expected_m_fee,
                'overcharge': overcharge
            })
    
    # Check fare calculations for completed trips
    booking_groups = df.groupby(['BOOKING ID', 'PICKUP DATE', 'PICKUP TIME'])
    
    for (booking_id, pickup_date, pickup_time), group in booking_groups:
        # Check for incorrect pickup fees
        completed = group[group['STATUS'] == 'COMPLETED']
        pu_fee_rows = group[(group['PU FEE'].notna()) & (group['PU FEE'] > 0)]
        
        if len(pu_fee_rows) > 0 and len(completed) > 0:
            actual_pu_fee = pu_fee_rows.iloc[0]['PU FEE']
            num_pickups = len(group)
            
            expected_pu_fee = FIRST_PICKUP_FEE + (SUBSEQUENT_PICKUP_FEE * (num_pickups - 1))
            if num_pickups == 1:
                expected_pu_fee = FIRST_PICKUP_FEE
            
            if abs(actual_pu_fee - expected_pu_fee) > 0.01:
                overcharge = actual_pu_fee - expected_pu_fee
                errors.append({
                    'error': f'Wrong pickup fee (${actual_pu_fee:.2f} instead of ${expected_pu_fee:.2f} for {num_pickups} pickup(s))',
                    'booking_id': booking_id,
                    'date': pickup_date,
                    'driver_name': group.iloc[0]['DRIVER NAME'],
                    'customers': ', '.join(group['CUSTOMER NAME'].tolist()),
                    'num_pickups': num_pickups,
                    'charged': actual_pu_fee,
                    'expected': expected_pu_fee,
                    'overcharge': overcharge
                })
        
        # Check for when driver adds up totals wrong
        if len(completed) > 0:
            fare_rows = completed[completed['TOTAL'].notna() & (completed['TOTAL'] > 0)]
            
            if len(fare_rows) > 0:
                expected = calculate_expected_fare(group)
                
                if expected is not None:
                    actual_total = expected['actual_total']
                    subtotal = expected['subtotal']
                    expected_total = expected['expected_total']
                    
                    if abs(actual_total - subtotal) <= 0.01:
                        continue
                    
                    discrepancy = actual_total - subtotal
                    
                    if discrepancy > 0 and abs(actual_total - expected_total) > 0.01:
                        error_desc = 'Driver overcharged (wrong total)'
                        correct_amount = expected_total
                        discrepancy = actual_total - expected_total
                        
                        errors.append({
                            'error': error_desc,
                            'booking_id': booking_id,
                            'date': pickup_date,
                            'driver_name': group.iloc[0]['DRIVER NAME'],
                            'customers': ', '.join(completed['CUSTOMER NAME'].tolist()),
                            'distance': expected['distance'],
                            'num_pickups': expected['num_pickups'],
                            'charged': actual_total,
                            'expected': correct_amount,
                            'overcharge': discrepancy
                        })
                        continue
                    
                    if discrepancy < 0:
                        error_desc = 'Driver undercharged (wrong total)'
                        correct_amount = subtotal
                        
                        errors.append({
                            'error': error_desc,
                            'booking_id': booking_id,
                            'date': pickup_date,
                            'driver_name': group.iloc[0]['DRIVER NAME'],
                            'customers': ', '.join(completed['CUSTOMER NAME'].tolist()),
                            'distance': expected['distance'],
                            'num_pickups': expected['num_pickups'],
                            'charged': actual_total,
                            'expected': correct_amount,
                            'overcharge': discrepancy
                        })
        
        # Check for multiple charges in same booking
        fare_rows = group[(group['TOTAL'].notna()) & (group['TOTAL'] > 0)]
        if len(fare_rows) > 1:
            total_charged = fare_rows['TOTAL'].sum()
            max_charge = fare_rows['TOTAL'].max()
            duplicate_charges = total_charged - max_charge
            
            if duplicate_charges > 0:
                errors.append({
                    'error': 'Same booking charged multiple times',
                    'booking_id': booking_id,
                    'date': pickup_date,
                    'driver_name': group.iloc[0]['DRIVER NAME'],
                    'charged': total_charged,
                    'expected': max_charge,
                    'overcharge': duplicate_charges
                })
    
    return errors

def create_corrected_csv(df, errors):
    """Create corrected CSV with billing errors fixed."""
    df_corrected = df.copy()
    
    df_corrected = df_corrected.drop_duplicates(keep='first')
    
    booking_groups = df_corrected.groupby(['BOOKING ID', 'PICKUP DATE', 'PICKUP TIME'])
    
    rows_to_clear = []
    for (booking_id, pickup_date, pickup_time), group in booking_groups:
        if len(group) > 1:
            indices_to_clear = group.index[:-1].tolist()
            rows_to_clear.extend(indices_to_clear)
    
    for idx in rows_to_clear:
        df_corrected.at[idx, 'TOTAL'] = np.nan
        df_corrected.at[idx, 'M FEE'] = np.nan
        df_corrected.at[idx, 'PU FEE'] = np.nan
        df_corrected.at[idx, 'DISTANCE MILES'] = np.nan
    
    booking_corrections = {}
    
    for error in errors:
        booking_id = error['booking_id']
        error_type = error['error']
        # Consolidate error types for display
        if error_type.startswith('Wrong mileage rate'):
            error_type = 'Wrong mileage rate applied'
        if error_type.startswith('Wrong pickup fee'):
            error_type = 'Wrong pickup fee applied'
        if error_type.startswith('Driver overcharged'):
            error_type = 'Driver overcharged (wrong total)'
        if error_type.startswith('Driver undercharged'):
            error_type = 'Driver undercharged (wrong total)'
        
        if error_type in ['Duplicate student counted in pickup fee', 'Same booking charged multiple times']:
            continue
        
        if booking_id not in booking_corrections:
            booking_corrections[booking_id] = {
                'expected': error.get('expected', None),
                'errors': [error_type]
            }
            continue
        
        if 'wrong total' in error_type:
            booking_corrections[booking_id]['expected'] = error.get('expected', None)
        booking_corrections[booking_id]['errors'].append(error_type)
    
    # Apply corrections to the dataframe
    for idx, row in df_corrected.iterrows():
        booking_id = row['BOOKING ID']
        if booking_id in booking_corrections and pd.notna(row['TOTAL']) and row['TOTAL'] > 0:
            expected = booking_corrections[booking_id]['expected']
            if expected is not None:
                df_corrected.at[idx, 'TOTAL'] = expected
    
    return df_corrected

def calculate_minimum_charge_errors(df_corrected):
    """After all other corrections, check for trips under $30 minimum."""
    minimum_errors = []
    
    df_corrected['PICKUP DATE'] = pd.to_datetime(df_corrected['PICKUP DATE'], errors='coerce')
    booking_groups = df_corrected.groupby(['BOOKING ID', 'PICKUP DATE', 'PICKUP TIME'])
    
    for (booking_id, pickup_date, pickup_time), group in booking_groups:
        completed = group[group['STATUS'] == 'COMPLETED']
        
        if len(completed) > 0:
            fare_rows = completed[completed['TOTAL'].notna() & (completed['TOTAL'] > 0)]
            
            if len(fare_rows) > 0:
                actual_total = fare_rows.iloc[0]['TOTAL']
                
                if actual_total < MINIMUM_CHARGE:
                    discrepancy = MINIMUM_CHARGE - actual_total
                    
                    minimum_errors.append({
                        'error': 'Under minimum charge',
                        'booking_id': booking_id,
                        'date': pickup_date,
                        'driver_name': group.iloc[0]['DRIVER NAME'],
                        'customers': ', '.join(completed['CUSTOMER NAME'].tolist()),
                        'charged': actual_total,
                        'expected': MINIMUM_CHARGE,
                        'overcharge': -discrepancy
                    })
    
    return minimum_errors

def apply_minimum_charge_corrections(df_corrected, minimum_errors):
    """Apply the $30 minimum charge corrections to the corrected CSV."""
    df_final = df_corrected.copy()
    
    minimum_corrections = {}
    for error in minimum_errors:
        booking_id = error['booking_id']
        minimum_corrections[booking_id] = error['expected']
    
    for idx, row in df_final.iterrows():
        booking_id = row['BOOKING ID']
        if booking_id in minimum_corrections and pd.notna(row['TOTAL']) and row['TOTAL'] > 0:
            df_final.at[idx, 'TOTAL'] = minimum_corrections[booking_id]
    
    return df_final

def main():
    df = clean_data('csv/cab_trips.csv')
    
    errors = analyze_billing_errors(df)
    
    df_corrected = create_corrected_csv(df, errors)
    
    minimum_errors = calculate_minimum_charge_errors(df_corrected)
    
    df_final = apply_minimum_charge_corrections(df_corrected, minimum_errors)
    
    all_errors = errors + minimum_errors
    
    if all_errors:
        errors_df = pd.DataFrame(all_errors)
        errors_df['error'] = errors_df['error'].apply(lambda x: 'Wrong mileage rate applied' if x.startswith('Wrong mileage rate') else x)
        errors_df['error'] = errors_df['error'].apply(lambda x: 'Wrong pickup fee applied' if x.startswith('Wrong pickup fee') else x)
        errors_df.to_csv('csv/billing_errors.csv', index=False)
    
    df_final.to_csv('csv/corrected_cab_trips.csv', index=False)
    
    return df, all_errors, df_final

if __name__ == "__main__":
    df, errors, df_corrected = main()
