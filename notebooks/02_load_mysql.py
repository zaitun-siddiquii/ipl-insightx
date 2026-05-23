import pandas as pd
from sqlalchemy import create_engine, text
from pathlib import Path

# Update with your MySQL credentials
DB_URL = 'mysql+mysqlconnector://root:Sidds_1006@localhost:3306/ipl_insightx'
engine = create_engine(DB_URL)

PROC = Path('../data/processed')

def load_table(filename, table_name, if_exists='replace'):
    df = pd.read_csv(PROC / filename)
    df.to_sql(table_name, engine, if_exists=if_exists, index=False, chunksize=5000)
    print(f'Loaded {len(df)} rows into {table_name}')

load_table('matches_clean.csv', 'matches')
load_table('deliveries_clean.csv', 'deliveries')
load_table('batter_stats.csv', 'batter_stats')
load_table('bowler_stats.csv', 'bowler_stats')
load_table('matchup.csv', 'matchup')

print('All data loaded into MySQL ipl_insightx database!')
