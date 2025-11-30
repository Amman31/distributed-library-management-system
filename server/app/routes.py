from flask import Blueprint, request, jsonify
from app.database import get_connection, execute_query, execute_update, get_table_names, REGIONS
import sqlite3

api = Blueprint('api', __name__)

def get_primary_key_column(cursor, table):
    """Helper function to get the primary key column name for a table"""
    cursor.execute(f"PRAGMA table_info({table})")
    columns = cursor.fetchall()
    
    pk_column = None
    column_names = []
    for col in columns:
        col_name = col[1]
        column_names.append(col_name)
        # Check if this column is a primary key (col[5] is the pk flag)
        if col[5] == 1:
            pk_column = col_name
    
    # Fallback: try to find primary key by naming convention
    if not pk_column:
        # Try common patterns: TableID, tableID, table_id
        table_singular = table.rstrip('s') if table.endswith('s') else table
        possible_pk_names = [
            f"{table_singular}ID",  # BookID, AuthorID, etc.
            f"{table}ID",           # BooksID (if plural)
            f"{table_singular.lower()}ID",
            f"{table.lower()}ID"
        ]
        for possible_pk in possible_pk_names:
            if possible_pk in column_names:
                pk_column = possible_pk
                break
    
    # Last resort: use first column if still not found
    if not pk_column and column_names:
        pk_column = column_names[0]
    
    return pk_column, column_names

@api.route('/regions', methods=['GET'])
def get_regions():
    return jsonify({'regions': REGIONS})

@api.route('/tables', methods=['GET'])
def get_tables():
    return jsonify({'tables': get_table_names()})

@api.route('/data/<region>/<table>', methods=['GET'])
def get_table_data(region, table):
    if region not in REGIONS:
        return jsonify({'error': f'Invalid region: {region}'}), 400
    if table not in get_table_names():
        return jsonify({'error': f'Invalid table: {table}'}), 400
    
    query = f'SELECT * FROM {table}'
    results = execute_query(region, query)
    return jsonify({
        'region': region,
        'table': table,
        'data': results,
        'count': len(results)
    })

@api.route('/data/<region>/<table>/<int:record_id>', methods=['GET'])
def get_record(region, table, record_id):
    if region not in REGIONS:
        return jsonify({'error': f'Invalid region: {region}'}), 400
    if table not in get_table_names():
        return jsonify({'error': f'Invalid table: {table}'}), 400
    
    conn = get_connection(region)
    cursor = conn.cursor()
    pk_column, _ = get_primary_key_column(cursor, table)
    conn.close()
    
    if not pk_column:
        return jsonify({'error': 'Could not determine primary key column'}), 500
    
    query = f'SELECT * FROM {table} WHERE {pk_column} = ?'
    results = execute_query(region, query, (record_id,))
    
    if not results:
        return jsonify({'error': 'Record not found'}), 404
    
    return jsonify({
        'region': region,
        'table': table,
        'record': results[0]
    })

@api.route('/data/<region>/<table>/<int:record_id>', methods=['PUT'])
def update_record(region, table, record_id):
    if region not in REGIONS:
        return jsonify({'error': f'Invalid region: {region}'}), 400
    if table not in get_table_names():
        return jsonify({'error': f'Invalid table: {table}'}), 400
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        conn = get_connection(region)
        cursor = conn.cursor()
        
        # Get table info and primary key column
        pk_column, column_names = get_primary_key_column(cursor, table)
        
        if not pk_column:
            conn.close()
            return jsonify({'error': 'Could not determine primary key column'}), 500
        
        # Check if record exists
        cursor.execute(f'SELECT * FROM {table} WHERE {pk_column} = ?', (record_id,))
        existing_record = cursor.fetchone()
        if not existing_record:
            conn.close()
            # More user-friendly error message
            return jsonify({'error': f'Record not found. The record with ID {record_id} does not exist in the {table} table.'}), 404
        
        # Build update query
        update_fields = []
        update_values = []
        
        for col_name in column_names:
            if col_name != pk_column and col_name in data:
                update_fields.append(f"{col_name} = ?")
                update_values.append(data[col_name])
        
        if not update_fields:
            conn.close()
            return jsonify({'error': 'No valid fields to update'}), 400
        
        update_values.append(record_id)
        query = f"UPDATE {table} SET {', '.join(update_fields)} WHERE {pk_column} = ?"
        
        # Execute update
        cursor.execute(query, tuple(update_values))
        affected_rows = cursor.rowcount
        conn.commit()
        
        if affected_rows == 0:
            conn.close()
            return jsonify({'error': 'Record not found or no changes made'}), 404
        
        # Fetch updated record
        cursor.execute(f'SELECT * FROM {table} WHERE {pk_column} = ?', (record_id,))
        updated_record = cursor.fetchone()
        conn.close()
        
        if updated_record:
            updated_record_dict = dict(updated_record)
        else:
            updated_record_dict = None
        
        return jsonify({
            'region': region,
            'table': table,
            'message': 'Record updated successfully',
            'record': updated_record_dict
        })
    except sqlite3.IntegrityError as e:
        if conn:
            conn.close()
        error_msg = str(e)
        if 'FOREIGN KEY constraint failed' in error_msg:
            return jsonify({'error': 'Foreign key constraint failed. The referenced record does not exist.'}), 400
        return jsonify({'error': f'Database integrity error: {error_msg}'}), 400
    except sqlite3.OperationalError as e:
        if conn:
            conn.close()
        error_msg = str(e)
        if 'database is locked' in error_msg.lower():
            return jsonify({'error': 'Database is locked. Please try again.'}), 503
        return jsonify({'error': f'Database error: {error_msg}'}), 500
    except Exception as e:
        if conn:
            conn.close()
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500

