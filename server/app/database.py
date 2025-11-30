import sqlite3
import os

DB_DIR = os.path.join(os.path.dirname(__file__), '..', 'databases')
REGIONS = ['europe', 'asia', 'africa']

def get_db_path(region: str) -> str:
    if region not in REGIONS:
        raise ValueError(f"Invalid region: {region}. Must be one of {REGIONS}")
    return os.path.join(DB_DIR, f'{region}.db')

def get_connection(region: str) -> sqlite3.Connection:
    db_path = get_db_path(region)
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Database not found: {db_path}")
    
    # Add timeout to handle concurrent access better
    conn = sqlite3.connect(db_path, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn

def execute_query(region: str, query: str, params: tuple = ()) -> list:
    conn = get_connection(region)
    cursor = conn.cursor()
    cursor.execute(query, params)
    results = cursor.fetchall()
    conn.close()
    return [dict(row) for row in results]

def execute_update(region: str, query: str, params: tuple = ()) -> int:
    conn = get_connection(region)
    cursor = conn.cursor()
    cursor.execute(query, params)
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected

def get_table_names() -> list:
    return ['Authors', 'Books', 'Members', 'Loans', 'Reviews']
