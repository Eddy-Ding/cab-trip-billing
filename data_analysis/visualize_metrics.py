import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

sns.set_style("whitegrid")
sns.set_context("talk")

def create_cost_chart(df):
    """Create cost per student trip chart using Seaborn."""
    df['CAMPUS'] = df['SCHOOL'].str.strip().str.replace('Example Academy ', '')
    df_charged = df[df['TOTAL'] > 0]
    cost_data = df_charged.groupby(['PROGRAM', 'CAMPUS'])['TOTAL'].mean().reset_index()
    cost_data.columns = ['Program', 'Campus', 'Avg_Cost']
    
    plt.figure(figsize=(13, 7))
    ax = sns.barplot(data=cost_data, x='Campus', y='Avg_Cost', hue='Program', palette='Set2')
    ax.set_title('Cost Per Student Trip by Program and Campus', fontsize=20, fontweight='bold', pad=20)
    ax.set_xlabel('Campus', fontsize=14, fontweight='bold')
    ax.set_ylabel('Average Cost ($)', fontsize=14, fontweight='bold')
    ax.legend(title='Program', fontsize=12, title_fontsize=13, bbox_to_anchor=(1.05, 1), loc='upper left')
    
    for container in ax.containers:
        ax.bar_label(container, fmt='$%.2f', padding=3, fontsize=11, fontweight='bold')
    
    ax.set_ylim(0, ax.get_ylim()[1] * 1.15)
    
    sns.despine()
    plt.tight_layout()
    os.makedirs('metric_graphs', exist_ok=True)
    plt.savefig('metric_graphs/cost_per_trip_chart.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_noshow_chart(df):
    """Create no-show rate chart using Seaborn."""
    df['CAMPUS'] = df['SCHOOL'].str.strip().str.replace('Example Academy ', '')
    
    noshow_data = df.groupby(['PROGRAM', 'CAMPUS', 'STATUS']).size().reset_index(name='count')
    total_trips = df.groupby(['PROGRAM', 'CAMPUS']).size().reset_index(name='total')
    noshow_only = noshow_data[noshow_data['STATUS'] == 'NOSHOW']
    merged = noshow_only.merge(total_trips, on=['PROGRAM', 'CAMPUS'], how='right')
    merged['noshow_rate'] = (merged['count'] / merged['total']) * 100
    merged['noshow_rate'] = merged['noshow_rate'].fillna(0)
    
    plt.figure(figsize=(13, 7))
    ax = sns.barplot(data=merged, x='CAMPUS', y='noshow_rate', hue='PROGRAM', palette='Set2')
    ax.set_title('No-Show Rate by Program and Campus', fontsize=20, fontweight='bold', pad=20)
    ax.set_xlabel('Campus', fontsize=14, fontweight='bold')
    ax.set_ylabel('No-Show Rate (%)', fontsize=14, fontweight='bold')
    ax.legend(title='Program', fontsize=12, title_fontsize=13, bbox_to_anchor=(1.05, 1), loc='upper left')
    
    for container in ax.containers:
        ax.bar_label(container, fmt='%.1f%%', padding=3, fontsize=11, fontweight='bold')
    
    ax.set_ylim(0, ax.get_ylim()[1] * 1.15)
    
    sns.despine()
    plt.tight_layout()
    os.makedirs('metric_graphs', exist_ok=True)
    plt.savefig('metric_graphs/noshow_rate_chart.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_distance_chart(df):
    """Create average trip distance chart using Seaborn."""
    df['CAMPUS'] = df['SCHOOL'].str.strip().str.replace('Example Academy ', '')
    df_distance = df[(df['DISTANCE MILES'].notna()) & (df['DISTANCE MILES'] > 0)]
    distance_data = df_distance.groupby(['PROGRAM', 'CAMPUS'])['DISTANCE MILES'].mean().reset_index()
    distance_data.columns = ['Program', 'Campus', 'Avg_Distance']
    
    plt.figure(figsize=(13, 7))
    ax = sns.barplot(data=distance_data, x='Campus', y='Avg_Distance', hue='Program', palette='Set2')
    ax.set_title('Average Trip Distance by Program and Campus', fontsize=20, fontweight='bold', pad=20)
    ax.set_xlabel('Campus', fontsize=14, fontweight='bold')
    ax.set_ylabel('Average Distance (miles)', fontsize=14, fontweight='bold')
    ax.legend(title='Program', fontsize=12, title_fontsize=13, bbox_to_anchor=(1.05, 1), loc='upper left')
    
    for container in ax.containers:
        ax.bar_label(container, fmt='%.2f', padding=3, fontsize=11, fontweight='bold')
    
    ax.set_ylim(0, ax.get_ylim()[1] * 1.15)
    
    sns.despine()
    plt.tight_layout()
    os.makedirs('metric_graphs', exist_ok=True)
    plt.savefig('metric_graphs/distance_chart.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_day_of_week_chart(df):
    """Create trip volume by day of week charts using Seaborn - one per campus."""
    df['CAMPUS'] = df['SCHOOL'].str.strip()
    
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    campuses = df['CAMPUS'].unique()
    
    for campus in campuses:
        campus_data = df[df['CAMPUS'] == campus]
        campus_data = campus_data[campus_data['DAY_OF_WEEK'].isin(day_order)]
        day_program_counts = campus_data.groupby(['DAY_OF_WEEK', 'PROGRAM']).size().reset_index(name='Trip_Count')
        day_program_counts['DAY_OF_WEEK'] = pd.Categorical(day_program_counts['DAY_OF_WEEK'], categories=day_order, ordered=True)
        day_program_counts = day_program_counts.sort_values('DAY_OF_WEEK')
        
        plt.figure(figsize=(13, 7))
        ax = sns.barplot(data=day_program_counts, x='DAY_OF_WEEK', y='Trip_Count', hue='PROGRAM', palette='Set2')
        
        campus_short = campus.replace('Example Academy ', '')
        ax.set_title(f'Trip Volume by Day of Week - {campus_short}', fontsize=20, fontweight='bold', pad=20)
        ax.set_xlabel('Day of Week', fontsize=14, fontweight='bold')
        ax.set_ylabel('Number of Trips', fontsize=14, fontweight='bold')
        ax.legend(title='Program', fontsize=12, title_fontsize=13, bbox_to_anchor=(1.05, 1), loc='upper left')
        
        for container in ax.containers:
            labels = [f'{int(v)}' if v > 0 else '0' for v in container.datavalues]
            ax.bar_label(container, labels=labels, padding=3, fontsize=11, fontweight='bold')
        
        ax.set_ylim(0, ax.get_ylim()[1] * 1.15)
        
        sns.despine()
        plt.tight_layout()
        os.makedirs('metric_graphs', exist_ok=True)
        
        filename = f"day_of_week_{campus_short.lower().replace(' ', '_')}.png"
        plt.savefig(f'metric_graphs/{filename}', dpi=300, bbox_inches='tight')
        plt.close()

if __name__ == "__main__":
    df = pd.read_csv('csv/cleaned_cab_trips.csv')
    df['TOTAL'] = pd.to_numeric(df['TOTAL'], errors='coerce')
    df['DISTANCE MILES'] = pd.to_numeric(df['DISTANCE MILES'], errors='coerce')
    df['PICKUP DATE'] = pd.to_datetime(df['PICKUP DATE'], errors='coerce')
    df['DAY_OF_WEEK'] = df['PICKUP DATE'].dt.day_name()
    
    create_cost_chart(df)
    create_noshow_chart(df)
    create_distance_chart(df)
    create_day_of_week_chart(df)
