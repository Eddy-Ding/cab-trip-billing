import sys
import os

project_root = os.path.dirname(__file__)
os.chdir(project_root)

sys.path.insert(0, os.path.join(project_root, 'data_processing'))
sys.path.insert(0, os.path.join(project_root, 'data_analysis'))

def main():
    from clean_cab_data import main as clean_data_main
    from fix_billing_errors import main as fix_billing_main
    from generate_stats import generate_summary_statistics
    from key_metrics_analysis import calculate_key_metrics
    from generate_billing_summary import generate_billing_summary
    from forecast_may_costs import forecast_may_costs
    from visualize_metrics import create_cost_chart, create_noshow_chart, create_distance_chart, create_day_of_week_chart
    import pandas as pd
    
    print("Cleaning data...")
    clean_data_main()
    print("Fixing billing errors...")
    fix_billing_main()
    print("Generating billing summary...")
    generate_billing_summary()
    print("Generating summary statistics...")
    generate_summary_statistics()
    print("Calculating key metrics...")
    calculate_key_metrics()
    
    df = pd.read_csv('csv/cleaned_cab_trips.csv')
    df['TOTAL'] = pd.to_numeric(df['TOTAL'], errors='coerce')
    df['DISTANCE MILES'] = pd.to_numeric(df['DISTANCE MILES'], errors='coerce')
    df['PICKUP DATE'] = pd.to_datetime(df['PICKUP DATE'], errors='coerce')
    df['DAY_OF_WEEK'] = df['PICKUP DATE'].dt.day_name()
    
    print("Creating visualizations...")
    create_cost_chart(df)
    create_noshow_chart(df)
    create_distance_chart(df)
    create_day_of_week_chart(df)
    print("Forecasting May costs...")
    forecast_may_costs()
    print("Done.")

if __name__ == "__main__":
    main()
