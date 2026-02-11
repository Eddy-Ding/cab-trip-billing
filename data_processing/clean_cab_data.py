import pandas as pd
from datetime import datetime

def clean_data(filepath='cab_trips.csv'):
    df = pd.read_csv(filepath, encoding='utf-8-sig')
    df.columns = df.columns.str.strip()
    
    # Convert numeric columns
    df['DISTANCE MILES'] = pd.to_numeric(df['DISTANCE MILES'], errors='coerce')
    df['M FEE'] = df['M FEE'].replace(r'[\$,]', '', regex=True)
    df['M FEE'] = pd.to_numeric(df['M FEE'], errors='coerce')
    df['PU FEE'] = df['PU FEE'].replace(r'[\$,]', '', regex=True)
    df['PU FEE'] = pd.to_numeric(df['PU FEE'], errors='coerce')
    df['TOTAL'] = df['TOTAL'].replace(r'[\$,]', '', regex=True)
    df['TOTAL'] = pd.to_numeric(df['TOTAL'], errors='coerce')
    
    # Standardize address formats
    for col in ['ADDRESS', 'DESTINATION']:
        if col in df.columns:
            df[col] = df[col].str.replace('ST.PAUL', 'ST. PAUL', regex=False)
            df[col] = df[col].str.replace('SAINT PAUL', 'ST. PAUL', regex=False)
    
    # Validate and clean PROGRAM values
    valid_programs = ['GENED', 'SPED', 'HHM']
    df['PROGRAM'] = df['PROGRAM'].str.upper().str.strip()
    df.loc[~df['PROGRAM'].isin(valid_programs), 'PROGRAM'] = None
    
    return df

def main():
    df_cleaned = clean_data('csv/cab_trips.csv')
    
    df_cleaned.to_csv('csv/cleaned_cab_trips.csv', index=False)
    
    return df_cleaned

if __name__ == "__main__":
    main()