@api.route('/data/<region>/<table>', methods=['POST'])
def create_record(region, table):
    if region not in REGIONS:
        return jsonify({'error': f'Invalid region: {region}'}), 400
    if table not in get_table_names():
        return jsonify({'error': f'Invalid table: {table}'}), 400
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    conn = get_connection(region)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table})")
    columns = cursor.fetchall()
    conn.close()
    
    insert_columns = []
    insert_values = []
    placeholders = []
    
    for col in columns:
        col_name = col[1]
        if col[5] == 1:
            continue
        if col_name in data:
            insert_columns.append(col_name)
            insert_values.append(data[col_name])
            placeholders.append('?')
    
    if not insert_columns:
        return jsonify({'error': 'No valid fields to insert'}), 400
    
    query = f"INSERT INTO {table} ({', '.join(insert_columns)}) VALUES ({', '.join(placeholders)})"
    
    conn = get_connection(region)
    cursor = conn.cursor()
    cursor.execute(query, tuple(insert_values))
    new_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    pk_column = None
    for col in columns:
        if col[5] == 1:
            pk_column = col[1]
            break
    
    if pk_column:
        query_select = f'SELECT * FROM {table} WHERE {pk_column} = ?'
        new_record = execute_query(region, query_select, (new_id,))
    else:
        new_record = []
    
    return jsonify({
        'region': region,
        'table': table,
        'message': 'Record created successfully',
        'record': new_record[0] if new_record else None,
        'id': new_id
    }), 201

@api.route('/data/<region>/<table>/<int:record_id>', methods=['DELETE'])
def delete_record(region, table, record_id):
    if region not in REGIONS:
        return jsonify({'error': f'Invalid region: {region}'}), 400
    if table not in get_table_names():
        return jsonify({'error': f'Invalid table: {table}'}), 400
    
    conn = None
    try:
        conn = get_connection(region)
        cursor = conn.cursor()
        
        # Get table info and primary key column
        pk_column, column_names = get_primary_key_column(cursor, table)
        
        if not pk_column:
            conn.close()
            return jsonify({'error': 'Could not determine primary key column'}), 500
        
        # Check if record exists
        cursor.execute(f'SELECT * FROM {table} WHERE {pk_column} = ?', (record_id,))
        existing_record = cursor.fetchone()
        
        if not existing_record:
            conn.close()
            # More user-friendly error message
            return jsonify({'error': f'Record not found. The record with ID {record_id} does not exist in the {table} table.'}), 404
        
        # Delete the record (foreign key cascade will handle related records)
        cursor.execute(f'DELETE FROM {table} WHERE {pk_column} = ?', (record_id,))
        affected_rows = cursor.rowcount
        conn.commit()
        conn.close()
        
        if affected_rows == 0:
            return jsonify({'error': 'Failed to delete record'}), 500
        
        return jsonify({
            'region': region,
            'table': table,
            'message': 'Record deleted successfully',
            'deleted_id': record_id
        })
    except sqlite3.IntegrityError as e:
        if conn:
            conn.rollback()
            conn.close()
        error_msg = str(e)
        if 'FOREIGN KEY constraint failed' in error_msg:
            return jsonify({'error': 'Cannot delete record: it is referenced by other records.'}), 400
        return jsonify({'error': f'Database integrity error: {error_msg}'}), 400
    except sqlite3.OperationalError as e:
        if conn:
            conn.rollback()
            conn.close()
        error_msg = str(e)
        if 'database is locked' in error_msg.lower():
            return jsonify({'error': 'Database is locked. Please try again.'}), 503
        return jsonify({'error': f'Database error: {error_msg}'}), 500
    except Exception as e:
        if conn:
            conn.rollback()
            conn.close()
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500

@api.route('/foreign-keys/<region>/<table>', methods=['GET'])
def get_foreign_keys(region, table):
    if region not in REGIONS:
        return jsonify({'error': f'Invalid region: {region}'}), 400
    if table not in get_table_names():
        return jsonify({'error': f'Invalid table: {table}'}), 400
    
    conn = get_connection(region)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA foreign_key_list({table})")
    fk_info = cursor.fetchall()
    conn.close()
    
    foreign_keys = []
    for fk in fk_info:
        foreign_keys.append({
            'column': fk[3],
            'references_table': fk[2],
            'references_column': fk[4]
        })
    
    return jsonify({
        'region': region,
        'table': table,
        'foreign_keys': foreign_keys
    })

@api.route('/related-data/<region>/<table>', methods=['GET'])
def get_related_data(region, table):
    if region not in REGIONS:
        return jsonify({'error': f'Invalid region: {region}'}), 400
    if table not in get_table_names():
        return jsonify({'error': f'Invalid table: {table}'}), 400
    
    conn = get_connection(region)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table})")
    columns = cursor.fetchall()
    conn.close()
    
    pk_column = None
    for col in columns:
        if col[5] == 1:
            pk_column = col[1]
            break
    
    if not pk_column:
        pk_column = f"{table}ID"
    
    query = f'SELECT * FROM {table} ORDER BY {pk_column}'
    results = execute_query(region, query)
    return jsonify({
        'region': region,
        'table': table,
        'data': results
    })

@api.route('/stats/<region>', methods=['GET'])
def get_stats(region):
    if region not in REGIONS:
        return jsonify({'error': f'Invalid region: {region}'}), 400
    
    stats = {}
    tables = get_table_names()
    
    for table in tables:
        query = f'SELECT COUNT(*) as count FROM {table}'
        result = execute_query(region, query)
        stats[table] = result[0]['count'] if result else 0
    
    return jsonify({
        'region': region,
        'stats': stats
    })
