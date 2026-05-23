from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_RAW = BASE_DIR / 'data' / 'raw'
DATA_PROCESSED = BASE_DIR / 'data' / 'processed'
ML_MODELS = BASE_DIR / 'ml_models'

MATCHES_RAW = DATA_RAW / 'matches.csv'
DELIVERIES_RAW = DATA_RAW / 'deliveries.csv'
MATCHES_PROCESSED = DATA_PROCESSED / 'matches_clean.csv'
DELIVERIES_PROCESSED = DATA_PROCESSED / 'deliveries_clean.csv'

