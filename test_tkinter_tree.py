
import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
import sqlite3
import json

from textwrap import dedent
from lib import sql_utils

db_filepath = 'test.db'
stakeholders_table_name = 'stakeholders'
questions_table_name = 'questions'
answers_table_name = 'answers'
statements_table_name = 'statements'
requirements_table_name = 'requirements'
categories_table_name = 'categories'
categories_requirements_table_name = 'categories_requirements'
specifications_table_name = 'specifications'
specifications_rs485_table_name = 'specifications_rs485'
specifications_modbus_table_name = 'specifications_modbus'
specifications_modbus_write_table_name = 'specifications_modbus_write'
specifications_modbus_write_response_table_name = 'specifications_modbus_write_response'
specifications_modbus_read_table_name = 'specifications_modbus_read'
specifications_modbus_read_request_table_name = 'specifications_modbus_read_request'
specifications_modbus_read_response_table_name = 'specifications_modbus_read_response'
specifications_modbus_register_map_table_name = 'specifications_modbus_register_map'
specifications_modbus_register_map_range_table_name = 'specifications_modbus_register_map_range'
specifications_modbus_function_fc01_table_name = 'specifications_modbus_function_fc01'
specifications_modbus_function_fc05_table_name = 'specifications_modbus_function_fc05'

requirements_statements_list_cur = []

db = None
project_file = None

def crc16(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc

stakeholder_roles = [
    'System Architect', 
    'System Engineer', 
    'CORE Firmware Engineer',
    'Electrical Engineer',
    'Process Engineer',
    'Safety Engineer',
]

############################################################
# SQLITE FUNCTIONS
############################################################

sql_stakeholders_fields = [
    {
        "name": "stakeholder_id",
        "type": "INTEGER",
        "primary_key": True,
    },
    {
        "name": "stakeholder_name_first",
        "type": "TEXT",
    },
    {
        "name": "stakeholder_name_last",
        "type": "TEXT",
    },
    {
        "name": "stakeholder_role",
        "type": "TEXT",
    },
    {
        "name": "stakeholder_category",
        "type": "TEXT",
    },
    {
        "name": "stakeholder_purpose",
        "type": "TEXT",
    },
]


"""
def sql_create_table(table_name, fields):
    ###
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    columns = []
    for field in fields:
        column = f"{field['name']} {field['type']}"
        if field.get("primary_key"): column += " PRIMARY KEY"
        if field.get("not_null"): column += " NOT NULL"
        if field.get("unique"): column += " UNIQUE"
        columns.append(column)
    sql = f'''
        CREATE TABLE IF NOT EXISTS {table_name} (
            {", ".join(columns)}
        )
    '''
    cur.execute(sql)
    db.commit()
    db.close()

sql_create_table(stakeholders_table_name, fields)

def sql_stakeholders_create_table(table_name, fields):
    table_name = stakeholders_table_name
    fields = sql_stakeholders_fields
    ###
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    columns = []
    for field in fields:
        column = f"{field['name']} {field['type']}"
        if field.get("primary_key"): column += " PRIMARY KEY"
        if field.get("not_null"): column += " NOT NULL"
        if field.get("unique"): column += " UNIQUE"
        columns.append(column)
    sql = f'''
        CREATE TABLE IF NOT EXISTS {table_name} (
            {", ".join(columns)}
        )
    '''
    cur.execute(sql)
    db.commit()
    db.close()

sql_stakeholders_create_table()
"""

# ----------------------------------------------------------
# SQLITE STAKEHOLDERS
# ----------------------------------------------------------

def sql_stakeholders_drop():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DROP TABLE IF EXISTS {stakeholders_table_name}
    ''')
    db.commit()
    db.close()

def sql_stakeholders_create():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {stakeholders_table_name} (
            stakeholder_id INTEGER PRIMARY KEY, 
            stakeholder_name_first TEXT,
            stakeholder_name_last TEXT,
            stakeholder_role TEXT,
            stakeholder_category TEXT,
            stakeholder_purpose TEXT
        )'''
    )
    db.commit()
    db.close()

def sql_stakeholders_insert(
    stakeholder_name_first, 
    stakeholder_name_last, 
    stakeholder_role,
    stakeholder_category,
    stakeholder_purpose,
):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        INSERT INTO {stakeholders_table_name} (
            stakeholder_name_first, 
            stakeholder_name_last, 
            stakeholder_role,
            stakeholder_category,
            stakeholder_purpose
        ) 
        VALUES (?, ?, ?, ?, ?)
    ''', (
        stakeholder_name_first, 
        stakeholder_name_last, 
        stakeholder_role,
        stakeholder_category,
        stakeholder_purpose,
    ))
    db.commit()
    db.close()

def sql_stakeholders_delete(id):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f"DELETE FROM {stakeholders_table_name} WHERE stakeholder_id = ?", (id,))
    db.commit()
    db.close()

def sql_stakeholders_get_all():
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    rows = db.execute(f"SELECT * FROM {stakeholders_table_name}").fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items
    
def sql_stakeholders_get_by_id(stakeholder_id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    rows = db.execute(f'''
        SELECT * 
        FROM {stakeholders_table_name}
        WHERE stakeholder_id = {stakeholder_id}
    ''').fetchall()
    items = [dict(row) for row in rows]
    if items != []: item = items[0]
    else: item = None
    db.close()
    return item
    
# ----------------------------------------------------------
# SQLITE QUESTIONS
# ----------------------------------------------------------

def sql_questions_drop():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DROP TABLE IF EXISTS {questions_table_name}
    ''')
    db.commit()
    db.close()

def sql_questions_create():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {questions_table_name} (
            question_id INTEGER PRIMARY KEY, 
            question_text TEXT,
            stakeholder_id INTEGER
        )'''
    )
    db.commit()
    db.close()

def sql_questions_insert(
    question_text, 
    stakeholder_id, 
):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        INSERT INTO {questions_table_name} (
            question_text,
            stakeholder_id
        ) 
        VALUES (?, ?)
    ''', (
        question_text, 
        stakeholder_id, 
    ))
    db.commit()
    db.close()

def sql_questions_delete(id):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DELETE FROM {questions_table_name} 
        WHERE question_id = ?
    ''', (id,))
    db.commit()
    db.close()

def sql_questions_get_all():
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    rows = db.execute(f"SELECT * FROM {questions_table_name}").fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items
    
def sql_questions_get_by_id(id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    records = db.execute(f'''
        SELECT * 
        FROM {questions_table_name}
        WHERE question_id = ?
    ''', (id,))
    rows = records.fetchall()
    items = [dict(row) for row in rows]
    if items != []: item = items[0]
    else: item = None
    db.close()
    return item

# ----------------------------------------------------------
# SQLITE ANSWERS
# ----------------------------------------------------------

def sql_answers_drop():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DROP TABLE IF EXISTS {answers_table_name}
    ''')
    db.commit()
    db.close()

def sql_answers_create():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {answers_table_name} (
            answer_id INTEGER PRIMARY KEY, 
            answer_text TEXT,
            question_id INTEGER,
            question_text TEXT
        )'''
    )
    db.commit()
    db.close()

def sql_answers_insert(
    answer_text, 
    question_id, 
    question_text, 
):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        INSERT INTO {answers_table_name} (
            answer_text,
            question_id,
            question_text
        ) 
        VALUES (?, ?, ?)
    ''', (
        answer_text, 
        question_id, 
        question_text, 
    ))
    db.commit()
    db.close()

def sql_answers_delete(id):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DELETE FROM {answers_table_name} 
        WHERE answer_id = ?
    ''', (id,))
    db.commit()
    db.close()

def sql_answers_get_all():
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    rows = db.execute(f"SELECT * FROM {answers_table_name}").fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items
    
def sql_answers_get_by_id(id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    records = db.execute(f'''
        SELECT * 
        FROM {answers_table_name}
        WHERE answer_id = ?
    ''', (id,))
    rows = records.fetchall()
    items = [dict(row) for row in rows]
    if items != []: item = items[0]
    else: item = None
    db.close()
    return item
    
# ----------------------------------------------------------
# SQLITE STATEMENTS
# ----------------------------------------------------------

def sql_statements_drop():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DROP TABLE IF EXISTS {statements_table_name}
    ''')
    db.commit()
    db.close()

def sql_statements_create():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {statements_table_name} (
            statement_id INTEGER PRIMARY KEY, 
            statement_text TEXT,
            answer_id INTEGER,
            answer_text TEXT
        )'''
    )
    db.commit()
    db.close()

def sql_statements_insert(
    answer_id, 
    answer_text, 
    statement_text, 
):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        INSERT INTO {statements_table_name} (
        statement_text,
        answer_id,
        answer_text
        ) 
        VALUES (?, ?, ?)
    ''', (
        statement_text,
        answer_id,
        answer_text,
    ))
    db.commit()
    db.close()

def sql_statements_delete(id):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DELETE FROM {statements_table_name} 
        WHERE statement_id = ?
    ''', (id,))
    db.commit()
    db.close()

def sql_statements_get_all():
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    rows = db.execute(f"SELECT * FROM {statements_table_name}").fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items
    
def sql_statements_get_by_id(id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    records = db.execute(f'''
        SELECT * 
        FROM {statements_table_name}
        WHERE statement_id = ?
    ''', (id,))
    rows = records.fetchall()
    items = [dict(row) for row in rows]
    if items != []: item = items[0]
    else: item = None
    db.close()
    return item

# sql_statements_drop()
# sql_statements_create()

# ----------------------------------------------------------
# SQLITE REQUIREMENTS
# ----------------------------------------------------------

def sql_requirements_drop():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DROP TABLE IF EXISTS {requirements_table_name}
    ''')
    db.commit()
    db.close()

def sql_requirements_create():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {requirements_table_name} (
            requirement_id INTEGER PRIMARY KEY, 
            requirement_text TEXT,
            requirements_statements_ids TEXT
        )'''
    )
    db.commit()
    db.close()

def sql_requirements_insert(
    requirement_text, 
    requirements_statements_ids, 
):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        INSERT INTO {requirements_table_name} (
        requirement_text,
        requirements_statements_ids
        ) 
        VALUES (?, ?)
    ''', (
        requirement_text,
        requirements_statements_ids,
    ))
    db.commit()
    db.close()

def sql_requirements_delete(id):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DELETE FROM {requirements_table_name} 
        WHERE requirement_id = ?
    ''', (id,))
    db.commit()
    db.close()

def sql_requirements_get_all():
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    rows = db.execute(f"SELECT * FROM {requirements_table_name}").fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items
    
def sql_requirements_get_by_id(id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    records = db.execute(f'''
        SELECT * 
        FROM {requirements_table_name}
        WHERE requirement_id = ?
    ''', (id,))
    rows = records.fetchall()
    items = [dict(row) for row in rows]
    if items != []: item = items[0]
    else: item = None
    db.close()
    return item
    
"""
def sql_requirement_get_by_id(id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    records = db.execute(f'''
        SELECT * 
        FROM {statements_table_name}
        WHERE statement_id = ?
    ''', (id,))
    rows = records.fetchall()
    items = [dict(row) for row in rows]
    if items != []: item = items[0]
    else: item = None
    db.close()
    return item
"""

# sql_requirements_drop()
# sql_requirements_create()

# ----------------------------------------------------------
# SQLITE CATEGORIES
# ----------------------------------------------------------

def sql_categories_drop():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DROP TABLE IF EXISTS {categories_table_name}
    ''')
    db.commit()
    db.close()

def sql_categories_create():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {categories_table_name} (
            category_id INTEGER PRIMARY KEY, 
            category_lvl1_text TEXT
        )'''
    )
    db.commit()
    db.close()

def sql_categories_insert(
    category_lvl1_text, 
    category_lvl2_text, 
    sort_order,
):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        INSERT INTO {categories_table_name} (
            category_lvl1_text,
            category_lvl2_text,
            sort_order
        ) 
        VALUES (?, ?, ?)
    ''', (
        category_lvl1_text,
        category_lvl2_text,
        sort_order,
    ))
    db.commit()
    db.close()

def sql_categories_delete(id):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DELETE FROM {categories_table_name} 
        WHERE category_id = ?
    ''', (id,))
    db.commit()
    db.close()

def sql_categories_get_all():
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    rows = db.execute(f"SELECT * FROM {categories_table_name}").fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items
    
def sql_categories_get_by_id(id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    records = db.execute(f'''
        SELECT * 
        FROM {categories_table_name}
        WHERE category_id = ?
    ''', (id,))
    rows = records.fetchall()
    items = [dict(row) for row in rows]
    if items != []: item = items[0]
    else: item = None
    db.close()
    return item

# sql_categories_drop()
sql_categories_create()

# ----------------------------------------------------------
# SQLITE CATEGORIES_REQUIREMENTS
# ----------------------------------------------------------

def sql_categories_requirements_drop():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DROP TABLE IF EXISTS {categories_requirements_table_name}
    ''')
    db.commit()
    db.close()

def sql_categories_requirements_create():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {categories_requirements_table_name} (
            category_requirement_id INTEGER PRIMARY KEY, 
            category_id TEXT, 
            requirement_id TEXT
        )'''
    )
    db.commit()
    db.close()

def sql_categories_requirements_insert(
    category_id, 
    requirement_id, 
):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        INSERT INTO {categories_requirements_table_name} (
            category_id,
            requirement_id
        ) 
        VALUES (?, ?)
    ''', (
        category_id,
        requirement_id
    ))
    db.commit()
    db.close()

def sql_categories_requirements_get_all():
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    rows = db.execute(f"SELECT * FROM {categories_requirements_table_name}").fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items
    
    
def sql_categories_requirements_get_by_category_id(id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    records = db.execute(f'''
        SELECT * 
        FROM {categories_requirements_table_name}
        WHERE category_id = ?
    ''', (id,))
    rows = records.fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items

def sql_categories_requirements_delete(category_id, requirement_id):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DELETE FROM {categories_requirements_table_name} 
        WHERE category_id = ? AND requirement_id = ?
    ''', (category_id, requirement_id))
    db.commit()
    db.close()

# sql_categories_requirements_drop()
# sql_categories_requirements_create()
# sql_categories_requirements_insert(
#     category_id=1, 
#     requirement_id=2, 
# )



# ----------------------------------------------------------
# SQLITE SPECIFICATIONS
# ----------------------------------------------------------

def sql_specifications_drop():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DROP TABLE IF EXISTS {specifications_table_name}
    ''')
    db.commit()
    db.close()

def sql_specifications_create():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {specifications_table_name} (
            specification_id INTEGER PRIMARY KEY, 
            specification_heading_1_text TEXT,
            specification_heading_2_text TEXT,
            specification_heading_3_text TEXT,
            specification_heading_4_text TEXT,
            specification_template_text TEXT,
            sort_order INTEGER NOT NULL DEFAULT 0
        )'''
    )
    db.commit()
    db.close()

def sql_specifications_get_all():
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    rows = db.execute(f"SELECT * FROM {specifications_table_name}").fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items

def sql_specifications_insert(
    specification_heading_1_text, 
    specification_heading_2_text, 
    specification_heading_3_text, 
    specification_heading_4_text, 
    specification_template_text, 
    sort_order,
):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        INSERT INTO {specifications_table_name} (
            specification_heading_1_text,
            specification_heading_2_text,
            specification_heading_3_text,
            specification_heading_4_text,
            specification_template_text,
            sort_order
        ) 
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        specification_heading_1_text,
        specification_heading_2_text,
        specification_heading_3_text,
        specification_heading_4_text,
        specification_template_text,
        sort_order,
    ))
    db.commit()
    db.close()

def sql_specifications_delete(id):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DELETE FROM {specifications_table_name} 
        WHERE specification_id = ?
    ''', (id,))
    db.commit()
    db.close()
    
def sql_specifications_get_by_specification_id(id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    records = db.execute(f'''
        SELECT * 
        FROM {specifications_table_name}
        WHERE specification_id = ?
    ''', (id,))
    rows = records.fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items

# sql_specifications_drop()
# sql_specifications_create()

# ----------------------------------------------------------
# SQLITE SPECIFICATIONS MODBUS
# ----------------------------------------------------------

def sql_specifications_modbus_drop():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DROP TABLE IF EXISTS {specifications_modbus_table_name}
    ''')
    db.commit()
    db.close()

def sql_specifications_modbus_create():
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {specifications_modbus_table_name} (
            specification_modbus_id INTEGER PRIMARY KEY, 
            specification_id TEXT UNIQUE,
            specification_modbus_mode_text TEXT,
            specification_modbus_role_text TEXT,
            specification_modbus_baud_rate_text TEXT,
            specification_modbus_device_id_text TEXT
        )'''
    )
    db.commit()
    db.close()

def sql_specifications_modbus_get_all():
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    rows = db.execute(f"SELECT * FROM {specifications_modbus_table_name}").fetchall()
    items = [dict(row) for row in rows]
    db.close()
    return items

def sql_specifications_modbus_insert(
    specification_id,
    specification_modbus_mode_text, 
    specification_modbus_role_text, 
    specification_modbus_baud_rate_text, 
):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        INSERT INTO {specifications_modbus_table_name} (
            specification_id,
            specification_modbus_mode_text,
            specification_modbus_role_text,
            specification_modbus_baud_rate_text
        ) 
        VALUES (?, ?, ?, ?)
    ''', (
        specification_id,
        specification_modbus_mode_text,
        specification_modbus_role_text,
        specification_modbus_baud_rate_text,
    ))
    db.commit()
    db.close()

def sql_specifications_modbus_set(
    specification_id,
    specification_modbus_mode_text, 
    specification_modbus_role_text, 
    specification_modbus_baud_rate_text, 
    specification_modbus_device_id_text, 
    specification_modbus_data_bits_text, 
    specification_modbus_stop_bits_text, 
    specification_modbus_parity_text, 
):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        INSERT INTO {specifications_modbus_table_name} (
            specification_id,
            specification_modbus_mode_text,
            specification_modbus_role_text,
            specification_modbus_baud_rate_text,
            specification_modbus_device_id_text,
            specification_modbus_data_bits_text, 
            specification_modbus_stop_bits_text, 
            specification_modbus_parity_text
        ) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(specification_id) DO UPDATE SET
            specification_modbus_mode_text = excluded.specification_modbus_mode_text,
            specification_modbus_role_text = excluded.specification_modbus_role_text,
            specification_modbus_baud_rate_text = excluded.specification_modbus_baud_rate_text,
            specification_modbus_device_id_text = excluded.specification_modbus_device_id_text,
            specification_modbus_data_bits_text = excluded.specification_modbus_data_bits_text,
            specification_modbus_stop_bits_text = excluded.specification_modbus_stop_bits_text,
            specification_modbus_parity_text = excluded.specification_modbus_parity_text
    ''', (
        specification_id,
        specification_modbus_mode_text,
        specification_modbus_role_text,
        specification_modbus_baud_rate_text,
        specification_modbus_device_id_text,
        specification_modbus_data_bits_text, 
        specification_modbus_stop_bits_text, 
        specification_modbus_parity_text, 
    ))
    db.commit()
    db.close()

def sql_specifications_modbus_get_by_id(id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    records = db.execute(f'''
        SELECT * 
        FROM {specifications_modbus_table_name}
        WHERE specification_modbus_id = ?
    ''', (id,))
    rows = records.fetchall()
    items = [dict(row) for row in rows]
    if items != []: item = items[0]
    else: item = None
    db.close()
    return item

def sql_specifications_modbus_get_by_specification_id(id):
    db = sqlite3.connect(db_filepath)
    db.row_factory = sqlite3.Row
    cur = db.cursor()
    records = db.execute(f'''
        SELECT * 
        FROM {specifications_modbus_table_name}
        WHERE specification_id = ?
    ''', (id,))
    rows = records.fetchall()
    items = [dict(row) for row in rows]
    if items != []: item = items[0]
    else: item = None
    db.close()
    return item

def sql_specifications_modbus_delete(id):
    db = sqlite3.connect(db_filepath)
    cur = db.cursor()
    cur.execute(f'''
        DELETE FROM {specifications_modbus_table_name} 
        WHERE specification_id = ?
    ''', (id,))
    db.commit()
    db.close()
    
# sql_specifications_modbus_drop()
# sql_specifications_modbus_create()

############################################################
# TKINTER FUNCTIONS
############################################################

# ----------------------------------------------------------
# TKINTER FUNCTIONS STAKEHOLDERS
# ----------------------------------------------------------

def tk_stakeholder_view():
    items = sql_stakeholders_get_all()
    tree.delete(*tree.get_children())
    for item in items:
        row = [val for key, val in item.items()]
        tree.insert("", tk.END, values=list(row))
    
def tk_stakeholder_insert():
    stakeholder_name_first = text=entry_stakeholder_name_first.get()
    stakeholder_name_last = text=entry_stakeholder_name_last.get()
    stakeholder_role = dropdown.get()
    stakeholder_category = text=entry_stakeholder_category.get()
    stakeholder_purpose = text=entry_stakeholder_purpose.get()
    if stakeholder_name_first.strip() == '': 
        print('ERR: Stakeholder name NOT valid')
        return
    sql_stakeholders_insert(
        stakeholder_name_first, 
        stakeholder_name_last, 
        stakeholder_role,
        stakeholder_category,
        stakeholder_purpose,
    )
    tk_stakeholder_view()
    
def tk_stakeholder_update():
    item = tree.selection()[0]
    id = tree.item(item)["values"][0]
    db = sqlite3.connect(db_filepath)
    db.execute(f"""
        UPDATE {stakeholders_table_name}
        SET 
            stakeholder_name_first=?, 
            stakeholder_name_last=?, 
            stakeholder_role=?,
            stakeholder_category=?,
            stakeholder_purpose=?
        WHERE stakeholder_id=?
    """, (
        entry_stakeholder_name_first.get(),
        entry_stakeholder_name_last.get(),
        dropdown.get(),
        entry_stakeholder_category.get(),
        entry_stakeholder_purpose.get(),
        id
    ))
    db.commit()
    db.close()
    tk_stakeholder_view()

def tk_stakeholder_delete(event):
    if not tree.selection(): return
    item = tree.selection()[0]
    id = tree.item(item)["values"][0]
    sql_stakeholders_delete(id)
    tree.delete(item)
    tk_stakeholder_view()

# ----------------------------------------------------------
# TKINTER FUNCTIONS QUESTIONS
# ----------------------------------------------------------

def questions_view():
    items = sql_questions_get_all()
    questions_tree.delete(*questions_tree.get_children())
    rows = []
    for item in items:
        row = [val for key, val in item.items()]
        rows.append(row)
    for row in rows:
        print(row)
        stakeholder_id = row[2]
        stakeholder_item = sql_stakeholders_get_by_id(stakeholder_id)
        stakeholder = f'''{stakeholder_item['stakeholder_role']} - {stakeholder_item['stakeholder_name_first']} {stakeholder_item['stakeholder_name_last']}'''
        row.append(stakeholder)
        questions_tree.insert("", tk.END, values=list(row))

def question_insert():
    questions_question_text = questions_entry_question_text.get()
    questions_stakeholder_val = questions_combobox_stakeholder.get()
    questions_stakeholder_id = questions_stakeholder_val.split('(')[0].strip()
    if questions_question_text.strip() == '': 
        print('ERR: Question text NOT valid')
        return
    sql_questions_insert(
        questions_question_text,
        questions_stakeholder_id,
    )
    questions_view()

def questions_update():
    item = questions_tree.selection()[0]
    questions_id = questions_tree.item(item)["values"][0]
    questions_question_text = questions_entry_question_text.get()
    questions_stakeholder_val = questions_combobox_stakeholder.get()
    questions_stakeholder_id = questions_stakeholder_val.split('(')[0].strip()
    if questions_question_text.strip() == '': 
        print('ERR: Question text NOT valid')
        return
    db = sqlite3.connect(db_filepath)
    db.execute(f"""
        UPDATE {questions_table_name}
        SET 
            question_text=?, 
            stakeholder_id=?
        WHERE question_id=?
    """, (
        questions_question_text,
        questions_stakeholder_id,
        questions_id
    ))
    db.commit()
    db.close()
    questions_view()

def questions_select(event):
    if not questions_tree.selection():
        return
    values = questions_tree.item(questions_tree.selection()[0])["values"]
    questions_entry_question_text.delete(0, tk.END)
    questions_entry_question_text.insert(0, values[1])
    stakeholder_id = values[2]
    stakeholder_item = sql_stakeholders_get_by_id(stakeholder_id)
    stakeholder = f'''{stakeholder_id} ({stakeholder_item['stakeholder_role']} - {stakeholder_item['stakeholder_name_first']} {stakeholder_item['stakeholder_name_last']})'''
    questions_combobox_stakeholder.set(stakeholder)

    answers_entry_question_id.config(state="normal")
    answers_entry_question_id.delete(0, tk.END)
    answers_entry_question_id.insert(0, values[0])
    answers_entry_question_id.config(state="disabled")

    # answers_entry_question_text.delete(0, tk.END)
    # answers_entry_question_text.insert(0, values[1])

    answers_text_question_text.config(state="normal")
    answers_text_question_text.delete("1.0", tk.END)
    answers_text_question_text.insert("1.0", values[1])
    answers_text_question_text.config(state="disabled")

def questions_delete(event):
    print('here')
    if not questions_tree.selection():
        return
    item = questions_tree.selection()[0]
    id = questions_tree.item(item)["values"][0]
    sql_questions_delete(id)
    questions_tree.delete(item)
    questions_view()

def questions_print():
    for item in questions_tree.get_children():
        print(questions_tree.item(item)["values"][1])

# ----------------------------------------------------------
# TKINTER FUNCTIONS ANSWERS
# ----------------------------------------------------------

def tk_answers_view():
    items = sql_answers_get_all()
    answers_tree.delete(*answers_tree.get_children())
    rows = []
    for item in items:
        row = [val for key, val in item.items()]
        rows.append(row)
    for row in rows:
        # print(row)
        # stakeholder_id = row[2]
        # stakeholder_item = sql_stakeholders_get_by_id(stakeholder_id)
        # stakeholder = f'''{stakeholder_item['stakeholder_role']} - {stakeholder_item['stakeholder_name_first']} {stakeholder_item['stakeholder_name_last']}'''
        # row.append(stakeholder)
        answers_tree.insert("", tk.END, values=list(row))

def tk_answers_insert():
    question_id = answers_entry_question_id.get()
    question_text = answers_text_question_text.get("1.0", tk.END).strip()
    answer_text = answers_text_answer_text.get("1.0", tk.END).strip()

    if question_id.strip() == '': 
        print('ERR: Question id NOT alid')
        return
    if question_text.strip() == '': 
        print('ERR: Question text NOT valid')
        return
    if answer_text.strip() == '': 
        print('ERR: Answer text NOT valid')
        return

    sql_answers_insert(
        answer_text, 
        question_id, 
        question_text,
    )
    tk_answers_view()
    
    answers_entry_question_id.config(state="normal")
    answers_entry_question_id.delete(0, tk.END)
    answers_entry_question_id.config(state="disabled")
    ###
    answers_text_question_text.config(state="normal")
    answers_text_question_text.delete("1.0", tk.END)
    answers_text_question_text.config(state="disabled")
    ###
    answers_text_answer_text.delete("1.0", tk.END)

def tk_answers_update():
    item = answers_tree.selection()[0]
    answer_id = answers_tree.item(item)["values"][0]

    question_id = answers_entry_question_id.get()
    question_text = answers_text_question_text.get("1.0", tk.END).strip()
    answer_text = answers_text_answer_text.get("1.0", tk.END).strip()

    if question_id.strip() == '': 
        print('ERR: ANSWERS -> Question id NOT alid')
        return
    if question_text.strip() == '': 
        print('ERR: ANSWERS -> Question text NOT valid')
        return
    if answer_text.strip() == '': 
        print('ERR: ANSWERS -> Answer text NOT valid')
        return

    db = sqlite3.connect(db_filepath)
    db.execute(f"""
        UPDATE {answers_table_name}
        SET 
            answer_text=?, 
            question_id=?,
            question_text=?
        WHERE answer_id=?
    """, (
        answer_text,
        question_id,
        question_text,
        answer_id,
    ))
    db.commit()
    db.close()
    tk_answers_view()
    
    answers_entry_question_id.config(state="normal")
    answers_entry_question_id.delete(0, tk.END)
    answers_entry_question_id.config(state="disabled")
    ###
    answers_text_question_text.config(state="normal")
    answers_text_question_text.delete("1.0", tk.END)
    answers_text_question_text.config(state="disabled")
    ###
    answers_text_answer_text.delete("1.0", tk.END)

def tk_answers_delete(event):
    if not answers_tree.selection():
        return
    item = answers_tree.selection()[0]
    id = answers_tree.item(item)["values"][0]
    sql_answers_delete(id)
    answers_tree.delete(item)
    tk_answers_view()

def tk_answers_select(event):
    if not answers_tree.selection(): return

    values = answers_tree.item(answers_tree.selection()[0])["values"]

    answers_entry_question_id.config(state="normal")
    answers_entry_question_id.delete(0, tk.END)
    answers_entry_question_id.insert(0, values[0])
    answers_entry_question_id.config(state="disabled")

    answers_text_question_text.config(state="normal")
    answers_text_question_text.delete("1.0", tk.END)
    answers_text_question_text.insert("1.0", values[3])
    answers_text_question_text.config(state="disabled")

    answers_text_answer_text.delete("1.0", tk.END)
    answers_text_answer_text.insert("1.0", values[1])

    
    statements_entry_answer_id.config(state="normal")
    statements_entry_answer_id.delete(0, tk.END)
    statements_entry_answer_id.insert(0, values[0])
    statements_entry_answer_id.config(state="disabled")

    statements_text_answer_text.config(state="normal")
    statements_text_answer_text.delete("1.0", tk.END)
    statements_text_answer_text.insert("1.0", values[1])
    statements_text_answer_text.config(state="disabled")



# ----------------------------------------------------------
# TKINTER FUNCTIONS STATEMENTS
# ----------------------------------------------------------

def tk_statements_view():
    items = sql_statements_get_all()
    statements_tree.delete(*statements_tree.get_children())
    rows = []
    # for item in items:
    #     row = [val for key, val in item.items()]
    #     rows.append(row)
    for item in items:
        # row = [val for key, val in item.items()]
        row = [
            item['statement_id'], 
            item['statement_text'],
            item['answer_id'],
            item['answer_text'],
        ]
        rows.append(row)
    for row in rows:
        statements_tree.insert("", tk.END, values=list(row))
        
    ### COLOR ROWS
    print(requirements_statements_list_cur)
    sql_requirements_items = sql_requirements_get_all()
    ids_lst = set()
    for sql_requirements_item in sql_requirements_items:
        ids_lst_cur = [val.strip() for val in str(sql_requirements_item['requirements_statements_ids']).split(',')]
        for x in ids_lst_cur:
            ids_lst.add(x)

    for item in statements_tree.get_children():
        row_id = statements_tree.item(item, "values")[0]  # ID in first column
        if row_id in requirements_statements_list_cur:
            statements_tree.item(item, tags=("tmp",))
        elif row_id in ids_lst:
            statements_tree.item(item, tags=("done",))
        else:
            statements_tree.item(item, tags=("blank",))

def tk_statements_insert():
    answer_id = statements_entry_answer_id.get()
    answer_text = statements_text_answer_text.get("1.0", tk.END).strip()
    statement_text = statements_text_statement_text.get("1.0", tk.END).strip()
    print(answer_id)
    print(answer_text)
    print(statement_text)
    if answer_id.strip() == '': 
        print('ERR: Question id NOT alid')
        return
    if answer_text.strip() == '': 
        print('ERR: Question text NOT valid')
        return
    if statement_text.strip() == '': 
        print('ERR: Answer text NOT valid')
        return
    sql_statements_insert(
        answer_id, 
        answer_text, 
        statement_text,
    )
    tk_statements_view()
    # statements_entry_answer_id.config(state="normal")
    # statements_entry_answer_id.delete(0, tk.END)
    # statements_entry_answer_id.config(state="disabled")
    ###
    # statements_text_answer_text.config(state="normal")
    # statements_text_answer_text.delete("1.0", tk.END)
    # statements_text_answer_text.config(state="disabled")
    ###
    statements_text_statement_text.delete("1.0", tk.END)

def tk_statements_update():
    item = statements_tree.selection()[0]
    statement_id = statements_tree.item(item)["values"][0]

    answer_id = statements_entry_answer_id.get()
    answer_text = statements_text_answer_text.get("1.0", tk.END).strip()
    statement_text = statements_text_statement_text.get("1.0", tk.END).strip()

    if answer_id.strip() == '': 
        print('ERR: ANSWERS -> Question id NOT alid')
        return
    if answer_text.strip() == '': 
        print('ERR: ANSWERS -> Question text NOT valid')
        return
    if statement_text.strip() == '': 
        print('ERR: ANSWERS -> Answer text NOT valid')
        return

    db = sqlite3.connect(db_filepath)
    db.execute(f"""
        UPDATE {statements_table_name}
        SET 
            answer_id=?, 
            answer_text=?,
            statement_text=?
        WHERE statement_id=?
    """, (
        answer_id,
        answer_text,
        statement_text,
        statement_id,
    ))
    db.commit()
    db.close()
    tk_statements_view()
    
    # answers_entry_question_id.config(state="normal")
    # answers_entry_question_id.delete(0, tk.END)
    # answers_entry_question_id.config(state="disabled")
    # ###
    # answers_text_question_text.config(state="normal")
    # answers_text_question_text.delete("1.0", tk.END)
    # answers_text_question_text.config(state="disabled")
    ###
    statements_text_statement_text.delete("1.0", tk.END)

def tk_statements_delete(event):
    if not statements_tree.selection(): return
    item = statements_tree.selection()[0]
    id = statements_tree.item(item)["values"][0]
    sql_statements_delete(id)
    statements_tree.delete(item)
    tk_statements_view()

def tk_statements_select(event):
    if not statements_tree.selection(): return
    values = statements_tree.item(statements_tree.selection()[0])["values"]

    statements_entry_answer_id.config(state="normal")
    statements_entry_answer_id.delete(0, tk.END)
    statements_entry_answer_id.insert(0, values[2])
    statements_entry_answer_id.config(state="disabled")

    statements_text_answer_text.config(state="normal")
    statements_text_answer_text.delete("1.0", tk.END)
    statements_text_answer_text.insert("1.0", values[3])
    statements_text_answer_text.config(state="disabled")

    statements_text_statement_text.delete("1.0", tk.END)
    statements_text_statement_text.insert("1.0", values[1])

    requirements_entry_statement_id.config(state="normal")
    requirements_entry_statement_id.delete(0, tk.END)
    requirements_entry_statement_id.insert(0, values[0])
    requirements_entry_statement_id.config(state="disabled")

    requirements_text_statement_text.config(state="normal")
    requirements_text_statement_text.delete("1.0", tk.END)
    requirements_text_statement_text.insert("1.0", values[1])
    requirements_text_statement_text.config(state="disabled")



# ----------------------------------------------------------
# TKINTER FUNCTIONS REQUIREMENTS
# ----------------------------------------------------------

def tk_requirements_view(items=None):
    if not items:
        items = sql_requirements_get_all()
    # for item in items:
    #     print(item)
    items = sorted(items, key=lambda x: x['sort_order'])
    requirements_tree.delete(*requirements_tree.get_children())
    rows = []
    for item in items:
        row = [
            item['requirement_id'], 
            item['requirement_text'],
            item['requirements_statements_ids'],
        ]
        rows.append(row)
    for row in rows:
        requirements_tree.insert("", tk.END, values=list(row))
        
    ### COLOR ROWS
    # sql_requirements_items = sql_requirements_get_all()
    sql_categories_requirements_items = sql_categories_requirements_get_all()
    ids_lst = set()
    for sql_categories_requirements_item in sql_categories_requirements_items:
        ids_lst_cur = [
            val.strip() 
            for val 
            in str(sql_categories_requirements_item['requirement_id']).split(',')
        ]
        for x in ids_lst_cur:
            ids_lst.add(x)

    for item in requirements_tree.get_children():
        row_id = requirements_tree.item(item, "values")[0]  # ID in first column
        if row_id in ids_lst:
            requirements_tree.item(item, tags=("done",))
        else:
            requirements_tree.item(item, tags=("blank",))

def tk_requirements_insert():
    global requirements_statements_list_cur
    # statement_id = requirements_entry_statement_id.get()
    requirement_text = requirements_text_requirement_text.get("1.0", tk.END).strip()
    requirements_statements_ids = ','.join(requirements_listbox.get(0, tk.END))
    # if statement_id.strip() == '': 
    #     print('ERR: statement_id id NOT valid')
    #     return
    if requirement_text.strip() == '': 
        print('ERR: statement_text text NOT valid')
        return
    if requirements_statements_ids.strip() == '': 
        print('ERR: requirements_statements_ids text NOT valid')
        return
    sql_requirements_insert(
        requirement_text, 
        requirements_statements_ids,
    )
    tk_requirements_view()
    # statements_entry_answer_id.config(state="normal")
    # statements_entry_answer_id.delete(0, tk.END)
    # statements_entry_answer_id.config(state="disabled")
    ###
    # statements_text_answer_text.config(state="normal")
    # statements_text_answer_text.delete("1.0", tk.END)
    # statements_text_answer_text.config(state="disabled")
    ###
    requirements_listbox.delete(0, tk.END)
    requirements_text_requirement_text.delete("1.0", tk.END)

    requirements_statements_list_cur = []
    tk_statements_view()

def tk_requirements_update():
    global requirements_statements_list_cur
    requirement_item = requirements_tree.selection()[0]
    requirement_id = requirements_tree.item(requirement_item)["values"][0]

    # statement_id = requirements_entry_statement_id.get()
    requirement_text = requirements_text_requirement_text.get("1.0", tk.END).strip()
    requirements_statements_ids = ','.join(requirements_listbox.get(0, tk.END))
    # if statement_id.strip() == '': 
    #     print('ERR: statement_id id NOT valid')
    #     return
    if requirement_text.strip() == '': 
        print('ERR: statement_text text NOT valid')
        return
    if requirements_statements_ids.strip() == '': 
        print('ERR: requirements_statements_ids text NOT valid')
        return
    
    db = sqlite3.connect(db_filepath)
    db.execute(f"""
        UPDATE {requirements_table_name}
        SET 
            requirement_text=?,
            requirements_statements_ids=?
        WHERE requirement_id=?
    """, (
        requirement_text,
        requirements_statements_ids,
        requirement_id,
    ))
    db.commit()
    db.close()

    tk_requirements_view()
    # statements_entry_answer_id.config(state="normal")
    # statements_entry_answer_id.delete(0, tk.END)
    # statements_entry_answer_id.config(state="disabled")
    ###
    # statements_text_answer_text.config(state="normal")
    # statements_text_answer_text.delete("1.0", tk.END)
    # statements_text_answer_text.config(state="disabled")
    ###
    requirements_listbox.delete(0, tk.END)
    requirements_text_requirement_text.delete("1.0", tk.END)

    requirements_statements_list_cur = []
    tk_statements_view()

def tk_requirements_delete(event):
    global requirements_statements_list_cur
    if not requirements_tree.selection(): return
    item = requirements_tree.selection()[0]
    id = requirements_tree.item(item)["values"][0]
    ###
    sql_requirements_delete(id)
    requirements_tree.delete(item)
    tk_requirements_view()
    requirements_listbox.delete(0, tk.END)
    requirements_text_requirement_text.delete("1.0", tk.END)
    requirements_statements_list_cur = []
    tk_statements_view()

def tk_requirements_select(event):
    global requirements_statements_list_cur
    if not requirements_tree.selection(): return
    values = requirements_tree.item(requirements_tree.selection()[0])["values"]
    ids_lst = [val.strip() for val in str(values[2]).split(',')]

    # requirements_entry_statement_id.config(state="normal")
    # requirements_entry_statement_id.delete(0, tk.END)
    # requirements_entry_statement_id.insert(0, values[2])
    # requirements_entry_statement_id.config(state="disabled")

    # requirements_text_statement_text.config(state="normal")
    # requirements_text_statement_text.delete("1.0", tk.END)
    # requirements_text_statement_text.insert("1.0", values[3])
    # requirements_text_statement_text.config(state="disabled")

    requirements_listbox.delete(0, tk.END)  # Clear all items
    for item in ids_lst:
        requirements_listbox.insert(tk.END, item)

    requirements_text_requirement_text.delete("1.0", tk.END)
    requirements_text_requirement_text.insert("1.0", values[1])
    requirements_statements_list_cur = []
    tk_statements_view()

    statements_items = []
    for statement_id in ids_lst:
        statement_item = sql_statements_get_by_id(statement_id)
        statements_items.append(statement_item)
    tk_requirements_statements_view(statements_items)
    
    requirement_item = sql_requirements_get_by_id(values[0])

    categories_entry_requirement_id.config(state="normal")
    categories_entry_requirement_id.delete(0, tk.END)
    categories_entry_requirement_id.insert(0, values[0])
    categories_entry_requirement_id.config(state="disabled")

    categories_text_requirement_text.config(state="normal")
    categories_text_requirement_text.delete("1.0", tk.END)
    categories_text_requirement_text.insert("1.0", values[1])
    categories_text_requirement_text.config(state="disabled")
    # print(requirement_item)

def tk_requirements_statements_view(statements_items):
    items = statements_items
    requirements_statements_tree.delete(*requirements_statements_tree.get_children())
    rows = []
    for item in items:
        row = [
            item['statement_id'], 
            item['statement_text'],
        ]
        rows.append(row)
    for row in rows:
        requirements_statements_tree.insert("", tk.END, values=list(row))

def tk_requirements_statement_add():
    text = requirements_entry_statement_id.get().strip()
    if text and text not in requirements_statements_list_cur:
        requirements_statements_list_cur.append(text)
        requirements_listbox.insert(tk.END, text)
        # requirements_entry_statement_id.delete(0, tk.END)
    tk_statements_view()

def move_record(direction):
    selected = requirements_tree.selection()
    if not selected:
        return

    item = selected[0]
    current = requirements_tree.item(item, "values")
    current_id = current[0]  # Adjust index to your ID column

    conn = sqlite3.connect(db_filepath)
    cur = conn.cursor()
    
    # cur.execute(f"PRAGMA table_info({requirements_table_name})")
    # print([column[1] for column in cur.fetchall()])

    cur.execute(f'''
        SELECT sort_order 
        FROM {requirements_table_name} 
        WHERE requirement_id = ?
    ''', (current_id,))
    current_order = cur.fetchone()[0]
    # print(f'''CURRENT ORDER: {current_order}''')

    if direction == "up":
        cur.execute(f'''
            SELECT requirement_id, sort_order 
            FROM {requirements_table_name} 
            WHERE sort_order < ?
            ORDER BY sort_order DESC LIMIT 1
        ''', (current_order,))
    else:
        cur.execute(f'''
            SELECT requirement_id, sort_order FROM {requirements_table_name} 
            WHERE sort_order > ?
            ORDER BY sort_order ASC LIMIT 1
        ''', (current_order,))
    neighbor = cur.fetchone()

    if neighbor:
        neighbor_id, neighbor_order = neighbor
        cur.execute(f"UPDATE {requirements_table_name} SET sort_order = ? WHERE requirement_id = ?",
                    (neighbor_order, current_id))
        cur.execute(f"UPDATE {requirements_table_name} SET sort_order = ? WHERE requirement_id = ?",
                    (current_order, neighbor_id))
        conn.commit()
    conn.close()
    tk_requirements_view()

    print(f'CURRENT_ID: {current_id}')
    for item in requirements_tree.get_children():
        if requirements_tree.item(item, "values")[0] == current_id:
            print(requirements_tree.item(item, "values"))
            requirements_tree.selection_set(item)
            # requirements_tree.focus(item)

            requirements_tree.after_idle(
                lambda item=item: requirements_tree.focus(item)
            )
            requirements_tree.see(item)
            break

    # print(direction)
    # print(current_id)
    # print(f'''CURRENT ORDER: {current_order}''')
    # print(f'''NEIGHBOR ORDER: {neighbor}''')

# ----------------------------------------------------------
# TKINTER categories
# ----------------------------------------------------------

def tk_categories_view(items=None):
    if not items:
        items = sql_categories_get_all()
    print(items)
    items = sorted(items, key=lambda x: x['sort_order'])
    categories_tree.delete(*categories_tree.get_children())
    rows = []
    for item in items:
        row = [
            item['category_id'], 
            item['category_lvl1_text'],
            item['category_lvl2_text'],
        ]
        rows.append(row)
    for row in rows:
        categories_tree.insert("", tk.END, values=list(row))

def tk_categories_insert():
    category_lvl1_text = categories_entry_category_lvl1_text.get()
    category_lvl2_text = categories_entry_category_lvl2_text.get()
    if category_lvl1_text.strip() == '':
        print('ERR: category_lvl1_text text NOT valid')
        return
    categories_items = sql_categories_get_all()
    sort_order_last = -1
    for item in categories_items:
        sort_order = item['sort_order']
        if sort_order_last < item['sort_order']: sort_order_last = item['sort_order']
    sort_order_new = sort_order_last + 1
    # return
    sql_categories_insert(
        category_lvl1_text,
        category_lvl2_text,
        sort_order_new,
    )
    tk_categories_view()

def tk_categories_update():
    if not categories_tree.selection(): return
    item = categories_tree.selection()[0]
    category_id = categories_tree.item(item)["values"][0]
    category_lvl1_text = categories_entry_category_lvl1_text.get()
    category_lvl2_text = categories_entry_category_lvl2_text.get()

    if category_id == '': 
        print('ERR: category_id NOT valid')
        return
    if category_lvl1_text.strip() == '': 
        print('ERR: category_lvl1_text NOT valid')
        return
    # if category_lvl2_text.strip() == '': 
    #     print('ERR: category_lvl2_text NOT valid')
    #     return
    
    db = sqlite3.connect(db_filepath)
    db.execute(f"""
        UPDATE {categories_table_name}
        SET 
            category_lvl1_text=?,
            category_lvl2_text=?
        WHERE category_id=?
    """, (
        category_lvl1_text,
        category_lvl2_text,
        category_id,
    ))
    db.commit()
    db.close()

    tk_categories_view()

def tk_categories_delete(event):
    if not categories_tree.selection(): return
    item = categories_tree.selection()[0]
    id = categories_tree.item(item)["values"][0]
    ###
    sql_categories_delete(id)
    categories_tree.delete(item)

def tk_categories_select(event):
    if not categories_tree.selection(): return
    item = categories_tree.selection()[0]
    category_id = categories_tree.item(item)["values"][0]
    category_lvl1_text = categories_tree.item(item)["values"][1]

    categories_requirements_items = sql_categories_requirements_get_by_category_id(category_id)
    # print(categories_requirements_items)
    tk_categories_requirements_view(items=categories_requirements_items)
    # tk_statements_view()

    # ###
    # statements_items = []
    # for statement_id in ids_lst:
    #     statement_item = sql_statements_get_by_id(statement_id)
    #     statements_items.append(statement_item)
    # tk_requirements_statements_view(statements_items)
    
    categories_entry_category_lvl1_text.delete(0, tk.END)
    categories_entry_category_lvl1_text.insert(0, category_lvl1_text)

def tk_categories_move_record(direction):
    selected = categories_tree.selection()
    if not selected: return

    item = selected[0]
    current = categories_tree.item(item, "values")
    current_id = current[0]  # Adjust index to your ID column
    print(f'''CURRENT ID: {current_id}''')
    # return

    conn = sqlite3.connect(db_filepath)
    cur = conn.cursor()
    
    # cur.execute(f"PRAGMA table_info({requirements_table_name})")
    # print([column[1] for column in cur.fetchall()])
    # quit()

    cur.execute(f'''
        SELECT sort_order 
        FROM {categories_table_name} 
        WHERE category_id = ?
    ''', (current_id,))
    current_order = cur.fetchone()[0]
    print(f'''CURRENT ORDER: {current_order}''')
    # quit()

    if direction == "up":
        cur.execute(f'''
            SELECT category_id, sort_order 
            FROM {categories_table_name} 
            WHERE sort_order < ?
            ORDER BY sort_order DESC LIMIT 1
        ''', (current_order,))
    else:
        cur.execute(f'''
            SELECT category_id, sort_order 
            FROM {categories_table_name} 
            WHERE sort_order > ?
            ORDER BY sort_order ASC LIMIT 1
        ''', (current_order,))
    neighbor = cur.fetchone()
    print(f'''neighbor: {neighbor}''')
    # return

    if neighbor:
        neighbor_id, neighbor_order = neighbor
        cur.execute(f"UPDATE {categories_table_name} SET sort_order = ? WHERE category_id = ?",
                    (neighbor_order, current_id))
        cur.execute(f"UPDATE {categories_table_name} SET sort_order = ? WHERE category_id = ?",
                    (current_order, neighbor_id))
        conn.commit()
    conn.close()
    tk_categories_view()

    print(f'CURRENT_ID: {current_id}')
    for item in categories_tree.get_children():
        if categories_tree.item(item, "values")[0] == current_id:
            print(categories_tree.item(item, "values"))
            categories_tree.selection_set(item)
            # categories_tree.focus(item)

            categories_tree.after_idle(
                lambda item=item: categories_tree.focus(item)
            )
            categories_tree.see(item)
            break

    # print(direction)
    # print(current_id)
    # print(f'''CURRENT ORDER: {current_order}''')
    # print(f'''NEIGHBOR ORDER: {neighbor}''')

def tk_categories_requirements_insert():
    if not categories_tree.selection(): return
    item = categories_tree.selection()[0]
    category_id = categories_tree.item(item)["values"][0]
    requirement_id = categories_entry_requirement_id.get()
    requirement_text = categories_text_requirement_text.get("1.0", tk.END).strip()
    # print(category_id)
    # print(requirement_id)
    # print(requirement_text)
    sql_categories_requirements_insert(
        category_id=category_id, 
        requirement_id=requirement_id, 
    )
    tk_requirements_view()
    categories_requirements_items = sql_categories_requirements_get_by_category_id(category_id)
    tk_categories_requirements_view(items=categories_requirements_items)

def tk_categories_requirements_view(items=None):
    # if not items:
        # items = sql_categories_requirements_get_all()
    categories_requirements_tree.delete(*categories_requirements_tree.get_children())
    rows = []
    # print(items)
    for item in items:
        # print(item)
        category_item = sql_categories_get_by_id(int(item['category_id']))
        requirement_item = sql_requirements_get_by_id(int(item['requirement_id']))
        if category_item and requirement_item:
            row = [
                item['category_id'], 
                category_item['category_lvl1_text'],
                category_item['category_lvl2_text'],
                item['requirement_id'],
                requirement_item['requirement_text'],
            ]
            rows.append(row)
    for row in rows:
        categories_requirements_tree.insert("", tk.END, values=list(row))

def tk_categories_requirements_delete(event):
    if not categories_requirements_tree.selection(): return
    item = categories_requirements_tree.selection()[0]
    category_id = categories_requirements_tree.item(item)["values"][0]
    requirement_id = categories_requirements_tree.item(item)["values"][3]
    ###
    sql_categories_requirements_delete(category_id, requirement_id)
    categories_requirements_tree.delete(item)
    tk_requirements_view()



# ----------------------------------------------------------
# TKINTER SPECIFICATIONS
# ----------------------------------------------------------

def tk_specifications_view(items=None):
    if not items:
        items = sql_specifications_get_all()
    # print(items)
    items = sorted(items, key=lambda x: x['sort_order'])
    specifications_tree.delete(*specifications_tree.get_children())
    rows = []
    h1_num = 0
    h2_num = 0
    h3_num = 0
    h4_num = 0
    for item in items:
        level = 0
        if item['specification_heading_4_text'].strip() != '':
            h4_num += 1
            level = 4
        elif item['specification_heading_3_text'].strip() != '':
            h3_num += 1
            h4_num = 0
            level = 3
        elif item['specification_heading_2_text'].strip() != '':
            h4_num = 0
            h3_num = 0
            h2_num += 1
            level = 2
        elif item['specification_heading_1_text'].strip() != '':
            h4_num = 0
            h3_num = 0
            h2_num = 0
            h1_num += 1
            level = 1
        # print(json.dumps(item, indent=4))
        # quit()
        level_text = ''
        if level == 1: level_text = f'{h1_num}.'
        elif level == 2: level_text = f'{h1_num}.{h2_num}'
        elif level == 3: level_text = f'{h1_num}.{h2_num}.{h3_num}'
        elif level == 4: level_text = f'{h1_num}.{h2_num}.{h3_num}.{h4_num}'
        row = [
            item['specification_id'], 
            level_text, 
            item['specification_heading_1_text'],
            item['specification_heading_2_text'],
            item['specification_heading_3_text'],
            item['specification_heading_4_text'],
            item['specification_template_text'],
        ]
        rows.append(row)
    for row in rows:
        specifications_tree.insert("", tk.END, values=list(row))

def tk_specifications_insert():
    specification_heading_1_text = specifications_entry_heading_1_text.get()
    specification_heading_2_text = specifications_entry_heading_2_text.get()
    specification_heading_3_text = specifications_entry_heading_3_text.get()
    specification_heading_4_text = specifications_entry_heading_4_text.get()
    specification_template_text = specifications_entry_template_text.get()
    if specification_heading_1_text.strip() == '':
        print('ERR: specification_heading_1_text text NOT valid')
        return
    specifications_items = sql_specifications_get_all()
    sort_order_last = -1
    for item in specifications_items:
        sort_order = item['sort_order']
        if sort_order_last < item['sort_order']: sort_order_last = item['sort_order']
    sort_order_new = sort_order_last + 1
    # return
    sql_specifications_insert(
        specification_heading_1_text,
        specification_heading_2_text,
        specification_heading_3_text,
        specification_heading_4_text,
        specification_template_text,
        sort_order_new,
    )
    tk_specifications_view()

def tk_specifications_update():
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]

    specification_heading_1_text = specifications_entry_heading_1_text.get()
    specification_heading_2_text = specifications_entry_heading_2_text.get()
    specification_heading_3_text = specifications_entry_heading_3_text.get()
    specification_heading_4_text = specifications_entry_heading_4_text.get()
    specification_template_text = specifications_entry_template_text.get()
    if specification_heading_1_text.strip() == '':
        print('ERR: specification_heading_1_text text NOT valid')
        return
        
    db = sqlite3.connect(db_filepath)
    db.execute(f"""
        UPDATE {specifications_table_name}
        SET 
            specification_heading_1_text=?,
            specification_heading_2_text=?,
            specification_heading_3_text=?,
            specification_heading_4_text=?,
            specification_template_text=?
        WHERE specification_id=?
    """, (
        specification_heading_1_text,
        specification_heading_2_text,
        specification_heading_3_text,
        specification_heading_4_text,
        specification_template_text,
        specification_id,
    ))
    db.commit()
    db.close()

    # # return
    # sql_specifications_update(
    #     specification_heading_1_text,
    #     specification_heading_2_text,
    #     specification_heading_3_text,
    #     specification_heading_4_text,
    #     specification_template_text,
    #     sort_order_new,
    # )
    tk_specifications_view()

def tk_specifications_delete(event):
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    id = specifications_tree.item(item)["values"][0]
    ###
    sql_specifications_delete(id)
    specifications_tree.delete(item)

def tk_specifications_select(event):
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]

    specification_items = sql_specifications_get_by_specification_id(specification_id)
    specification_item = specification_items[0]
    # print(specification_items)

    specification_heading_1_text = specification_item['specification_heading_1_text']
    specification_heading_2_text = specification_item['specification_heading_2_text']
    specification_heading_3_text = specification_item['specification_heading_3_text']
    specification_heading_4_text = specification_item['specification_heading_4_text']
    specification_template_text = specification_item['specification_template_text']

    specifications_entry_heading_1_text.delete(0, tk.END)
    specifications_entry_heading_1_text.insert(0, specification_heading_1_text)
    specifications_entry_heading_2_text.delete(0, tk.END)
    specifications_entry_heading_2_text.insert(0, specification_heading_2_text)
    specifications_entry_heading_3_text.delete(0, tk.END)
    specifications_entry_heading_3_text.insert(0, specification_heading_3_text)
    specifications_entry_heading_4_text.delete(0, tk.END)
    specifications_entry_heading_4_text.insert(0, specification_heading_4_text)
    specifications_entry_template_text.delete(0, tk.END)
    specifications_entry_template_text.insert(0, specification_template_text)

    if specification_template_text == 'modbus':
        specification_modbus_items = sql_specifications_modbus_get_by_specification_id(specification_id)
        print(json.dumps(specification_modbus_items, indent=4))
    elif specification_template_text == 'rs485':
        items = sql_utils.sql_specifications_rs485_get_by_specification_id(
            db_filepath,
            specifications_rs485_table_name,
            specification_id,
        )
        print(json.dumps(items, indent=4))
    elif specification_template_text == 'modbus_register_map':
        specifications_frame_modbus_tabs.select(specifications_frame_center_bottom_modbus_register_map_tab)
        tk_specifications_modbus_register_map_view()
        tk_specifications_modbus_register_map_range_view()
    elif specification_template_text == 'modbus_write':
        specifications_frame_modbus_tabs.select(specifications_frame_center_bottom_modbus_write_tab)
        ###
        item = sql_utils.sql_specifications_modbus_write_get_by_specification_id(
            db_filepath,
            specifications_modbus_write_table_name,
            specification_id,
        )
        print(json.dumps(item, indent=4))
        specifications_modbus_write_intro_text = item['specification_modbus_write_intro_text']
        specification_modbus_write_intro_text = item['specification_modbus_write_intro_text']
        specification_modbus_write_slave_address_text = item['specification_modbus_write_slave_address_text']
        specification_modbus_write_function_code_text = item['specification_modbus_write_function_code_text']
        specification_modbus_write_coil_address_hb_text = item['specification_modbus_write_coil_address_hb_text']
        specification_modbus_write_coil_address_lb_text = item['specification_modbus_write_coil_address_lb_text']
        specification_modbus_write_coil_value_hb_text = item['specification_modbus_write_coil_value_hb_text']
        specification_modbus_write_coil_value_lb_text = item['specification_modbus_write_coil_value_lb_text']
        if specification_modbus_write_intro_text == None: specification_modbus_write_response_intro_text = ''
        specifications_modbus_write_request_text_intro_text.delete("1.0", tk.END)
        specifications_modbus_write_request_text_intro_text.insert("1.0", specifications_modbus_write_intro_text)
        specifications_modbus_write_request_entry_slave_address_text.delete(0, tk.END)
        specifications_modbus_write_request_entry_slave_address_text.insert(0, specification_modbus_write_slave_address_text)
        specifications_modbus_write_request_entry_function_code_text.delete(0, tk.END)
        specifications_modbus_write_request_entry_function_code_text.insert(0, specification_modbus_write_function_code_text)
        specifications_modbus_write_request_entry_coil_address_hb_text.delete(0, tk.END)
        specifications_modbus_write_request_entry_coil_address_hb_text.insert(0, specification_modbus_write_coil_address_hb_text)
        specifications_modbus_write_request_entry_coil_address_lb_text.delete(0, tk.END)
        specifications_modbus_write_request_entry_coil_address_lb_text.insert(0, specification_modbus_write_coil_address_lb_text)
        specifications_modbus_write_request_entry_coil_value_hb_text.delete(0, tk.END)
        specifications_modbus_write_request_entry_coil_value_hb_text.insert(0, specification_modbus_write_coil_value_hb_text)
        specifications_modbus_write_request_entry_coil_value_lb_text.delete(0, tk.END)
        specifications_modbus_write_request_entry_coil_value_lb_text.insert(0, specification_modbus_write_coil_value_lb_text)

        ###
        item = sql_utils.sql_specifications_modbus_write_response_get_by_specification_id(
            db_filepath,
            specifications_modbus_write_response_table_name,
            specification_id,
        )
        print(json.dumps(item, indent=4))
        specification_modbus_write_response_intro_text = item['specification_modbus_write_response_intro_text']
        specification_modbus_write_response_slave_address_text = item['specification_modbus_write_response_slave_address_text']
        specification_modbus_write_response_function_code_text = item['specification_modbus_write_response_function_code_text']
        specification_modbus_write_response_coil_address_hb_text = item['specification_modbus_write_response_coil_address_hb_text']
        specification_modbus_write_response_coil_address_lb_text = item['specification_modbus_write_response_coil_address_lb_text']
        specification_modbus_write_response_coil_value_hb_text = item['specification_modbus_write_response_coil_value_hb_text']
        specification_modbus_write_response_coil_value_lb_text = item['specification_modbus_write_response_coil_value_lb_text']
        if specification_modbus_write_response_intro_text == None: specification_modbus_write_response_intro_text = ''
        # print(specification_modbus_write_response_intro_text)
        # print(specification_modbus_write_response_slave_address_text)
        # print(specification_modbus_write_response_function_code_text)
        # print(specification_modbus_write_response_coil_address_hb_text)
        # print(specification_modbus_write_response_coil_address_lb_text)
        # print(specification_modbus_write_response_coil_value_hb_text)
        # print(specification_modbus_write_response_coil_value_lb_text)
        specifications_modbus_write_response_text_intro_text.delete("1.0", tk.END)
        specifications_modbus_write_response_text_intro_text.insert("1.0", specification_modbus_write_response_intro_text)
        specifications_modbus_write_response_entry_slave_address_text.delete(0, tk.END)
        specifications_modbus_write_response_entry_slave_address_text.insert(0, specification_modbus_write_response_slave_address_text)
        specifications_modbus_write_response_entry_function_code_text.delete(0, tk.END)
        specifications_modbus_write_response_entry_function_code_text.insert(0, specification_modbus_write_response_function_code_text)
        specifications_modbus_write_response_entry_coil_address_hb_text.delete(0, tk.END)
        specifications_modbus_write_response_entry_coil_address_hb_text.insert(0, specification_modbus_write_response_coil_address_hb_text)
        specifications_modbus_write_response_entry_coil_address_lb_text.delete(0, tk.END)
        specifications_modbus_write_response_entry_coil_address_lb_text.insert(0, specification_modbus_write_response_coil_address_lb_text)
        specifications_modbus_write_response_entry_coil_value_hb_text.delete(0, tk.END)
        specifications_modbus_write_response_entry_coil_value_hb_text.insert(0, specification_modbus_write_response_coil_value_hb_text)
        specifications_modbus_write_response_entry_coil_value_lb_text.delete(0, tk.END)
        specifications_modbus_write_response_entry_coil_value_lb_text.insert(0, specification_modbus_write_response_coil_value_lb_text)

    elif specification_template_text == 'modbus_read':
        specifications_frame_modbus_tabs.select(specifications_frame_center_bottom_modbus_read_tab)
        ###
        item = sql_utils.sql_specifications_modbus_read_request_get_by_specification_id(
            db_filepath,
            specifications_modbus_read_request_table_name,
            specification_id,
        )
        print(json.dumps(item, indent=4))
        specification_modbus_read_request_intro_text = item['specification_modbus_read_request_intro_text']
        specification_modbus_read_request_slave_address_text = item['specification_modbus_read_request_slave_address_text']
        specification_modbus_read_request_function_code_text = item['specification_modbus_read_request_function_code_text']
        specification_modbus_read_request_starting_address_hb_text = item['specification_modbus_read_request_starting_address_hb_text']
        specification_modbus_read_request_starting_address_lb_text = item['specification_modbus_read_request_starting_address_lb_text']
        specification_modbus_read_request_quantity_of_registers_hb_text = item['specification_modbus_read_request_quantity_of_registers_hb_text']
        specification_modbus_read_request_quantity_of_registers_lb_text = item['specification_modbus_read_request_quantity_of_registers_lb_text']
        ###
        specifications_modbus_read_request_text_intro_text.delete("1.0", tk.END)
        specifications_modbus_read_request_text_intro_text.insert("1.0", specification_modbus_read_request_intro_text)
        specifications_modbus_read_request_entry_slave_address_text.delete(0, tk.END)
        specifications_modbus_read_request_entry_slave_address_text.insert(0, specification_modbus_read_request_slave_address_text)
        specifications_modbus_read_request_entry_function_code_text.delete(0, tk.END)
        specifications_modbus_read_request_entry_function_code_text.insert(0, specification_modbus_read_request_function_code_text)
        specifications_modbus_read_request_entry_starting_address_hb_text.delete(0, tk.END)
        specifications_modbus_read_request_entry_starting_address_hb_text.insert(0, specification_modbus_read_request_starting_address_hb_text)
        specifications_modbus_read_request_entry_starting_address_lb_text.delete(0, tk.END)
        specifications_modbus_read_request_entry_starting_address_lb_text.insert(0, specification_modbus_read_request_starting_address_lb_text)
        specifications_modbus_read_request_entry_quantity_of_registers_hb_text.delete(0, tk.END)
        specifications_modbus_read_request_entry_quantity_of_registers_hb_text.insert(0, specification_modbus_read_request_quantity_of_registers_hb_text)
        specifications_modbus_read_request_entry_quantity_of_registers_lb_text.delete(0, tk.END)
        specifications_modbus_read_request_entry_quantity_of_registers_lb_text.insert(0, specification_modbus_read_request_quantity_of_registers_lb_text)
        ###
        ###
        ###
        # jump
        specifications_frame_modbus_tabs.select(specifications_frame_center_bottom_modbus_read_tab)
        ###
        item = sql_utils.sql_specifications_modbus_read_response_get_by_specification_id(
            db_filepath,
            specifications_modbus_read_response_table_name,
            specification_id,
        )
        print(json.dumps(item, indent=4))
        specification_modbus_read_response_intro_text = item['specification_modbus_read_response_intro_text']
        specification_modbus_read_response_slave_address_text = item['specification_modbus_read_response_slave_address_text']
        specification_modbus_read_response_function_code_text = item['specification_modbus_read_response_function_code_text']
        specification_modbus_read_response_byte_count_text = item['specification_modbus_read_response_byte_count_text']
        specification_modbus_read_response_register_data_hb_text = item['specification_modbus_read_response_register_data_hb_text']
        specification_modbus_read_response_register_data_lb_text = item['specification_modbus_read_response_register_data_lb_text']
        ###
        specifications_modbus_read_response_text_intro_text.delete("1.0", tk.END)
        specifications_modbus_read_response_text_intro_text.insert("1.0", specification_modbus_read_response_intro_text)
        specifications_modbus_read_response_entry_slave_address_text.delete(0, tk.END)
        specifications_modbus_read_response_entry_slave_address_text.insert(0, specification_modbus_read_response_slave_address_text)
        specifications_modbus_read_response_entry_function_code_text.delete(0, tk.END)
        specifications_modbus_read_response_entry_function_code_text.insert(0, specification_modbus_read_response_function_code_text)
        specifications_modbus_read_response_entry_byte_count_text.delete(0, tk.END)
        specifications_modbus_read_response_entry_byte_count_text.insert(0, specification_modbus_read_response_byte_count_text)
        specifications_modbus_read_response_entry_register_data_hb_text.delete(0, tk.END)
        specifications_modbus_read_response_entry_register_data_hb_text.insert(0, specification_modbus_read_response_register_data_hb_text)
        specifications_modbus_read_response_entry_register_data_lb_text.delete(0, tk.END)
        specifications_modbus_read_response_entry_register_data_lb_text.insert(0, specification_modbus_read_response_register_data_lb_text)
    ###
    elif specification_template_text == 'modbus_fc01':
        specifications_frame_modbus_tabs.select(specifications_frame_center_bottom_modbus_function_tab)
        ###
        sql_items = sql_utils.sql__get_all__by_specification_id__new(
            db_filepath,
            specifications_modbus_function_fc01_table_name,
            specification_id,
        )
        sql_item = sql_items[0]
        print(json.dumps(sql_item, indent=4))
        # quit()
        specification_modbus_function_fc01_request_intro_text = sql_item['specification_modbus_function_fc01_request_intro_text']
        specification_modbus_function_fc01_request_starting_address_text = sql_item['specification_modbus_function_fc01_request_starting_address_text']
        specification_modbus_function_fc01_request_quantity_of_coils_text = sql_item['specification_modbus_function_fc01_request_quantity_of_coils_text']
        specification_modbus_function_fc01_response_intro_text = sql_item['specification_modbus_function_fc01_response_intro_text']
        specification_modbus_function_fc01_response_byte_count_text = sql_item['specification_modbus_function_fc01_response_byte_count_text']
        specification_modbus_function_fc01_response_coil_status_text = sql_item['specification_modbus_function_fc01_response_coil_status_text']

        ###
        specifications_modbus_function_fc01_request_text_intro_text.delete("1.0", tk.END)
        specifications_modbus_function_fc01_request_text_intro_text.insert("1.0", specification_modbus_function_fc01_request_intro_text)
        specifications_modbus_function_fc01_request_entry_starting_address_text.delete(0, tk.END)
        specifications_modbus_function_fc01_request_entry_starting_address_text.insert(0, specification_modbus_function_fc01_request_starting_address_text)
        specifications_modbus_function_fc01_request_entry_quantity_of_coils_text.delete(0, tk.END)
        specifications_modbus_function_fc01_request_entry_quantity_of_coils_text.insert(0, specification_modbus_function_fc01_request_quantity_of_coils_text)
        
        specifications_modbus_function_fc01_response_text_intro_text.delete("1.0", tk.END)
        specifications_modbus_function_fc01_response_text_intro_text.insert("1.0", specification_modbus_function_fc01_response_intro_text)
        specifications_modbus_function_fc01_response_entry_byte_count_text.delete(0, tk.END)
        specifications_modbus_function_fc01_response_entry_byte_count_text.insert(0, specification_modbus_function_fc01_response_byte_count_text)
        specifications_modbus_function_fc01_response_entry_coil_status_text.delete(0, tk.END)
        specifications_modbus_function_fc01_response_entry_coil_status_text.insert(0, specification_modbus_function_fc01_response_coil_status_text)
        
        # specifications_modbus_function_fc01_request_entry_starting_address_hb_text.delete(0, tk.END)
        # specifications_modbus_function_fc01_request_entry_starting_address_hb_text.insert(0, specification_modbus_read_request_starting_address_hb_text)
        # specifications_modbus_function_fc01_request_entry_starting_address_lb_text.delete(0, tk.END)
        # specifications_modbus_function_fc01_request_entry_starting_address_lb_text.insert(0, specification_modbus_read_request_starting_address_lb_text)
        # specifications_modbus_function_fc01_request_entry_quantity_of_registers_hb_text.delete(0, tk.END)
        # specifications_modbus_function_fc01_request_entry_quantity_of_registers_hb_text.insert(0, specification_modbus_read_request_quantity_of_registers_hb_text)
        # specifications_modbus_function_fc01_request_entry_quantity_of_registers_lb_text.delete(0, tk.END)
        # specifications_modbus_function_fc01_request_entry_quantity_of_registers_lb_text.insert(0, specification_modbus_read_request_quantity_of_registers_lb_text)
        
        """
        ###
        ###
        ###
        specifications_frame_modbus_tabs.select(specifications_frame_center_bottom_modbus_read_tab)
        ###
        item = sql_utils.sql_specifications_modbus_read_response_get_by_specification_id(
            db_filepath,
            specifications_modbus_read_response_table_name,
            specification_id,
        )
        print(json.dumps(item, indent=4))
        specification_modbus_read_response_intro_text = item['specification_modbus_read_response_intro_text']
        specification_modbus_read_response_slave_address_text = item['specification_modbus_read_response_slave_address_text']
        specification_modbus_read_response_function_code_text = item['specification_modbus_read_response_function_code_text']
        specification_modbus_read_response_byte_count_text = item['specification_modbus_read_response_byte_count_text']
        specification_modbus_read_response_register_data_hb_text = item['specification_modbus_read_response_register_data_hb_text']
        specification_modbus_read_response_register_data_lb_text = item['specification_modbus_read_response_register_data_lb_text']
        ###
        specifications_modbus_read_response_entry_slave_address_text
        specifications_modbus_read_response_text_intro_text.delete("1.0", tk.END)
        specifications_modbus_read_response_text_intro_text.insert("1.0", specification_modbus_read_response_intro_text)
        specifications_modbus_read_response_entry_slave_address_text.delete(0, tk.END)
        specifications_modbus_read_response_entry_slave_address_text.insert(0, specification_modbus_read_response_slave_address_text)
        specifications_modbus_read_response_entry_function_code_text.delete(0, tk.END)
        specifications_modbus_read_response_entry_function_code_text.insert(0, specification_modbus_read_response_function_code_text)
        specifications_modbus_read_response_entry_byte_count_text.delete(0, tk.END)
        specifications_modbus_read_response_entry_byte_count_text.insert(0, specification_modbus_read_response_byte_count_text)
        specifications_modbus_read_response_entry_register_data_hb_text.delete(0, tk.END)
        specifications_modbus_read_response_entry_register_data_hb_text.insert(0, specification_modbus_read_response_register_data_hb_text)
        specifications_modbus_read_response_entry_register_data_lb_text.delete(0, tk.END)
        specifications_modbus_read_response_entry_register_data_lb_text.insert(0, specification_modbus_read_response_register_data_lb_text)
        """###
    # jump
    elif specification_template_text == 'modbus_fc05':
        specifications_frame_modbus_tabs.select(specifications_frame_center_bottom_modbus_function_tab)
        specifications_frame_modbus_function_tabs.select(specifications_frame_center_bottom_modbus_function_fc05_tab)
        ###
        sql_items = sql_utils.sql__get_all__by_specification_id__new(
            db_filepath,
            specifications_modbus_function_fc05_table_name,
            specification_id,
        )
        sql_item = sql_items[0]
        print(json.dumps(sql_item, indent=4))
        # quit()
        specification_modbus_function_fc05_request_intro_text = sql_item['specification_modbus_function_fc05_request_intro_text']
        specification_modbus_function_fc05_request_output_address_text = sql_item['specification_modbus_function_fc05_request_output_address_text']
        specification_modbus_function_fc05_request_output_value_text = sql_item['specification_modbus_function_fc05_request_output_value_text']
        specification_modbus_function_fc05_response_intro_text = sql_item['specification_modbus_function_fc05_response_intro_text']
        specification_modbus_function_fc05_response_output_address_text = sql_item['specification_modbus_function_fc05_response_output_address_text']
        specification_modbus_function_fc05_response_output_value_text = sql_item['specification_modbus_function_fc05_response_output_value_text']

        ###
        specifications_modbus_function_fc05_request_text_intro_text.delete("1.0", tk.END)
        specifications_modbus_function_fc05_request_text_intro_text.insert("1.0", specification_modbus_function_fc05_request_intro_text)
        specifications_modbus_function_fc05_request_entry_output_address_text.delete(0, tk.END)
        specifications_modbus_function_fc05_request_entry_output_address_text.insert(0, specification_modbus_function_fc05_request_output_address_text)
        specifications_modbus_function_fc05_request_entry_output_value_text.delete(0, tk.END)
        specifications_modbus_function_fc05_request_entry_output_value_text.insert(0, specification_modbus_function_fc05_request_output_value_text)
        
        specifications_modbus_function_fc05_response_text_intro_text.delete("1.0", tk.END)
        specifications_modbus_function_fc05_response_text_intro_text.insert("1.0", specification_modbus_function_fc05_response_intro_text)
        specifications_modbus_function_fc05_response_entry_output_address_text.delete(0, tk.END)
        specifications_modbus_function_fc05_response_entry_output_address_text.insert(0, specification_modbus_function_fc05_response_output_address_text)
        specifications_modbus_function_fc05_response_entry_output_value_text.delete(0, tk.END)
        specifications_modbus_function_fc05_response_entry_output_value_text.insert(0, specification_modbus_function_fc05_response_output_value_text)
        

def tk_specifications_move_record(direction):
    selected = specifications_tree.selection()
    if not selected: return

    item = selected[0]
    current = specifications_tree.item(item, "values")
    current_id = current[0]  # Adjust index to your ID column
    print(f'''CURRENT ID: {current_id}''')
    # return

    conn = sqlite3.connect(db_filepath)
    cur = conn.cursor()
    
    # cur.execute(f"PRAGMA table_info({requirements_table_name})")
    # print([column[1] for column in cur.fetchall()])
    # quit()

    cur.execute(f'''
        SELECT sort_order 
        FROM {specifications_table_name} 
        WHERE specification_id = ?
    ''', (current_id,))
    current_order = cur.fetchone()[0]
    print(f'''CURRENT ORDER: {current_order}''')
    # quit()

    if direction == "up":
        cur.execute(f'''
            SELECT specification_id, sort_order 
            FROM {specifications_table_name} 
            WHERE sort_order < ?
            ORDER BY sort_order DESC LIMIT 1
        ''', (current_order,))
    else:
        cur.execute(f'''
            SELECT specification_id, sort_order 
            FROM {specifications_table_name} 
            WHERE sort_order > ?
            ORDER BY sort_order ASC LIMIT 1
        ''', (current_order,))
    neighbor = cur.fetchone()
    print(f'''neighbor: {neighbor}''')
    # return

    if neighbor:
        neighbor_id, neighbor_order = neighbor
        cur.execute(f"UPDATE {specifications_table_name} SET sort_order = ? WHERE specification_id = ?",
                    (neighbor_order, current_id))
        cur.execute(f"UPDATE {specifications_table_name} SET sort_order = ? WHERE specification_id = ?",
                    (current_order, neighbor_id))
        conn.commit()
    conn.close()
    tk_specifications_view()

    print(f'CURRENT_ID: {current_id}')
    for item in specifications_tree.get_children():
        if specifications_tree.item(item, "values")[0] == current_id:
            print(specifications_tree.item(item, "values"))
            specifications_tree.selection_set(item)
            # specifications_tree.focus(item)

            specifications_tree.after_idle(
                lambda item=item: specifications_tree.focus(item)
            )
            specifications_tree.see(item)
            break

    # print(direction)
    # print(current_id)
    # print(f'''CURRENT ORDER: {current_order}''')
    # print(f'''NEIGHBOR ORDER: {neighbor}''')

def tk_specifications_modbus_set():
    specification_modbus_mode_text = specifications_modbus_entry_mode_text.get()
    specification_modbus_role_text = specifications_modbus_entry_role_text.get()
    specification_modbus_baud_rate_text = specifications_modbus_entry_baud_rate_text.get()
    specification_modbus_device_id_text = specifications_modbus_entry_device_id_text.get()
    specification_modbus_data_bits_text = specifications_modbus_entry_data_bits_text.get()
    specification_modbus_stop_bits_text = specifications_modbus_entry_stop_bits_text.get()
    specification_modbus_parity_text = specifications_modbus_entry_parity_text.get()
    if specification_modbus_mode_text.strip() == '':
        print('ERR: specification_modbus_mode_text text NOT valid')
        return
    if specification_modbus_role_text.strip() == '':
        print('ERR: specification_modbus_role_text text NOT valid')
        return
    if specification_modbus_baud_rate_text.strip() == '':
        print('ERR: specification_modbus_baud_rate_text text NOT valid')
        return
    if specification_modbus_device_id_text.strip() == '':
        print('ERR: specification_modbus_device_id_text text NOT valid')
        return
    if specification_modbus_data_bits_text.strip() == '':
        print('ERR: specification_modbus_device_id_text text NOT valid')
        return
    if specification_modbus_stop_bits_text.strip() == '':
        print('ERR: specification_modbus_device_id_text text NOT valid')
        return
    if specification_modbus_parity_text.strip() == '':
        print('ERR: specification_modbus_device_id_text text NOT valid')
        return
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    print(specification_id)
    fields = {
        'specification_id': specification_id,
        'specification_modbus_mode_text': specification_modbus_mode_text,
        'specification_modbus_role_text': specification_modbus_role_text,
        'specification_modbus_baud_rate_text': specification_modbus_baud_rate_text,
        'specification_modbus_device_id_text': specification_modbus_device_id_text,
        'specification_modbus_data_bits_text': specification_modbus_data_bits_text,
        'specification_modbus_stop_bits_text': specification_modbus_stop_bits_text,
        'specification_modbus_parity_text': specification_modbus_parity_text,
    }
    # sql_utils.sql__drop__new(
    #     db_filepath, 
    #     specifications_modbus_table_name,
    # )
    sql_utils.sql__set__new(
        db_filepath,
        specifications_modbus_table_name,
        specification_id,
        fields,
    )
    # specifications_modbus_general_fields
    # sql_specifications_modbus_set(
    #     specification_id,
    #     specification_modbus_mode_text,
    #     specification_modbus_role_text,
    #     specification_modbus_baud_rate_text,
    #     specification_modbus_device_id_text,
    #     specification_modbus_data_bits_text,
    #     specification_modbus_stop_bits_text,
    #     specification_modbus_parity_text,
    # )
    # tk_specifications_view()

def tk_specifications_modbus_delete():
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    ###
    sql_specifications_modbus_delete(specification_id)
    # specifications_tree.delete(item)

def tk_specifications_rs485_set():
    specification_rs485_wires_text = specifications_rs485_entry_wires_text.get()
    if specification_rs485_wires_text.strip() == '':
        print('ERR: specification_rs485_wires_text text NOT valid')
        return
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    print(specification_id)
    sql_utils.sql_specifications_rs485_set(
        db_filepath,
        specifications_rs485_table_name,
        specification_id,
        specification_rs485_wires_text,
    )
    res = sql_utils.sql_specifications_rs485_get_all(
        db_filepath, 
        specifications_rs485_table_name,
    )
    print(res)
    
def tk_specifications_rs485_delete():
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    ###
    sql_utils.sql_specifications_rs485_delete(
        db_filepath,
        specifications_rs485_table_name,
        specification_id,
    )
    # specifications_tree.delete(item)

def tk_specifications_modbus_write_set():
    specifications_modbus_write_request_intro_text = specifications_modbus_write_request_text_intro_text.get("1.0", tk.END)
    specifications_modbus_write_request_slave_address_text = specifications_modbus_write_request_entry_slave_address_text.get()
    specifications_modbus_write_request_function_code_text = specifications_modbus_write_request_entry_function_code_text.get()
    specifications_modbus_write_request_coil_address_hb_text = specifications_modbus_write_request_entry_coil_address_hb_text.get()
    specifications_modbus_write_request_coil_address_lb_text = specifications_modbus_write_request_entry_coil_address_lb_text.get()
    specifications_modbus_write_request_coil_value_hb_text = specifications_modbus_write_request_entry_coil_value_hb_text.get()
    specifications_modbus_write_request_coil_value_lb_text = specifications_modbus_write_request_entry_coil_value_lb_text.get()
    if specifications_modbus_write_request_intro_text.strip() == '':
        print('ERR: specifications_modbus_write_request_intro_text text NOT valid')
        return
    if specifications_modbus_write_request_slave_address_text.strip() == '':
        print('ERR: specifications_modbus_write_request_slave_address_text text NOT valid')
        return
    if specifications_modbus_write_request_function_code_text.strip() == '':
        print('ERR: specifications_modbus_write_request_function_code_text text NOT valid')
        return
    if specifications_modbus_write_request_coil_address_hb_text.strip() == '':
        print('ERR: specifications_modbus_write_request_coil_address_hb_text text NOT valid')
        return
    if specifications_modbus_write_request_coil_address_lb_text.strip() == '':
        print('ERR: specifications_modbus_write_request_coil_address_lb_text text NOT valid')
        return
    if specifications_modbus_write_request_coil_value_hb_text.strip() == '':
        print('ERR: specifications_modbus_write_request_coil_value_hb_text text NOT valid')
        return
    if specifications_modbus_write_request_coil_value_lb_text.strip() == '':
        print('ERR: specifications_modbus_write_request_coil_value_lb_text text NOT valid')
        return
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    ###
    specification_fields = [
        specifications_modbus_write_request_intro_text,
        specifications_modbus_write_request_slave_address_text,
        specifications_modbus_write_request_function_code_text,
        specifications_modbus_write_request_coil_address_hb_text,
        specifications_modbus_write_request_coil_address_lb_text,
        specifications_modbus_write_request_coil_value_hb_text,
        specifications_modbus_write_request_coil_value_lb_text,
    ]
    sql_utils.sql_specifications_modbus_write_set(
        db_filepath,
        specifications_modbus_write_table_name,
        specification_id,
        specification_fields,
    )
    res = sql_utils.sql_specifications_modbus_write_get_all(
        db_filepath, 
        specifications_modbus_write_table_name,
    )
    print(res)
    ################################################################################
    ################################################################################
    ################################################################################
    specifications_modbus_write_response_intro_text = specifications_modbus_write_response_text_intro_text.get("1.0", tk.END)
    specifications_modbus_write_response_slave_address_text = specifications_modbus_write_response_entry_slave_address_text.get()
    specifications_modbus_write_response_function_code_text = specifications_modbus_write_response_entry_function_code_text.get()
    specifications_modbus_write_response_coil_address_hb_text = specifications_modbus_write_response_entry_coil_address_hb_text.get()
    specifications_modbus_write_response_coil_address_lb_text = specifications_modbus_write_response_entry_coil_address_lb_text.get()
    specifications_modbus_write_response_coil_value_hb_text = specifications_modbus_write_response_entry_coil_value_hb_text.get()
    specifications_modbus_write_response_coil_value_lb_text = specifications_modbus_write_response_entry_coil_value_lb_text.get()
    if specifications_modbus_write_response_intro_text.strip() == '':
        print('ERR: specifications_modbus_write_response_intro_text text NOT valid')
        return
    if specifications_modbus_write_response_slave_address_text.strip() == '':
        print('ERR: specifications_modbus_write_response_slave_address_text text NOT valid')
        return
    if specifications_modbus_write_response_function_code_text.strip() == '':
        print('ERR: specifications_modbus_write_response_function_code_text text NOT valid')
        return
    if specifications_modbus_write_response_coil_address_hb_text.strip() == '':
        print('ERR: specifications_modbus_write_response_coil_address_hb_text text NOT valid')
        return
    if specifications_modbus_write_response_coil_address_lb_text.strip() == '':
        print('ERR: specifications_modbus_write_response_coil_address_lb_text text NOT valid')
        return
    if specifications_modbus_write_response_coil_value_hb_text.strip() == '':
        print('ERR: specifications_modbus_write_response_coil_value_hb_text text NOT valid')
        return
    if specifications_modbus_write_response_coil_value_lb_text.strip() == '':
        print('ERR: specifications_modbus_write_response_coil_value_lb_text text NOT valid')
        return
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    ###
    specification_fields = [
        specifications_modbus_write_response_intro_text,
        specifications_modbus_write_response_slave_address_text,
        specifications_modbus_write_response_function_code_text,
        specifications_modbus_write_response_coil_address_hb_text,
        specifications_modbus_write_response_coil_address_lb_text,
        specifications_modbus_write_response_coil_value_hb_text,
        specifications_modbus_write_response_coil_value_lb_text,
    ]
    sql_utils.sql_specifications_modbus_write_response_set(
        db_filepath,
        specifications_modbus_write_response_table_name,
        specification_id,
        specification_fields,
    )
    res = sql_utils.sql_specifications_modbus_write_response_get_all(
        db_filepath, 
        specifications_modbus_write_response_table_name,
    )
    print(json.dumps(res, indent=4))

def tk_specifications_modbus_write_delete():
    pass

def tk_specifications_modbus_read_set():
    specifications_modbus_read_request_intro_text = specifications_modbus_read_request_text_intro_text.get("1.0", tk.END)
    specifications_modbus_read_request_slave_address_text = specifications_modbus_read_request_entry_slave_address_text.get()
    specifications_modbus_read_request_function_code_text = specifications_modbus_read_request_entry_function_code_text.get()
    specifications_modbus_read_request_starting_address_hb_text = specifications_modbus_read_request_entry_starting_address_hb_text.get()
    specifications_modbus_read_request_starting_address_lb_text = specifications_modbus_read_request_entry_starting_address_lb_text.get()
    specifications_modbus_read_request_quantity_of_registers_hb_text = specifications_modbus_read_request_entry_quantity_of_registers_hb_text.get()
    specifications_modbus_read_request_quantity_of_registers_lb_text = specifications_modbus_read_request_entry_quantity_of_registers_lb_text.get()
    if specifications_modbus_read_request_intro_text.strip() == '':
        print('ERR: specifications_modbus_read_request_intro_text text NOT valid')
        return
    if specifications_modbus_read_request_slave_address_text.strip() == '':
        print('ERR: specifications_modbus_read_request_slave_address_text text NOT valid')
        return
    if specifications_modbus_read_request_function_code_text.strip() == '':
        print('ERR: specifications_modbus_read_request_function_code_text text NOT valid')
        return
    if specifications_modbus_read_request_starting_address_hb_text.strip() == '':
        print('ERR: specifications_modbus_read_request_starting_address_hb_text text NOT valid')
        return
    if specifications_modbus_read_request_starting_address_lb_text.strip() == '':
        print('ERR: specifications_modbus_read_request_starting_address_lb_text text NOT valid')
        return
    if specifications_modbus_read_request_quantity_of_registers_hb_text.strip() == '':
        print('ERR: specifications_modbus_read_request_quantity_of_registers_hb_text text NOT valid')
        return
    if specifications_modbus_read_request_quantity_of_registers_lb_text.strip() == '':
        print('ERR: specifications_modbus_read_request_quantity_of_registers_lb_text text NOT valid')
        return
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    ###
    specification_fields = [
        specifications_modbus_read_request_intro_text,
        specifications_modbus_read_request_slave_address_text,
        specifications_modbus_read_request_function_code_text,
        specifications_modbus_read_request_starting_address_hb_text,
        specifications_modbus_read_request_starting_address_lb_text,
        specifications_modbus_read_request_quantity_of_registers_hb_text,
        specifications_modbus_read_request_quantity_of_registers_lb_text,
    ]
    sql_utils.sql_specifications_modbus_read_request_set(
        db_filepath,
        specifications_modbus_read_request_table_name,
        specification_id,
        specification_fields,
    )
    res = sql_utils.sql_specifications_modbus_read_request_get_all(
        db_filepath, 
        specifications_modbus_read_request_table_name,
    )
    print(res)
    ###
    ###
    ###
    specifications_modbus_read_response_intro_text = specifications_modbus_read_response_text_intro_text.get("1.0", tk.END)
    specifications_modbus_read_response_slave_address_text = specifications_modbus_read_response_entry_slave_address_text.get()
    specifications_modbus_read_response_function_code_text = specifications_modbus_read_response_entry_function_code_text.get()
    specifications_modbus_read_response_byte_count_text = specifications_modbus_read_response_entry_byte_count_text.get()
    specifications_modbus_read_response_register_data_hb_text = specifications_modbus_read_response_entry_register_data_hb_text.get()
    specifications_modbus_read_response_register_data_lb_text = specifications_modbus_read_response_entry_register_data_lb_text.get()
    if specifications_modbus_read_response_intro_text.strip() == '':
        print('ERR: specifications_modbus_read_response_intro_text text NOT valid')
        return
    if specifications_modbus_read_response_slave_address_text.strip() == '':
        print('ERR: specifications_modbus_read_response_slave_address_text text NOT valid')
        return
    if specifications_modbus_read_response_function_code_text.strip() == '':
        print('ERR: specifications_modbus_read_response_function_code_text text NOT valid')
        return
    if specifications_modbus_read_response_byte_count_text.strip() == '':
        print('ERR: specifications_modbus_read_response_byte_count_text text NOT valid')
        return
    if specifications_modbus_read_response_register_data_hb_text.strip() == '':
        print('ERR: specifications_modbus_read_response_register_data_hb_text text NOT valid')
        return
    if specifications_modbus_read_response_register_data_lb_text.strip() == '':
        print('ERR: specifications_modbus_read_response_register_data_lb_text text NOT valid')
        return
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    ###
    specification_fields = [
        specifications_modbus_read_response_intro_text,
        specifications_modbus_read_response_slave_address_text,
        specifications_modbus_read_response_function_code_text,
        specifications_modbus_read_response_byte_count_text,
        specifications_modbus_read_response_register_data_hb_text,
        specifications_modbus_read_response_register_data_lb_text,
    ]
    sql_utils.sql_specifications_modbus_read_response_set(
        db_filepath,
        specifications_modbus_read_response_table_name,
        specification_id,
        specification_fields,
    )
    res = sql_utils.sql_specifications_modbus_read_response_get_all(
        db_filepath,
        specifications_modbus_read_response_table_name,
    )
    print(res)

def tk_specifications_modbus_read_delete():
    pass


# ----------------------------------------------------------
# TKINTER SPECIFICATIONS MODBUS REGISTER MAP
# ----------------------------------------------------------

def tk_specifications_modbus_register_map_view(items=None):
    if not items:
        items = sql_utils.sql_specifications_modbus_register_map_get_all(
            db_filepath,
            specifications_modbus_register_map_table_name,
        )
    items = sorted(items, key=lambda x: x['sort_order'])
    specifications_modbus_register_map_tree.delete(*specifications_modbus_register_map_tree.get_children())
    print(items)
    rows = []
    for item in items:
        row = [
            item['specification_id'],
            item['specification_modbus_register_map_id'],
            item['specification_modbus_register_map_address_text'],
            item['specification_modbus_register_map_parameter_text'],
        ]
        rows.append(row)
    for row in rows:
        specifications_modbus_register_map_tree.insert("", tk.END, values=list(row))

def tk_specifications_modbus_register_map_insert():
    specifications_modbus_write_register_map_modify_address_text = specifications_modbus_write_register_map_modify_entry_address_text.get()
    specifications_modbus_write_register_map_modify_parameter_text = specifications_modbus_write_register_map_modify_entry_parameter_text.get()
    if specifications_modbus_write_register_map_modify_address_text.strip() == '':
        print('ERR: specifications_modbus_write_register_map_modify_address_text text NOT valid')
        return
    if specifications_modbus_write_register_map_modify_parameter_text.strip() == '':
        print('ERR: specifications_modbus_write_register_map_modify_parameter_text text NOT valid')
        return
    ###
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    ###
    specifications_items = sql_utils.sql_specifications_modbus_register_map_get_all(
        db_filepath,
        specifications_modbus_register_map_table_name,
    )
    sort_order_last = -1
    for item in specifications_items:
        sort_order = item['sort_order']
        if sort_order_last < item['sort_order']: sort_order_last = item['sort_order']
    sort_order_new = sort_order_last + 1
    ###
    sql_utils.sql_specifications_modbus_register_map_insert(
        db_filepath,
        specifications_modbus_register_map_table_name,
        specifications_modbus_write_register_map_modify_address_text,
        specifications_modbus_write_register_map_modify_parameter_text,
        sort_order_new,
        specification_id,
    )
    tk_specifications_modbus_register_map_view()

    pass
    """
    specifications_items = sql_specifications_get_all()
    sort_order_last = -1
    for item in specifications_items:
        sort_order = item['sort_order']
        if sort_order_last < item['sort_order']: sort_order_last = item['sort_order']
    sort_order_new = sort_order_last + 1
    # return
    """

def tk_specifications_modbus_register_map_update():
    if not specifications_modbus_register_map_tree.selection(): return
    item = specifications_modbus_register_map_tree.selection()[0]
    specification_modbus_register_map_id = specifications_modbus_register_map_tree.item(item)["values"][1]
    print(specification_modbus_register_map_id)
    ###
    specifications_modbus_write_register_map_modify_address_text = specifications_modbus_write_register_map_modify_entry_address_text.get()
    specifications_modbus_write_register_map_modify_parameter_text = specifications_modbus_write_register_map_modify_entry_parameter_text.get()
    if specifications_modbus_write_register_map_modify_address_text.strip() == '':
        print('ERR: specifications_modbus_write_register_map_modify_address_text text NOT valid')
        return
    if specifications_modbus_write_register_map_modify_parameter_text.strip() == '':
        print('ERR: specifications_modbus_write_register_map_modify_parameter_text text NOT valid')
        return
    ###
    db = sqlite3.connect(db_filepath)
    db.execute(f"""
        UPDATE {specifications_modbus_register_map_table_name}
        SET 
            specification_modbus_register_map_address_text=?,
            specification_modbus_register_map_parameter_text=?
        WHERE specification_modbus_register_map_id=?
    """, (
        specifications_modbus_write_register_map_modify_address_text,
        specifications_modbus_write_register_map_modify_parameter_text,
        specification_modbus_register_map_id,
    ))
    db.commit()
    db.close()
    tk_specifications_modbus_register_map_view()

def tk_specifications_modbus_register_map_delete(event):
    print('here')
    if not specifications_modbus_register_map_tree.selection(): return
    item = specifications_modbus_register_map_tree.selection()[0]
    id = specifications_modbus_register_map_tree.item(item)["values"][1]
    ###
    # sql_specifications_delete(id)
    sql_utils.sql_specifications_modbus_register_map_delete(
        db_filepath,
        specifications_modbus_register_map_table_name,
        id,
    )
    specifications_modbus_register_map_tree.delete(item)

def tk_specifications_modbus_register_map_move_record(direction):
    selected = specifications_modbus_register_map_tree.selection()
    if not selected: return

    item = selected[0]
    current = specifications_modbus_register_map_tree.item(item, "values")
    current_id = current[1]  # Adjust index to your ID column
    print(f'''CURRENT ID: {current_id}''')
    # return

    conn = sqlite3.connect(db_filepath)
    cur = conn.cursor()
    
    # cur.execute(f"PRAGMA table_info({specifications_modbus_register_map_table_name})")
    # print([column[1] for column in cur.fetchall()])
    # quit()

    cur.execute(f'''
        SELECT sort_order 
        FROM {specifications_modbus_register_map_table_name} 
        WHERE specification_modbus_register_map_id = ?
    ''', (current_id,))
    current_order = cur.fetchone()[0]
    print(f'''CURRENT ORDER: {current_order}''')
    # quit()

    if direction == "up":
        cur.execute(f'''
            SELECT specification_modbus_register_map_id, sort_order 
            FROM {specifications_modbus_register_map_table_name} 
            WHERE sort_order < ?
            ORDER BY sort_order DESC LIMIT 1
        ''', (current_order,))
    else:
        cur.execute(f'''
            SELECT specification_modbus_register_map_id, sort_order 
            FROM {specifications_modbus_register_map_table_name} 
            WHERE sort_order > ?
            ORDER BY sort_order ASC LIMIT 1
        ''', (current_order,))
    neighbor = cur.fetchone()
    print(f'''neighbor: {neighbor}''')
    # return

    if neighbor:
        neighbor_id, neighbor_order = neighbor
        cur.execute(f"UPDATE {specifications_modbus_register_map_table_name} SET sort_order = ? WHERE specification_modbus_register_map_id = ?",
                    (neighbor_order, current_id))
        cur.execute(f"UPDATE {specifications_modbus_register_map_table_name} SET sort_order = ? WHERE specification_modbus_register_map_id = ?",
                    (current_order, neighbor_id))
        conn.commit()
    conn.close()
    tk_specifications_modbus_register_map_view()

    print(f'CURRENT_ID: {current_id}')
    for item in specifications_modbus_register_map_tree.get_children():
        if specifications_modbus_register_map_tree.item(item, "values")[1] == current_id:
            print(specifications_modbus_register_map_tree.item(item, "values"))
            specifications_modbus_register_map_tree.selection_set(item)
            # specifications_modbus_register_map_tree.focus(item)

            specifications_modbus_register_map_tree.after_idle(
                lambda item=item: specifications_modbus_register_map_tree.focus(item)
            )
            specifications_modbus_register_map_tree.see(item)
            break

    # print(direction)
    # print(current_id)
    # print(f'''CURRENT ORDER: {current_order}''')
    # print(f'''NEIGHBOR ORDER: {neighbor}''')

def tk_specifications_modbus_register_map_range_insert():
    specifications_modbus_write_register_map_range_modify_address_start_text = specifications_modbus_write_register_map_range_modify_entry_address_start_text.get()
    specifications_modbus_write_register_map_range_modify_address_end_text = specifications_modbus_write_register_map_range_modify_entry_address_end_text.get()
    specifications_modbus_write_register_map_range_modify_category_text = specifications_modbus_write_register_map_range_modify_entry_category_text.get()
    if specifications_modbus_write_register_map_range_modify_address_start_text.strip() == '':
        print('ERR: specifications_modbus_write_register_map_range_modify_address_start_text text NOT valid')
        return
    if specifications_modbus_write_register_map_range_modify_address_end_text.strip() == '':
        print('ERR: specifications_modbus_write_register_map_range_modify_address_end_text text NOT valid')
        return
    if specifications_modbus_write_register_map_range_modify_category_text.strip() == '':
        print('ERR: specifications_modbus_write_register_map_range_modify_category_text text NOT valid')
        return
    ###
    if not specifications_tree.selection(): 
        print('ERR: spepcifications_tree item NOT selected')
        return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    ###
    # TODO: remove
    # sql_utils.sql__drop(
    #     db_filepath,
    #     specifications_modbus_register_map_range_table_name,
    # )

    specifications_items = sql_utils.sql__get_all(
        db_filepath,
        specifications_modbus_register_map_range_table_name,
    )
    # print('here')
    # print(specifications_items)
    # return
    sort_order_last = -1
    for item in specifications_items:
        sort_order = int(item['sort_order'])
        if sort_order_last < sort_order: sort_order_last = sort_order
    sort_order_new = sort_order_last + 1
    ###
    fields = {
        'specification_id': specification_id,
        'sort_order': f'{sort_order_new}',
        'specification_modbus_register_map_range_address_start_text': specifications_modbus_write_register_map_range_modify_address_start_text,
        'specification_modbus_register_map_range_address_end_text': specifications_modbus_write_register_map_range_modify_address_end_text,
        'specification_modbus_register_map_range_category_text': specifications_modbus_write_register_map_range_modify_category_text,
    }
    # print(json.dumps(fields, indent=4))
    # quit()
    sql_utils.sql__insert(
        db_filepath,
        specifications_modbus_register_map_range_table_name,
        fields,
    )
    tk_specifications_modbus_register_map_range_view()

def tk_specifications_modbus_register_map_range_update():
    if not specifications_modbus_register_map_range_tree.selection(): return
    item = specifications_modbus_register_map_range_tree.selection()[0]
    specifications_modbus_register_map_range_id = specifications_modbus_register_map_range_tree.item(item)["values"][0]
    ###
    specifications_modbus_register_map_range_modify_address_start = specifications_modbus_write_register_map_range_modify_entry_address_start_text.get()
    specifications_modbus_register_map_range_modify_address_end = specifications_modbus_write_register_map_range_modify_entry_address_end_text.get()
    specifications_modbus_register_map_range_modify_category = specifications_modbus_write_register_map_range_modify_entry_category_text.get()
    if specifications_modbus_register_map_range_modify_address_start.strip() == '':
        print('ERR: specifications_modbus_register_map_range_modify_address_start text NOT valid')
        return
    if specifications_modbus_register_map_range_modify_address_end.strip() == '':
        print('ERR: specifications_modbus_register_map_range_modify_address_end text NOT valid')
        return
    if specifications_modbus_register_map_range_modify_category.strip() == '':
        print('ERR: specifications_modbus_register_map_range_modify_category text NOT valid')
        return
    ###
    db = sqlite3.connect(db_filepath)
    db.execute(f"""
        UPDATE {specifications_modbus_register_map_range_table_name}
        SET 
            specification_modbus_register_map_range_address_start_text=?,
            specification_modbus_register_map_range_address_end_text=?,
            specification_modbus_register_map_range_category_text=?
        WHERE specification_modbus_register_map_range_id=?
    """, (
        specifications_modbus_register_map_range_modify_address_start,
        specifications_modbus_register_map_range_modify_address_end,
        specifications_modbus_register_map_range_modify_category,
        specifications_modbus_register_map_range_id,
    ))
    db.commit()
    db.close()
    tk_specifications_modbus_register_map_range_view()

def tk_specifications_modbus_register_map_range_view(items=None):
    if not items:
        items = sql_utils.sql__get_all(
            db_filepath,
            specifications_modbus_register_map_range_table_name,
        )
    # print(items)
    items = sorted(items, key=lambda x: x['sort_order'])
    specifications_modbus_register_map_range_tree.delete(*specifications_modbus_register_map_range_tree.get_children())
    rows = []
    for item in items:
        # print(json.dumps(item, indent=4))
        # quit()
        row = [
            item['specification_modbus_register_map_range_id'],
            item['specification_id'],
            item['specification_modbus_register_map_range_address_start_text'],
            item['specification_modbus_register_map_range_address_end_text'],
            item['specification_modbus_register_map_range_category_text'],
        ]
        rows.append(row)
    for row in rows:
        specifications_modbus_register_map_range_tree.insert("", tk.END, values=list(row))

def tk_specifications_modbus_register_map_range_delete(event):
    if not specifications_modbus_register_map_range_tree.selection(): return
    item = specifications_modbus_register_map_range_tree.selection()[0]
    _id = specifications_modbus_register_map_range_tree.item(item)["values"][0]
    ###
    # sql_specifications_delete(id)
    fields = {
        'specification_modbus_register_map_range_id': _id,
    }
    sql_utils.sql__delete(
        db_filepath,
        specifications_modbus_register_map_range_table_name,
        fields,
    )
    specifications_modbus_register_map_range_tree.delete(item)

def tk_specifications_modbus_register_map_range_move_record(direction):
    selected = specifications_modbus_register_map_range_tree.selection()
    if not selected: return

    item = selected[0]
    current = specifications_modbus_register_map_range_tree.item(item, "values")
    current_id = current[0]  # Adjust index to your ID column
    print(f'''CURRENT ID: {current_id}''')
    # return

    conn = sqlite3.connect(db_filepath)
    cur = conn.cursor()
    
    # cur.execute(f"PRAGMA table_info({specifications_modbus_register_map_table_name})")
    # print([column[1] for column in cur.fetchall()])
    # quit()

    cur.execute(f'''
        SELECT sort_order 
        FROM {specifications_modbus_register_map_range_table_name} 
        WHERE specification_modbus_register_map_range_id = ?
    ''', (current_id,))
    current_order = cur.fetchone()[0]
    print(f'''CURRENT ORDER: {current_order}''')
    # quit()

    if direction == "up":
        cur.execute(f'''
            SELECT specification_modbus_register_map_range_id, sort_order 
            FROM {specifications_modbus_register_map_range_table_name} 
            WHERE sort_order < ?
            ORDER BY sort_order DESC LIMIT 1
        ''', (current_order,))
    else:
        cur.execute(f'''
            SELECT specification_modbus_register_map_range_id, sort_order 
            FROM {specifications_modbus_register_map_range_table_name} 
            WHERE sort_order > ?
            ORDER BY sort_order ASC LIMIT 1
        ''', (current_order,))
    neighbor = cur.fetchone()
    print(f'''neighbor: {neighbor}''')
    # return

    if neighbor:
        neighbor_id, neighbor_order = neighbor
        cur.execute(f"UPDATE {specifications_modbus_register_map_range_table_name} SET sort_order = ? WHERE specification_modbus_register_map_range_id = ?",
                    (neighbor_order, current_id))
        cur.execute(f"UPDATE {specifications_modbus_register_map_range_table_name} SET sort_order = ? WHERE specification_modbus_register_map_range_id = ?",
                    (current_order, neighbor_id))
        conn.commit()
    conn.close()
    tk_specifications_modbus_register_map_range_view()

    print(f'CURRENT_ID: {current_id}')
    for item in specifications_modbus_register_map_range_tree.get_children():
        if specifications_modbus_register_map_range_tree.item(item, "values")[0] == current_id:
            print(specifications_modbus_register_map_range_tree.item(item, "values"))
            specifications_modbus_register_map_range_tree.selection_set(item)
            # specifications_modbus_register_map_range_tree.focus(item)

            specifications_modbus_register_map_range_tree.after_idle(
                lambda item=item: specifications_modbus_register_map_range_tree.focus(item)
            )
            specifications_modbus_register_map_range_tree.see(item)
            break

def tk_specifications_modbus_function_fc01_set():
    specifications_modbus_function_fc01_request_intro_text = specifications_modbus_function_fc01_request_text_intro_text.get("1.0", tk.END)
    specifications_modbus_function_fc01_request_starting_address_text = specifications_modbus_function_fc01_request_entry_starting_address_text.get()
    specifications_modbus_function_fc01_request_quantity_of_coils_text = specifications_modbus_function_fc01_request_entry_quantity_of_coils_text.get()
    specifications_modbus_function_fc01_response_intro_text = specifications_modbus_function_fc01_response_text_intro_text.get("1.0", tk.END)
    specifications_modbus_function_fc01_response_byte_count_text = specifications_modbus_function_fc01_response_entry_byte_count_text.get()
    specifications_modbus_function_fc01_response_coil_status_text = specifications_modbus_function_fc01_response_entry_coil_status_text.get()
    if specifications_modbus_function_fc01_request_intro_text.strip() == '':
        print('ERR: specifications_modbus_function_fc01_request_intro_text text NOT valid')
        return
    if specifications_modbus_function_fc01_request_starting_address_text.strip() == '':
        print('ERR: specifications_modbus_function_fc01_request_starting_address_text text NOT valid')
        return
    if specifications_modbus_function_fc01_request_quantity_of_coils_text.strip() == '':
        print('ERR: specifications_modbus_function_fc01_request_quantity_of_coils_text text NOT valid')
        return
    if specifications_modbus_function_fc01_response_intro_text.strip() == '':
        print('ERR: specifications_modbus_function_fc01_response_intro_text text NOT valid')
        return
    if specifications_modbus_function_fc01_response_byte_count_text.strip() == '':
        print('ERR: specifications_modbus_function_fc01_response_byte_count_text text NOT valid')
        return
    if specifications_modbus_function_fc01_response_coil_status_text.strip() == '':
        print('ERR: specifications_modbus_function_fc01_response_coil_status_text text NOT valid')
        return
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    ###
    # specification_fields = [
    #     specifications_modbus_function_fc01_request_intro_text,
    #     specifications_modbus_function_fc01_request_starting_address_text,
    #     specifications_modbus_function_fc01_request_quantity_of_coils_text,
    #     specifications_modbus_function_fc01_response_intro_text,
    #     specifications_modbus_function_fc01_response_byte_count_text,
    #     specifications_modbus_function_fc01_response_coil_status_text,
    # ]
    fields = {
        'specification_id': specification_id,
        'specification_modbus_function_fc01_request_intro_text': specifications_modbus_function_fc01_request_intro_text,
        'specification_modbus_function_fc01_request_starting_address_text': specifications_modbus_function_fc01_request_starting_address_text,
        'specification_modbus_function_fc01_request_quantity_of_coils_text': specifications_modbus_function_fc01_request_quantity_of_coils_text,
        'specification_modbus_function_fc01_response_intro_text': specifications_modbus_function_fc01_response_intro_text,
        'specification_modbus_function_fc01_response_byte_count_text': specifications_modbus_function_fc01_response_byte_count_text,
        'specification_modbus_function_fc01_response_coil_status_text': specifications_modbus_function_fc01_response_coil_status_text,
    }
    
    # sql_utils.sql__drop__new(
    #     db_filepath,
    #     specifications_modbus_function_fc01_table_name,
    # )

    sql_utils.sql__set__new(
        db_filepath,
        specifications_modbus_function_fc01_table_name,
        specification_id,
        fields,
    )
    # sql_utils.sql__insert__new(
    #     db_filepath,
    #     specifications_modbus_function_fc01_table_name,
    #     fields,
    # )
    res = sql_utils.sql_specifications_modbus_write_get_all(
        db_filepath, 
        specifications_modbus_function_fc01_table_name,
    )
    print(json.dumps(res, indent=4))

# ;jump
def tk_specifications_modbus_function_fc05_set():
    specifications_modbus_function_fc05_request_intro_text = specifications_modbus_function_fc05_request_text_intro_text.get("1.0", tk.END)
    specifications_modbus_function_fc05_request_output_address_text = specifications_modbus_function_fc05_request_entry_output_address_text.get()
    specifications_modbus_function_fc05_request_output_value_text = specifications_modbus_function_fc05_request_entry_output_value_text.get()
    specifications_modbus_function_fc05_response_intro_text = specifications_modbus_function_fc05_response_text_intro_text.get("1.0", tk.END)
    specifications_modbus_function_fc05_response_output_address_text = specifications_modbus_function_fc05_response_entry_output_address_text.get()
    specifications_modbus_function_fc05_response_output_value_text = specifications_modbus_function_fc05_response_entry_output_value_text.get()
    if specifications_modbus_function_fc05_request_intro_text.strip() == '':
        print('ERR: specifications_modbus_function_fc05_request_intro_text text NOT valid')
        return
    if specifications_modbus_function_fc05_request_output_address_text.strip() == '':
        print('ERR: specifications_modbus_function_fc05_request_output_address_text text NOT valid')
        return
    if specifications_modbus_function_fc05_request_output_value_text.strip() == '':
        print('ERR: specifications_modbus_function_fc05_request_output_value_text text NOT valid')
        return
    if specifications_modbus_function_fc05_response_intro_text.strip() == '':
        print('ERR: specifications_modbus_function_fc05_response_intro_text text NOT valid')
        return
    if specifications_modbus_function_fc05_response_output_address_text.strip() == '':
        print('ERR: specifications_modbus_function_fc05_response_output_address_text text NOT valid')
        return
    if specifications_modbus_function_fc05_response_output_value_text.strip() == '':
        print('ERR: specifications_modbus_function_fc05_response_output_value_text text NOT valid')
        return
    if not specifications_tree.selection(): return
    item = specifications_tree.selection()[0]
    specification_id = specifications_tree.item(item)["values"][0]
    ###
    fields = {
        'specification_id': specification_id,
        'specification_modbus_function_fc05_request_intro_text': specifications_modbus_function_fc05_request_intro_text,
        'specification_modbus_function_fc05_request_output_address_text': specifications_modbus_function_fc05_request_output_address_text,
        'specification_modbus_function_fc05_request_output_value_text': specifications_modbus_function_fc05_request_output_value_text,
        'specification_modbus_function_fc05_response_intro_text': specifications_modbus_function_fc05_response_intro_text,
        'specification_modbus_function_fc05_response_output_address_text': specifications_modbus_function_fc05_response_output_address_text,
        'specification_modbus_function_fc05_response_output_value_text': specifications_modbus_function_fc05_response_output_value_text,
    }

    sql_utils.sql__set__new(
        db_filepath,
        specifications_modbus_function_fc05_table_name,
        specification_id,
        fields,
    )
    res = sql_utils.sql_specifications_modbus_write_get_all(
        db_filepath, 
        specifications_modbus_function_fc05_table_name,
    )
    print(json.dumps(res, indent=4))

# ----------------------------------------------------------
# TKINTER FUNCTIONS COMPILE
# ----------------------------------------------------------

def tk_compile_markdown():
    markdown_stakeholders_create()
    markdown_questions_create()
    markdown_answers_create()
    markdown_statements_create()
    # markdown_requirements_create()
    markdown_categories_create()
    markdown_specifications_create()


# # Example:
# # sql_stakeholders_drop()
# # sql_answers_drop()
# sql_stakeholders_create()
# sql_questions_create()
# sql_answers_create()
# # print(items)

def create_tables():
    sql_stakeholders_create()
    # sql_answers_drop()
    sql_questions_create()
    # sql_questions_drop()
    sql_answers_create()

def refresh_all():
    tk_stakeholder_view()
    questions_view()
    tk_answers_view()
    tk_statements_view()
    tk_requirements_view()
    tk_categories_view()
    tk_specifications_view()
    
    new_values = [
        f"{item['stakeholder_id']} "
        f"({item['stakeholder_role']} - "
        f"{item['stakeholder_name_first']} "
        f"{item['stakeholder_name_last']})"
        for item in sql_stakeholders_get_all()
    ]

    questions_combobox_stakeholder["values"] = new_values

def new_project():
    global db_filepath
    project_file = filedialog.asksaveasfilename(
        defaultextension=".db",
        filetypes=[("SQLite database", "*.db")]
    )
    if not project_file: return
    db_filepath = project_file
    # 'statements.db'
    # db = sqlite3.connect(project_file)
    create_tables()
    sql_statements_create()
    refresh_all()

def open_project():
    global db_filepath
    filename = filedialog.askopenfilename(
        filetypes=[("SQLite database", "*.db")]
    )
    if not filename: return
    if db: db.close()
    db_filepath = filename
    # db = sqlite3.connect(project_file)
    # sql_requirements_drop()
    # sql_requirements_create()
    # sql_categories_drop()
    # sql_categories_create()
    # sql_categories_requirements_drop()
    # sql_categories_requirements_create()
    # sql_specifications_drop()
    # sql_specifications_create()
    # sql_specifications_modbus_drop()
    # sql_specifications_modbus_create()
    # sql_utils.sql_specifications_modbus_write_drop()
    sql_utils.sql_specifications_modbus_write_create(
        db_filepath,
        specifications_modbus_write_table_name,
    )
    refresh_all()

def save_project():
    if db: db.commit()



###########################################################
# MARKDOWN
###########################################################
def markdown_stakeholders_create():
    items = sql_stakeholders_get_all()
    output_filepath = f'C:/og-new/products/aurora_module_relay_x8/v0_1_0/docs/inputs/stakeholders.md'
    output_text = ''
    output_text += dedent(f'''
        <head>
        <title>
        Aurora: Module Relay x8
        </title>
        <subtitle>
        Stakeholders
        </subtitle>
        </head>
        <rev>
        Version, Date, Author, Description
        0.1.0, 2026-07-02, Martin Pellizzer, Starting version
        </rev>
        <body>
        # Stakeholders
    ''').strip() + '\n'
    for item_i, item in enumerate(items):
        output_text += dedent(f'''
            ## Stakeholder {item_i+1}: {item['stakeholder_role']}
            {item['stakeholder_purpose']}
            | Field              | Value                      |
            | ------------------ | -------------------------- |
            | Stakeholder ID | {item['stakeholder_id']} |
            | Stakeholder First Name | {item['stakeholder_name_first']} |
            | Stakeholder Last Name | {item['stakeholder_name_last']} |
            | Stakeholder Role | {item['stakeholder_role']} |
        ''')
        # for key, val in item.items():
        #     output_text += dedent(f'''| {key} | {val} | \n''')
        output_text += f'\n\n'
    output_text += dedent(f'''
        </body>
    ''').strip() + '\n'
    with open(output_filepath, 'w', encoding="utf-8") as f: f.write(output_text)

def markdown_questions_create():
    questions_items = sql_questions_get_all()
    output_filepath = f'C:/og-new/products/aurora_module_relay_x8/v0_1_0/docs/inputs/questions.md'
    output_text = ''
    output_text += dedent(f'''
        <head>
        <title>
        Aurora: Module Relay x8
        </title>
        <subtitle>
        Stakeholders Questions
        </subtitle>
        </head>
        <rev>
        Version, Date, Author, Description
        0.1.0, 2026-07-02, Martin Pellizzer, Starting version
        </rev>
        <body>
        # Questions
    ''').strip() + '\n'
    for item_i, question_item in enumerate(questions_items):
        stakeholder_item = sql_stakeholders_get_by_id(question_item['stakeholder_id'])
        output_text += dedent(f'''
            ## Question {item_i+1}
            | Field              | Value                      |
            | ------------------ | -------------------------- |
            | Stakeholder ID | {stakeholder_item['stakeholder_id']} |
            | Stakeholder Role | {stakeholder_item['stakeholder_role']} |
            | Question ID | {question_item['question_id']} |
            | Question Text | {question_item['question_text']} |
        ''')
        output_text += f'\n\n'
    output_text += dedent(f'''
        </body>
    ''').strip() + '\n'
    with open(output_filepath, 'w', encoding="utf-8") as f: f.write(output_text)

def markdown_answers_create():
    answers_items = sql_answers_get_all()
    output_filepath = f'C:/og-new/products/aurora_module_relay_x8/v0_1_0/docs/inputs/answers.md'
    output_text = ''
    output_text += dedent(f'''
        <head>
        <title>
        Aurora: Module Relay x8
        </title>
        <subtitle>
        Stakeholders Answers
        </subtitle>
        </head>
        <rev>
        Version, Date, Author, Description
        0.1.0, 2026-07-02, Martin Pellizzer, Starting version
        </rev>
        <body>
        # Answers
    ''').strip() + '\n'
    for item_i, answer_item in enumerate(answers_items):
        question_item = sql_questions_get_by_id(answer_item['question_id'])
        stakeholder_item = sql_stakeholders_get_by_id(question_item['stakeholder_id'])
        output_text += dedent(f'''
            ## Answer {item_i+1}: {stakeholder_item['stakeholder_role']}
            ### Question
            {question_item['question_text']}
            ### Answer
            {answer_item['answer_text']}
            | Field              | Value                      |
            | ------------------ | -------------------------- |
            | Stakeholder ID | {stakeholder_item['stakeholder_id']} |
            | Question ID | {question_item['question_id']} |
            | Answer ID | {answer_item['answer_id']} |
            | Stakeholder Role | {stakeholder_item['stakeholder_role']} |
            | Question Text | {question_item['question_text']} |
            | Answer Text | {answer_item['answer_text']} |
        ''')
        output_text += f'\n\n'
    output_text += dedent(f'''
        </body>
    ''').strip() + '\n'
    with open(output_filepath, 'w', encoding="utf-8") as f: f.write(output_text)

def markdown_statements_create():
    statements_items = sql_statements_get_all()
    output_filepath = f'C:/og-new/products/aurora_module_relay_x8/v0_1_0/docs/inputs/statements.md'
    output_text = ''
    output_text += dedent(f'''
        <head>
        <title>
        Aurora: Module Relay x8
        </title>
        <subtitle>
        Stakeholders Statements
        </subtitle>
        </head>
        <rev>
        Version, Date, Author, Description
        0.1.0, 2026-07-02, Martin Pellizzer, Starting version
        </rev>
        <body>
        # Statements
    ''').strip() + '\n'
    for item_i, statement_item in enumerate(statements_items):
        answer_item = sql_answers_get_by_id(statement_item['answer_id'])
        question_item = sql_questions_get_by_id(answer_item['question_id'])
        stakeholder_item = sql_stakeholders_get_by_id(question_item['stakeholder_id'])
        output_text += dedent(f'''
            ## Statement {item_i+1}
            ### Statement
            {statement_item['statement_text']}
            ### Answer
            {answer_item['answer_text']}
            ### Question
            {question_item['question_text']}
            ### Stakeholder
            {stakeholder_item['stakeholder_role']}
            | Field              | Value                      |
            | ------------------ | -------------------------- |
            | Stakeholder ID | {stakeholder_item['stakeholder_id']} |
            | Question ID | {question_item['question_id']} |
            | Answer ID | {answer_item['answer_id']} |
            | Stakeholder Role | {stakeholder_item['stakeholder_role']} |
            | Question Text | {question_item['question_text']} |
            | Answer Text | {answer_item['answer_text']} |
            | Statement Text | {statement_item['statement_text']} |

            ---
        ''')
        output_text += f'\n\n'
    output_text += dedent(f'''
        </body>
    ''').strip() + '\n'
    with open(output_filepath, 'w', encoding="utf-8") as f: f.write(output_text)

def markdown_categories_create():
    categories_items = sql_categories_get_all()
    categories_items = sorted(categories_items, key=lambda x: x['sort_order'])
    output_filepath = f'C:/og-new/products/aurora_module_relay_x8/v0_1_0/docs/inputs/categories.md'
    output_text = ''
    output_text += dedent(f'''
        <head>
        <title>
        Aurora: Module Relay x8
        </title>
        <subtitle>
        Categories
        </subtitle>
        </head>
        <rev>
        Version, Date, Author, Description
        0.1.0, 2026-07-02, Martin Pellizzer, Starting version
        </rev>
        <body>
    ''').strip() + '\n'
        # 1. Categories

    lvl_1_i = 0
    lvl_2_i = 0

    for item_i, category_item in enumerate(categories_items):
        categories_requirements_items = sql_categories_requirements_get_by_category_id(category_item['category_id'])
        category_lvl1_text = category_item['category_lvl1_text']
        category_lvl2_text = category_item['category_lvl2_text']
        ### LVL 1
        if category_lvl2_text.strip() == '':
            lvl_1_i += 1
            lvl_2_i = 0
            output_text += dedent(f'''
                # {lvl_1_i}. {category_item['category_lvl1_text']}
            ''')
            
            categories_requirements_items = sql_categories_requirements_get_by_category_id(category_item['category_id'])
            
            for requirement_i, category_requirement_item in enumerate(categories_requirements_items):
                requirement_item = sql_requirements_get_by_id(category_requirement_item['requirement_id'])
                output_text += dedent(f'''
                    - {requirement_item['requirement_text']}
                ''')
            output_text += dedent(f'''
                ---
            ''')
        ### LVL 2
        else:
            lvl_2_i += 1
            output_text += dedent(f'''
                ## {lvl_1_i}.{lvl_2_i} {category_item['category_lvl1_text']} {category_item['category_lvl2_text']}
            ''')
            categories_requirements_items = sql_categories_requirements_get_by_category_id(category_item['category_id'])
            
            for requirement_i, category_requirement_item in enumerate(categories_requirements_items):
                requirement_item = sql_requirements_get_by_id(category_requirement_item['requirement_id'])
                output_text += dedent(f'''
                    - {requirement_item['requirement_text']}
                ''')
            output_text += dedent(f'''
                ---
            ''')
            
            requirement_i = 0
            for requirement_i, category_requirement_item in enumerate(categories_requirements_items):
                requirement_i += 1
                requirement_item = sql_requirements_get_by_id(category_requirement_item['requirement_id'])
                output_text += dedent(f'''
                    ### {lvl_1_i}.{lvl_2_i}.{requirement_i} {requirement_item['requirement_text']}
                ''')

                requirements_statements_ids = [
                    int(requirement_id)
                    for requirement_id 
                    in requirement_item['requirements_statements_ids'].split(',')
                ]
                output_text += dedent(f'''
                        #### Statements
                    ''')
                for statement_id in requirements_statements_ids:
                    statement_item = sql_statements_get_by_id(statement_id)
                    output_text += dedent(f'''
                        - {statement_item['statement_text']}
                    ''')

                output_text += dedent(f'''
                    ---
            ''')

    output_text += f'\n\n'
    output_text += dedent(f'''
        </body>
    ''').strip() + '\n'
    with open(output_filepath, 'w', encoding="utf-8") as f: f.write(output_text)



    return


    for item_i, category_item in enumerate(categories_items):
        categories_requirements_items = sql_categories_requirements_get_by_category_id(category_item['category_id'])
        output_text += dedent(f'''
            - {category_item['category_text']}
        ''')
    output_text += dedent(f'''
        ---
    ''')

    for item_i, category_item in enumerate(categories_items):
        categories_requirements_items = sql_categories_requirements_get_by_category_id(category_item['category_id'])
        output_text += dedent(f'''
            ## 1.{item_i+1} {category_item['category_text']}
        ''')

        for requirement_i, category_requirement_item in enumerate(categories_requirements_items):
            requirement_item = sql_requirements_get_by_id(category_requirement_item['requirement_id'])
            output_text += dedent(f'''
                - {requirement_item['requirement_text']}
            ''')
        output_text += dedent(f'''
            ---
        ''')

        for requirement_i, category_requirement_item in enumerate(categories_requirements_items):
            requirement_item = sql_requirements_get_by_id(category_requirement_item['requirement_id'])
            output_text += dedent(f'''
                ### 1.{item_i+1}.{requirement_i+1} {requirement_item['requirement_text']}
            ''')

            requirements_statements_ids = [
                int(requirement_id)
                for requirement_id 
                in requirement_item['requirements_statements_ids'].split(',')
            ]
            output_text += dedent(f'''
                    #### Statements
                ''')
            for statement_id in requirements_statements_ids:
                statement_item = sql_statements_get_by_id(statement_id)
                output_text += dedent(f'''
                    - {statement_item['statement_text']}
                ''')

            # print(requirements_statements_ids)
            # quit()

            # print(requirement_item)
            # quit()

            # requirement_item = sql_requirements_get_by_id(requirement_item['requirement_id'])
            # answer_item = sql_answers_get_by_id(statement_item['answer_id'])
            # question_item = sql_questions_get_by_id(answer_item['question_id'])
            # stakeholder_item = sql_stakeholders_get_by_id(question_item['stakeholder_id'])
            # output_text += dedent(f'''
            #     ## 1.{item_i+1} {category_item['category_text']}
            # ''')
            '''
            
                ### Answer
                {answer_item['answer_text']}
                ### Question
                {question_item['question_text']}
                ### Stakeholder
                {stakeholder_item['stakeholder_role']}
                | Field              | Value                      |
                | ------------------ | -------------------------- |
                | Stakeholder ID | {stakeholder_item['stakeholder_id']} |
                | Question ID | {question_item['question_id']} |
                | Answer ID | {answer_item['answer_id']} |
                | Stakeholder Role | {stakeholder_item['stakeholder_role']} |
                | Question Text | {question_item['question_text']} |
                | Answer Text | {answer_item['answer_text']} |
                | Statement Text | {statement_item['statement_text']} |

                ---
            '''
            output_text += dedent(f'''
                ---
            ''')
            output_text += f'\n\n'
    output_text += dedent(f'''
        </body>
    ''').strip() + '\n'
    with open(output_filepath, 'w', encoding="utf-8") as f: f.write(output_text)

def markdown_specifications_create():
    specifications_items = sql_specifications_get_all()
    specifications_items = sorted(specifications_items, key=lambda x: x['sort_order'])
    output_filepath = f'C:/og-new/products/aurora_module_relay_x8/v0_1_0/docs/inputs/specifications.md'
    output_text = ''
    output_text += dedent(f'''
        <head>
        <title>
        Aurora: Module Relay x8
        </title>
        <subtitle>
        Specifications
        </subtitle>
        </head>
        <rev>
        Version, Date, Author, Description
        0.1.0, 2026-07-02, Martin Pellizzer, Starting version
        </rev>
        <body>
    ''').strip() + '\n'
        # 1. Categories

    h1_num = 0
    h2_num = 0
    h3_num = 0
    h4_num = 0
    heading_text = ''

    for item_i, specification_item in enumerate(specifications_items):
        specification_id = specification_item['specification_id']
        specification_heading_1_text = specification_item['specification_heading_1_text']
        specification_heading_2_text = specification_item['specification_heading_2_text']
        specification_heading_3_text = specification_item['specification_heading_3_text']
        specification_heading_4_text = specification_item['specification_heading_4_text']
        specification_template_text = specification_item['specification_template_text']

        if specification_heading_4_text.strip() != '':
            h4_num += 1
            heading_text = f'#### {h1_num}.{h2_num}.{h3_num}.{h4_num} {specification_heading_1_text} {specification_heading_2_text} {specification_heading_3_text} {specification_heading_4_text}'
        elif specification_heading_3_text.strip() != '':
            h4_num = 0
            h3_num += 1
            heading_text = f'### {h1_num}.{h2_num}.{h3_num} {specification_heading_1_text} {specification_heading_2_text} {specification_heading_3_text}'
        elif specification_heading_2_text.strip() != '':
            h4_num = 0
            h3_num = 0
            h2_num += 1
            heading_text = f'## {h1_num}.{h2_num} {specification_heading_1_text} {specification_heading_2_text}'
        elif specification_heading_1_text.strip() != '':
            h4_num = 0
            h3_num = 0
            h2_num = 0
            h1_num += 1
            heading_text = f'# {h1_num}. {specification_heading_1_text}'

        output_text += dedent(f'''
            {heading_text}
        ''')

        if specification_template_text.strip().lower() == 'modbus':
            specification_modbus_item = sql_specifications_modbus_get_by_specification_id(specification_id)
            specification_modbus_mode_text = specification_modbus_item['specification_modbus_mode_text']
            specification_modbus_role_text = specification_modbus_item['specification_modbus_role_text']
            specification_modbus_baud_rate_text = specification_modbus_item['specification_modbus_baud_rate_text']
            specification_modbus_device_id_text = specification_modbus_item['specification_modbus_device_id_text']
            specification_modbus_data_bits_text = specification_modbus_item['specification_modbus_data_bits_text']
            specification_modbus_stop_bits_text = specification_modbus_item['specification_modbus_stop_bits_text']
            specification_modbus_parity_text = specification_modbus_item['specification_modbus_parity_text']

            # print(json.dumps(specification_modbus_item, indent=4))
            # break
            # categories_requirements_items = sql_categories_requirements_get_by_category_id(category_item['category_id'])

            output_text += dedent(f'''
                | Setting            | Value                                |
                | ------------------ | ------------------------------------ |
                | Protocol           | Modbus |
                | Mode               | {specification_modbus_mode_text} |
                | Role               | {specification_modbus_role_text} |
                | Device ID          | {specification_modbus_device_id_text}                                 |
                | Baud rate          | {specification_modbus_baud_rate_text} bps |
                | Data bits          | {specification_modbus_data_bits_text} |
                | Parity             | {specification_modbus_parity_text}  |
                | Stop bits          | {specification_modbus_stop_bits_text}  |
            ''')

        elif specification_template_text.strip().lower() == 'rs485':
            specification_rs485_item = sql_utils.sql_specifications_rs485_get_by_specification_id(
                db_filepath,
                specifications_rs485_table_name,
                specification_id,
            )
            specification_rs485_wires_text = specification_rs485_item['specification_rs485_wires_text']
            output_text += dedent(f'''
                | Setting            | Value                                |
                | ------------------ | ------------------------------------ |
                | Physical interface | RS485 |
                | Wires              | {specification_rs485_wires_text} |
            ''')

        elif specification_template_text.strip().lower() == 'modbus_write':
            def crc16(data):
                crc = 0xFFFF
                for b in data:
                    crc ^= b
                    for _ in range(8):
                        crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
                return crc

            specification_modbus_write_item = sql_utils.sql_specifications_modbus_write_get_by_specification_id(
                db_filepath,
                specifications_modbus_write_table_name,
                specification_id,
            )
            specifications_modbus_write_intro_text = specification_modbus_write_item['specification_modbus_write_intro_text']
            specifications_modbus_write_slave_address_text = specification_modbus_write_item['specification_modbus_write_slave_address_text']
            specifications_modbus_write_function_code_text = specification_modbus_write_item['specification_modbus_write_function_code_text']
            specifications_modbus_write_coil_address_hb_text = specification_modbus_write_item['specification_modbus_write_coil_address_hb_text']
            specifications_modbus_write_coil_address_lb_text = specification_modbus_write_item['specification_modbus_write_coil_address_lb_text']
            specifications_modbus_write_coil_value_hb_text = specification_modbus_write_item['specification_modbus_write_coil_value_hb_text']
            specifications_modbus_write_coil_value_lb_text = specification_modbus_write_item['specification_modbus_write_coil_value_lb_text']

            output_text += dedent(f'''
                {specifications_modbus_write_intro_text}
            ''')

            hex_list = [
                specifications_modbus_write_slave_address_text,
                specifications_modbus_write_function_code_text,
                specifications_modbus_write_coil_address_hb_text,
                specifications_modbus_write_coil_address_lb_text,
                specifications_modbus_write_coil_value_hb_text,
                specifications_modbus_write_coil_value_lb_text,
            ]

            # print(hex_list)

            data = bytes(int(x, 16) for x in hex_list)

            crc = crc16(data)
            # print(f"{crc:04X}")
            # print(crc.to_bytes(2, 'little').hex().upper())

            high_byte = (crc >> 8) & 0xFF
            low_byte  = crc & 0xFF

            # print(f"high_byte = 0x{high_byte:02X}")  # 0x3A
            # print(f"low_byte  = 0x{low_byte:02X}")   # 0x8C
            # quit()

            output_text += dedent(f'''
                | Setting                  | Value (HEX)                          |
                | ------------------------ | ------------------------------------ |
                | Slave Address            | {specifications_modbus_write_slave_address_text} |
                | Function Code            | {specifications_modbus_write_function_code_text} |
                | Coil Address - High Byte | {specifications_modbus_write_coil_address_hb_text} |
                | Coil Address - Low Byte  | {specifications_modbus_write_coil_address_lb_text} |
                | Coil Value - High Byte   | {specifications_modbus_write_coil_value_hb_text} |
                | Coil Value - Low Byte    | {specifications_modbus_write_coil_value_lb_text} |
                | CRC-16 - High Byte       | {high_byte:02X} |
                | CRC-16 - Low Byte        | {low_byte:02X}  |
            ''')
            data_frame = ' '.join([
                specifications_modbus_write_slave_address_text, 
                specifications_modbus_write_function_code_text, 
                specifications_modbus_write_coil_address_hb_text, 
                specifications_modbus_write_coil_address_lb_text, 
                specifications_modbus_write_coil_value_hb_text, 
                specifications_modbus_write_coil_value_lb_text, 
                f'{low_byte:02X}',
                f'{high_byte:02X}',
            ])
            print(data_frame)
            print(specifications_modbus_write_slave_address_text)
            print(specifications_modbus_write_function_code_text)
            print(specifications_modbus_write_coil_address_hb_text)
            print(specifications_modbus_write_coil_address_lb_text)
            print(specifications_modbus_write_coil_value_hb_text)
            print(specifications_modbus_write_coil_value_lb_text)
            # quit()

            output_text += dedent(f'''
                The complete request data frame is: {data_frame}
            ''')

            # output_text += dedent(f'''
            #     ---
            # ''')

            ################################################################################

            output_text += dedent(f'''
                The Relay Module (Slave) shall respond back to CORE (Master) with the following message when the request is accepted.
            ''')

            # output_text += dedent(f'''
            #     Slave -> Master (Response)
            # ''')

            specification_modbus_write_response_item = sql_utils.sql_specifications_modbus_write_response_get_by_specification_id(
                db_filepath,
                specifications_modbus_write_response_table_name,
                specification_id,
            )
            specifications_modbus_write_response_slave_address_text = specification_modbus_write_response_item['specification_modbus_write_response_slave_address_text']
            specifications_modbus_write_response_function_code_text = specification_modbus_write_response_item['specification_modbus_write_response_function_code_text']
            specifications_modbus_write_response_coil_address_hb_text = specification_modbus_write_response_item['specification_modbus_write_response_coil_address_hb_text']
            specifications_modbus_write_response_coil_address_lb_text = specification_modbus_write_response_item['specification_modbus_write_response_coil_address_lb_text']
            specifications_modbus_write_response_coil_value_hb_text = specification_modbus_write_response_item['specification_modbus_write_response_coil_value_hb_text']
            specifications_modbus_write_response_coil_value_lb_text = specification_modbus_write_response_item['specification_modbus_write_response_coil_value_lb_text']
            ###
            hex_list = [
                specifications_modbus_write_response_slave_address_text,
                specifications_modbus_write_response_function_code_text,
                specifications_modbus_write_response_coil_address_hb_text,
                specifications_modbus_write_response_coil_address_lb_text,
                specifications_modbus_write_response_coil_value_hb_text,
                specifications_modbus_write_response_coil_value_lb_text,
            ]
            data = bytes(int(x, 16) for x in hex_list)
            crc = crc16(data)
            high_byte = (crc >> 8) & 0xFF
            low_byte  = crc & 0xFF
            ###
            output_text += dedent(f'''
                | Setting                  | Value (HEX)                          |
                | ------------------------ | ------------------------------------ |
                | Slave Address                 | {specifications_modbus_write_response_slave_address_text} |
                | Function Code            | {specifications_modbus_write_response_function_code_text} |
                | Coil Address - High Byte | {specifications_modbus_write_response_coil_address_hb_text} |
                | Coil Address - Low Byte  | {specifications_modbus_write_response_coil_address_lb_text} |
                | Coil Value - High Byte   | {specifications_modbus_write_response_coil_value_hb_text} |
                | Coil Value - Low Byte    | {specifications_modbus_write_response_coil_value_lb_text} |
                | CRC-16 - High Byte       | {high_byte:02X} |
                | CRC-16 - Low Byte        | {low_byte:02X}  |
            ''')
            data_frame = ' '.join([
                specifications_modbus_write_response_slave_address_text, 
                specifications_modbus_write_response_function_code_text, 
                specifications_modbus_write_response_coil_address_hb_text, 
                specifications_modbus_write_response_coil_address_lb_text, 
                specifications_modbus_write_response_coil_value_hb_text, 
                specifications_modbus_write_response_coil_value_lb_text, 
                f'{low_byte:02X}',
                f'{high_byte:02X}',
            ])
            print(data_frame)
            print(specifications_modbus_write_response_slave_address_text)
            print(specifications_modbus_write_response_function_code_text)
            print(specifications_modbus_write_response_coil_address_hb_text)
            print(specifications_modbus_write_response_coil_address_lb_text)
            print(specifications_modbus_write_response_coil_value_hb_text)
            print(specifications_modbus_write_response_coil_value_lb_text)
            # quit()

            output_text += dedent(f'''
                The complete response data frame is: {data_frame}
            ''')

        elif specification_template_text.strip().lower() == 'modbus_read':

            specification_modbus_read_request_item = sql_utils.sql_specifications_modbus_read_request_get_by_specification_id(
                db_filepath,
                specifications_modbus_read_request_table_name,
                specification_id,
            )
            specifications_modbus_read_request_intro_text = specification_modbus_read_request_item['specification_modbus_read_request_intro_text']
            specifications_modbus_read_request_slave_address_text = specification_modbus_read_request_item['specification_modbus_read_request_slave_address_text']
            specifications_modbus_read_request_function_code_text = specification_modbus_read_request_item['specification_modbus_read_request_function_code_text']
            specifications_modbus_read_request_starting_address_hb_text = specification_modbus_read_request_item['specification_modbus_read_request_starting_address_hb_text']
            specifications_modbus_read_request_starting_address_lb_text = specification_modbus_read_request_item['specification_modbus_read_request_starting_address_lb_text']
            specifications_modbus_read_request_quantity_of_registers_hb_text = specification_modbus_read_request_item['specification_modbus_read_request_quantity_of_registers_hb_text']
            specifications_modbus_read_request_quantity_of_registers_lb_text = specification_modbus_read_request_item['specification_modbus_read_request_quantity_of_registers_lb_text']
            ###
            output_text += dedent(f'''
                {specifications_modbus_read_request_intro_text}
            ''')
            hex_list = [
                specifications_modbus_read_request_slave_address_text,
                specifications_modbus_read_request_function_code_text,
                specifications_modbus_read_request_starting_address_hb_text,
                specifications_modbus_read_request_starting_address_lb_text,
                specifications_modbus_read_request_quantity_of_registers_hb_text,
                specifications_modbus_read_request_quantity_of_registers_lb_text,
            ]
            print(json.dumps(specification_modbus_read_request_item, indent=4))
            try: 
                data = bytes(int(x, 16) for x in hex_list)
                crc = crc16(data)
                high_byte = (crc >> 8) & 0xFF
                low_byte  = crc & 0xFF
            except:
                high_byte = 'XX'
                low_byte  = 'XX'
                high_byte = 0
                low_byte  = 0

            output_text += dedent(f'''
                | Setting                           | Value (HEX)                          |
                | --------------------------------- | ------------------------------------ |
                | Slave Address                     | {specifications_modbus_read_request_slave_address_text} |
                | Function Code                     | {specifications_modbus_read_request_function_code_text} |
                | Starting Address - High Byte      | {specifications_modbus_read_request_starting_address_hb_text} |
                | Starting Address - Low Byte       | {specifications_modbus_read_request_starting_address_lb_text} |
                | Quantity of Registers - High Byte | {specifications_modbus_read_request_quantity_of_registers_hb_text} |
                | Quantity of Registers - Low Byte  | {specifications_modbus_read_request_quantity_of_registers_lb_text} |
                | CRC-16 - High Byte                | {high_byte:02X} |
                | CRC-16 - Low Byte                 | {low_byte:02X}  |
            ''')
            data_frame = ' '.join([
                specifications_modbus_read_request_slave_address_text, 
                specifications_modbus_read_request_function_code_text, 
                specifications_modbus_read_request_starting_address_hb_text, 
                specifications_modbus_read_request_starting_address_lb_text, 
                specifications_modbus_read_request_quantity_of_registers_hb_text, 
                specifications_modbus_read_request_quantity_of_registers_lb_text, 
                f'{low_byte:02X}',
                f'{high_byte:02X}',
            ])
            print(data_frame)
            print(specifications_modbus_read_request_slave_address_text)
            print(specifications_modbus_read_request_function_code_text)
            print(specifications_modbus_read_request_starting_address_hb_text)
            print(specifications_modbus_read_request_starting_address_lb_text)
            print(specifications_modbus_read_request_quantity_of_registers_hb_text)
            print(specifications_modbus_read_request_quantity_of_registers_lb_text)
            # quit()

            ###
            ###
            ###

            output_text += dedent(f'''
                The complete response data frame is: {data_frame}
            ''')

            specification_modbus_read_response_item = sql_utils.sql_specifications_modbus_read_response_get_by_specification_id(
                db_filepath,
                specifications_modbus_read_response_table_name,
                specification_id,
            )
            specification_modbus_read_response_intro_text = specification_modbus_read_response_item['specification_modbus_read_response_intro_text']
            specification_modbus_read_response_slave_address_text = specification_modbus_read_response_item['specification_modbus_read_response_slave_address_text']
            specification_modbus_read_response_function_code_text = specification_modbus_read_response_item['specification_modbus_read_response_function_code_text']
            specification_modbus_read_response_byte_count_text = specification_modbus_read_response_item['specification_modbus_read_response_byte_count_text']
            specification_modbus_read_response_register_data_hb_text = specification_modbus_read_response_item['specification_modbus_read_response_register_data_hb_text']
            specification_modbus_read_response_register_data_lb_text = specification_modbus_read_response_item['specification_modbus_read_response_register_data_lb_text']
            
            ###
            output_text += dedent(f'''
                {specification_modbus_read_response_intro_text}
            ''')
            hex_list = [
                specification_modbus_read_response_slave_address_text,
                specification_modbus_read_response_function_code_text,
                specification_modbus_read_response_byte_count_text,
                specification_modbus_read_response_register_data_hb_text,
                specification_modbus_read_response_register_data_lb_text,
            ]
            try: 
                data = bytes(int(x, 16) for x in hex_list)
                crc = crc16(data)
                high_byte = (crc >> 8) & 0xFF
                low_byte  = crc & 0xFF
                high_byte = f'{high_byte:02X}'
                low_byte = f'{low_byte:02X}'
            except:
                high_byte = 'XX'
                low_byte  = 'XX'
            output_text += dedent(f'''
                | Setting                           | Value (HEX)                          |
                | --------------------------------- | ------------------------------------ |
                | Slave Address                     | {specification_modbus_read_response_slave_address_text} |
                | Function Code                     | {specification_modbus_read_response_function_code_text} |
                | Byte Count                        | {specification_modbus_read_response_byte_count_text} |
                | Register Data - High Byte         | {specification_modbus_read_response_register_data_hb_text} |
                | Register Data - Low Byte          | {specification_modbus_read_response_register_data_lb_text} |
                | CRC-16 - High Byte                | {high_byte} |
                | CRC-16 - Low Byte                 | {low_byte}  |
            ''')
            data_frame = ' '.join([
                specification_modbus_read_response_slave_address_text, 
                specification_modbus_read_response_function_code_text, 
                specification_modbus_read_response_byte_count_text, 
                specification_modbus_read_response_register_data_hb_text, 
                specification_modbus_read_response_register_data_lb_text, 
                f'{low_byte}',
                f'{high_byte}',
            ])
            print(data_frame)
            print(specification_modbus_read_response_slave_address_text)
            print(specification_modbus_read_response_function_code_text)
            print(specification_modbus_read_response_byte_count_text)
            print(specification_modbus_read_response_register_data_hb_text)
            print(specification_modbus_read_response_register_data_lb_text)
            # quit()

            output_text += dedent(f'''
                The complete response data frame is: {data_frame}
            ''')

            # output_text += dedent(f'''
            #     ---
            # ''')

        # jump
        elif specification_template_text.strip().lower() == 'modbus_fc01':
            sql_items = sql_utils.sql__get_all__by_specification_id__new(
                db_filepath,
                specifications_modbus_function_fc01_table_name,
                specification_id,
            )
            sql_item = sql_items[0]
            print(json.dumps(sql_item, indent=4))
            # quit()
            specification_modbus_function_fc01_request_intro_text = sql_item['specification_modbus_function_fc01_request_intro_text']
            specification_modbus_function_fc01_request_starting_address_text = sql_item['specification_modbus_function_fc01_request_starting_address_text']
            specification_modbus_function_fc01_request_quantity_of_coils_text = sql_item['specification_modbus_function_fc01_request_quantity_of_coils_text']
            specification_modbus_function_fc01_response_intro_text = sql_item['specification_modbus_function_fc01_response_intro_text']
            specification_modbus_function_fc01_response_byte_count_text = sql_item['specification_modbus_function_fc01_response_byte_count_text']
            specification_modbus_function_fc01_response_coil_status_text = sql_item['specification_modbus_function_fc01_response_coil_status_text']
            ###
            print(specification_modbus_function_fc01_request_intro_text)
            print(specification_modbus_function_fc01_request_starting_address_text)
            print(specification_modbus_function_fc01_request_quantity_of_coils_text)
            print(specification_modbus_function_fc01_response_intro_text)
            print(specification_modbus_function_fc01_response_byte_count_text)
            print(specification_modbus_function_fc01_response_coil_status_text)
            # quit()
            output_text += dedent(f'''
                {specification_modbus_function_fc01_request_intro_text}
            ''')
            ###
            items = sql_specifications_modbus_get_all()
            item = items[0]
            specifications_modbus_device_id_text = item['specification_modbus_device_id_text']
            specifications_modbus_function_code_text = '1'
            # print(json.dumps(items, indent=4))
            # quit()
            specifications_modbus_read_request_starting_address_hb_text = (int(specification_modbus_function_fc01_request_starting_address_text) >> 8) & 0xFF
            specifications_modbus_read_request_starting_address_lb_text = int(specification_modbus_function_fc01_request_starting_address_text) & 0xFF
            specifications_modbus_function_fc01_request_quantity_of_coils_hb_text = (int(specification_modbus_function_fc01_request_quantity_of_coils_text) >> 8) & 0xFF
            specifications_modbus_function_fc01_request_quantity_of_coils_lb_text = int(specification_modbus_function_fc01_request_quantity_of_coils_text) & 0xFF
            hex_list = [
                f'{specifications_modbus_device_id_text}',
                f'{specifications_modbus_function_code_text}',
                f'{specifications_modbus_read_request_starting_address_hb_text}',
                f'{specifications_modbus_read_request_starting_address_lb_text}',
                f'{specifications_modbus_function_fc01_request_quantity_of_coils_hb_text}',
                f'{specifications_modbus_function_fc01_request_quantity_of_coils_lb_text}',
            ]
            print(json.dumps(hex_list, indent=4))
            # quit()
            try: 
                data = bytes(int(x, 16) for x in hex_list)
                crc = crc16(data)
                high_byte = (crc >> 8) & 0xFF
                low_byte  = crc & 0xFF
            except:
                high_byte = 'XX'
                low_byte  = 'XX'
                high_byte = 0
                low_byte  = 0
            ###
            output_text += dedent(f'''
                | Field                             | Value (HEX)                          |
                | --------------------------------- | ------------------------------------ |
                | Slave Address                     | {str(specifications_modbus_device_id_text).zfill(2)} |
                | Function Code                     | {str(specifications_modbus_function_code_text).zfill(2)} |
                | Starting Address - High Byte      | {str(specifications_modbus_read_request_starting_address_hb_text).zfill(2)} |
                | Starting Address - Low Byte       | {str(specifications_modbus_read_request_starting_address_lb_text).zfill(2)} |
                | Quantity of Coils - High Byte     | {str(specifications_modbus_function_fc01_request_quantity_of_coils_hb_text).zfill(2)} |
                | Quantity of Coils - Low Byte      | {str(specifications_modbus_function_fc01_request_quantity_of_coils_lb_text).zfill(2)} |
                | CRC-16 - High Byte                | {high_byte:02X} |
                | CRC-16 - Low Byte                 | {low_byte:02X}  |
            ''')
            data_frame = ' '.join([
                f'{specifications_modbus_device_id_text}', 
                f'{specifications_modbus_function_code_text}', 
                f'{specifications_modbus_read_request_starting_address_hb_text}', 
                f'{specifications_modbus_read_request_starting_address_lb_text}', 
                f'{specifications_modbus_function_fc01_request_quantity_of_coils_hb_text}', 
                f'{specifications_modbus_function_fc01_request_quantity_of_coils_lb_text}', 
                f'{low_byte:02X}',
                f'{high_byte:02X}',
            ])
            print(data_frame)
            print(specifications_modbus_device_id_text)
            print(specifications_modbus_function_code_text)
            print(specifications_modbus_read_request_starting_address_hb_text)
            print(specifications_modbus_read_request_starting_address_lb_text)
            print(specifications_modbus_function_fc01_request_quantity_of_coils_hb_text)
            print(specifications_modbus_function_fc01_request_quantity_of_coils_lb_text)
            # quit()
            output_text += dedent(f'''
                The complete response data frame is: {data_frame}
            ''')

            ###
            ###
            ###

            sql_items = sql_utils.sql__get_all__by_specification_id__new(
                db_filepath,
                specifications_modbus_function_fc01_table_name,
                specification_id,
            )
            ###
            specification_modbus_function_fc01_request_intro_text = sql_item['specification_modbus_function_fc01_request_intro_text']
            specification_modbus_function_fc01_request_starting_address_text = sql_item['specification_modbus_function_fc01_request_starting_address_text']
            specification_modbus_function_fc01_request_quantity_of_coils_text = sql_item['specification_modbus_function_fc01_request_quantity_of_coils_text']
            specification_modbus_function_fc01_response_intro_text = sql_item['specification_modbus_function_fc01_response_intro_text']
            specification_modbus_function_fc01_response_byte_count_text = sql_item['specification_modbus_function_fc01_response_byte_count_text']
            specification_modbus_function_fc01_response_coil_status_text = sql_item['specification_modbus_function_fc01_response_coil_status_text']
            ###
            print(specification_modbus_function_fc01_request_intro_text)
            print(specification_modbus_function_fc01_request_starting_address_text)
            print(specification_modbus_function_fc01_request_quantity_of_coils_text)
            print(specification_modbus_function_fc01_response_intro_text)
            print(specification_modbus_function_fc01_response_byte_count_text)
            print(specification_modbus_function_fc01_response_coil_status_text)
            ###
            output_text += dedent(f'''
                {specification_modbus_function_fc01_response_intro_text}
            ''')
            ###
            items = sql_specifications_modbus_get_all()
            item = items[0]
            specification_modbus_device_id_text = item['specification_modbus_device_id_text']
            specification_modbus_function_code_text = '1'
            # print(json.dumps(items, indent=4))
            # quit()
            # specification_modbus_function_fc01_response_coil_status_hb_text = (int(specification_modbus_function_fc01_response_coil_status_text) >> 8) & 0xFF
            # specification_modbus_function_fc01_response_coil_status_lb_text = int(specification_modbus_function_fc01_response_coil_status_text) & 0xFF
            specification_modbus_function_fc01_response_coil_status_hb_text = specification_modbus_function_fc01_response_coil_status_text
            specification_modbus_function_fc01_response_coil_status_lb_text = specification_modbus_function_fc01_response_coil_status_text
            hex_list = [
                f'{specification_modbus_device_id_text}',
                f'{specification_modbus_function_code_text}',
                f'{specification_modbus_function_fc01_response_byte_count_text}',
                f'{specification_modbus_function_fc01_response_coil_status_hb_text}',
                f'{specification_modbus_function_fc01_response_coil_status_lb_text}',
            ]
            print(json.dumps(hex_list, indent=4))
            ###
            try: 
                data = bytes(int(x, 16) for x in hex_list)
                crc = crc16(data)
                high_byte = (crc >> 8) & 0xFF
                low_byte  = crc & 0xFF
                high_byte = f'{high_byte:02X}'
                low_byte = f'{low_byte:02X}'
            except:
                high_byte = 'XX'
                low_byte  = 'XX'
            output_text += dedent(f'''
                | Field                           | Value (HEX)                          |
                | --------------------------------- | ------------------------------------ |
                | Slave Address                     | {str(specification_modbus_device_id_text)} |
                | Function Code                     | {str(specification_modbus_function_code_text)} |
                | Byte Count                        | {str(specification_modbus_function_fc01_response_byte_count_text)} |
                | Register Data - High Byte         | {str(specification_modbus_function_fc01_response_coil_status_hb_text)} |
                | Register Data - Low Byte          | {str(specification_modbus_function_fc01_response_coil_status_lb_text)} |
                | CRC-16 - High Byte                | {high_byte} |
                | CRC-16 - Low Byte                 | {low_byte}  |
            ''')
            data_frame = ' '.join([
                specification_modbus_device_id_text, 
                specification_modbus_function_code_text, 
                specification_modbus_function_fc01_response_byte_count_text, 
                specification_modbus_function_fc01_response_coil_status_hb_text, 
                specification_modbus_function_fc01_response_coil_status_lb_text, 
                f'{low_byte}',
                f'{high_byte}',
            ])
            print(data_frame)
            print(specification_modbus_device_id_text)
            print(specification_modbus_function_code_text)
            print(specification_modbus_function_fc01_response_byte_count_text)
            print(specification_modbus_function_fc01_response_coil_status_hb_text)
            print(specification_modbus_function_fc01_response_coil_status_lb_text)
            # quit()

            output_text += dedent(f'''
                The complete response data frame is: {data_frame}
            ''')
            
            output_text += dedent(f'''
                ---
            ''')

            ###
            ###
            ###

            output_text += dedent(f'''
                The Relay Module (Slave) shall respond to CORE (Master) with an Error code if the request is not valid using the following message.
            ''')
            output_text += dedent(f'''
                | Field                           | Value (HEX)                          |
                | --------------------------------- | ------------------------------------ |
                | Slave Address                     | {str(specification_modbus_device_id_text)} |
                | Function Code                     | {str(specification_modbus_function_code_text)} |
                | Exception Code                    | XX |
                | CRC-16 - High Byte                | XX |
                | CRC-16 - Low Byte                 | XX |
            ''')

            data_frame = ' '.join([
                specification_modbus_device_id_text, 
                specification_modbus_function_code_text, 
                f'XX', 
                f'XX',
                f'XX',
            ])

            output_text += dedent(f'''
                The complete response data frame is: {data_frame}
            ''')
            
            output_text += dedent(f'''
                ---
            ''')

            output_text += dedent(f'''
                Example CORE (Master) Code:
            ''')
            adr = specification_modbus_function_fc01_request_starting_address_text
            qty = specification_modbus_function_fc01_request_quantity_of_coils_text
            output_text += dedent(f'''
                ```arduino
                void loop()
                {{
                    // ...

                    const char* address_coil_{adr} = "0000{adr}";
                    uint16_t address_coil_{adr}_zero_based = atoi(address_coil_{adr}) - 1;
                    ret = node.readDiscreteInputs(address_coil_{adr}_zero_based, {qty});
                    if (ret == node.ku8MBSuccess)
                    {{
                        int nn = node.getResponseBuffer(0);
                        Serial.print("digital read RELAY_DRIVER_{adr}_PIN:");
                        Serial.println(nn);
                        lcd.setCursor(0, 1);
                        lcd.print(nn);
                    }}
                    
                    // ...
                }}
                ```
            ''')
            
            output_text += dedent(f'''
                ---
            ''')

            output_text += dedent(f'''
                Example Module Realy (Slave) Code:
            ''')
            byte_count = specification_modbus_function_fc01_response_byte_count_text
            coil_status = specification_modbus_function_fc01_response_coil_status_text

            output_text += dedent(f'''
                ```arduino
                #include <ModbusSlave.h>      
                
                HardwareSerial rs485_serial(1);          
                #define RE_DE_PIN 16

                Modbus slave(rs485_serial, 1, RE_DE_PIN);

                // ...

                uint8_t relay1_state = LOW;
                
                // ...

                void setup() 
                {{
                    // ...

                    slave.cbVector[CB_READ_DISCRETE_INPUTS] = readDiscreteInputs; // FC02
                    
                    // ...
                    
                    slave.begin(9600);
                }}

                void loop()
                {{
                    // ...

                    slave.poll();

                    // ...
                }}

                uint8_t readDiscreteInputs(uint8_t fc, uint16_t address, uint16_t length, void* data)
                {{
                    // Serial.printf("FC=%u, Address=%u, Length=%u -> ", fc, address, length);

                    if (length != {byte_count}) return STATUS_ILLEGAL_DATA_VALUE;
                        
                    // ...

                    if (address == {adr})
                    {{
                        // Serial.print("RELAY {adr} STATE: ");
                        // Serial.println(relay1_state);

                        slave.writeCoilToBuffer({adr}, relay1_state);
                        
                        return STATUS_OK;
                    }}
                
                    // ...

                    return STATUS_ILLEGAL_DATA_ADDRESS;
                }}
                ```
            ''')

            # output_text += dedent(f'''
            #     ---
            # ''')

        elif specification_template_text.strip().lower() == 'modbus_register_map':
            output_text += dedent(f'''
                The following table lists the address ranges for different modbus operations.
            ''')
            specification_modbus_register_map_range_items = sql_utils.sql__get_all__by_specification_id(
                db_filepath,
                specifications_modbus_register_map_range_table_name,
                specification_id,
            )
            rows = []
            for specification_modbus_register_map_range_item in specification_modbus_register_map_range_items:
                rows.append(f'''| {specification_modbus_register_map_range_item['specification_modbus_register_map_range_address_start_text']}-{specification_modbus_register_map_range_item['specification_modbus_register_map_range_address_end_text']} | {specification_modbus_register_map_range_item['specification_modbus_register_map_range_category_text']} |''')
            rows = '\n'.join(rows)
            ###
            output_text += dedent(f'''
                | Address Range                     | Category                          |
                | --------------------------------- | ------------------------------------ |
                {rows}
            ''')
            output_text += dedent(f'''
                ---
            ''')
            ###
            output_text += dedent(f'''
                The following table lists the specific addresses for each modbus operation.
            ''')
            specification_modbus_register_map_items = sql_utils.sql__specifications__modbus_register_map__get_all_by_specification_id(
                db_filepath,
                specifications_modbus_register_map_table_name,
                specification_id,
            )
            registers_table_rows = []
            for specification_modbus_register_map_item in specification_modbus_register_map_items:
                registers_table_rows.append(f'''| {specification_modbus_register_map_item['specification_modbus_register_map_address_text']} | {specification_modbus_register_map_item['specification_modbus_register_map_parameter_text']} |''')
            registers_table_rows = '\n'.join(registers_table_rows)
            ###
            output_text += dedent(f'''
                | Address                           | Parameter                          |
                | --------------------------------- | ------------------------------------ |
                {registers_table_rows}
            ''')


        # jump            
        elif specification_template_text.strip().lower() == 'modbus_fc05':
            sql_items = sql_utils.sql__get_all__by_specification_id__new(
                db_filepath,
                specifications_modbus_function_fc05_table_name,
                specification_id,
            )
            sql_item = sql_items[0]
            print(json.dumps(sql_item, indent=4))
            # quit()
            specification_modbus_function_fc05_request_intro_text = sql_item['specification_modbus_function_fc05_request_intro_text']
            specification_modbus_function_fc05_request_output_address_text = sql_item['specification_modbus_function_fc05_request_output_address_text']
            specification_modbus_function_fc05_request_output_value_text = sql_item['specification_modbus_function_fc05_request_output_value_text']
            specification_modbus_function_fc05_response_intro_text = sql_item['specification_modbus_function_fc05_response_intro_text']
            specification_modbus_function_fc05_response_output_address_text = sql_item['specification_modbus_function_fc05_response_output_address_text']
            specification_modbus_function_fc05_response_output_value_text = sql_item['specification_modbus_function_fc05_response_output_value_text']
            ###
            print(specification_modbus_function_fc05_request_intro_text)
            print(specification_modbus_function_fc05_request_output_address_text)
            print(specification_modbus_function_fc05_request_output_value_text)
            print(specification_modbus_function_fc05_response_intro_text)
            print(specification_modbus_function_fc05_response_output_address_text)
            print(specification_modbus_function_fc05_response_output_value_text)
            # quit()
            output_text += dedent(f'''
                {specification_modbus_function_fc05_request_intro_text}
            ''')
            ###
            items = sql_specifications_modbus_get_all()
            item = items[0]
            specifications_modbus_device_id_text = item['specification_modbus_device_id_text']
            specifications_modbus_function_code_text = '5'
            # print(json.dumps(items, indent=4))
            # quit()
            specifications_modbus_function_fc05_request_output_address_hb_text = (int(specification_modbus_function_fc05_request_output_address_text) >> 8) & 0xFF
            specifications_modbus_function_fc05_request_output_address_lb_text = int(specification_modbus_function_fc05_request_output_address_text) & 0xFF
            specifications_modbus_function_fc05_response_output_value_hb_text = (int(specification_modbus_function_fc05_response_output_value_text) >> 8) & 0xFF
            specifications_modbus_function_fc05_response_output_value_lb_text = int(specification_modbus_function_fc05_response_output_value_text) & 0xFF
            hex_list = [
                f'{specifications_modbus_device_id_text}',
                f'{specifications_modbus_function_code_text}',
                f'{specifications_modbus_function_fc05_request_output_address_hb_text}',
                f'{specifications_modbus_function_fc05_request_output_address_lb_text}',
                f'{specifications_modbus_function_fc05_response_output_value_hb_text}',
                f'{specifications_modbus_function_fc05_response_output_value_lb_text}',
            ]
            print(json.dumps(hex_list, indent=4))
            # quit()
            try: 
                data = bytes(int(x, 16) for x in hex_list)
                crc = crc16(data)
                high_byte = (crc >> 8) & 0xFF
                low_byte  = crc & 0xFF
            except:
                high_byte = 'XX'
                low_byte  = 'XX'
                high_byte = 0
                low_byte  = 0
            ###
            output_text += dedent(f'''
                | Field                             | Value (HEX)                          |
                | --------------------------------- | ------------------------------------ |
                | Slave Address                     | {str(specifications_modbus_device_id_text).zfill(2)} |
                | Function Code                     | {str(specifications_modbus_function_code_text).zfill(2)} |
                | Output Address - High Byte        | {str(specifications_modbus_function_fc05_request_output_address_hb_text).zfill(2)} |
                | Output Address - Low Byte         | {str(specifications_modbus_function_fc05_request_output_address_lb_text).zfill(2)} |
                | Output Value - High Byte          | {str(specifications_modbus_function_fc05_response_output_value_hb_text).zfill(2)} |
                | Output Value - Low Byte           | {str(specifications_modbus_function_fc05_response_output_value_lb_text).zfill(2)} |
                | CRC-16 - High Byte                | {high_byte:02X} |
                | CRC-16 - Low Byte                 | {low_byte:02X}  |
            ''')
            data_frame = ' '.join([
                f'{specifications_modbus_device_id_text}', 
                f'{specifications_modbus_function_code_text}', 
                f'{specifications_modbus_function_fc05_request_output_address_hb_text}', 
                f'{specifications_modbus_function_fc05_request_output_address_hb_text}', 
                f'{specifications_modbus_function_fc05_response_output_value_hb_text}', 
                f'{specifications_modbus_function_fc05_response_output_value_hb_text}', 
                f'{low_byte:02X}',
                f'{high_byte:02X}',
            ])
            print(data_frame)
            print(specifications_modbus_device_id_text)
            print(specifications_modbus_function_code_text)
            print(specifications_modbus_function_fc05_request_output_address_hb_text)
            print(specifications_modbus_function_fc05_request_output_address_lb_text)
            print(specifications_modbus_function_fc05_response_output_value_hb_text)
            print(specifications_modbus_function_fc05_response_output_value_lb_text)
            # quit()
            output_text += dedent(f'''
                The complete response data frame is: {data_frame}
            ''')

            """

            ###
            ###
            ###

            sql_items = sql_utils.sql__get_all__by_specification_id__new(
                db_filepath,
                specifications_modbus_function_fc01_table_name,
                specification_id,
            )
            ###
            specification_modbus_function_fc01_request_intro_text = sql_item['specification_modbus_function_fc01_request_intro_text']
            specification_modbus_function_fc01_request_starting_address_text = sql_item['specification_modbus_function_fc01_request_starting_address_text']
            specification_modbus_function_fc01_request_quantity_of_coils_text = sql_item['specification_modbus_function_fc01_request_quantity_of_coils_text']
            specification_modbus_function_fc01_response_intro_text = sql_item['specification_modbus_function_fc01_response_intro_text']
            specification_modbus_function_fc01_response_byte_count_text = sql_item['specification_modbus_function_fc01_response_byte_count_text']
            specification_modbus_function_fc01_response_coil_status_text = sql_item['specification_modbus_function_fc01_response_coil_status_text']
            ###
            print(specification_modbus_function_fc01_request_intro_text)
            print(specification_modbus_function_fc01_request_starting_address_text)
            print(specification_modbus_function_fc01_request_quantity_of_coils_text)
            print(specification_modbus_function_fc01_response_intro_text)
            print(specification_modbus_function_fc01_response_byte_count_text)
            print(specification_modbus_function_fc01_response_coil_status_text)
            ###
            output_text += dedent(f'''
                {specification_modbus_function_fc01_response_intro_text}
            ''')
            ###
            items = sql_specifications_modbus_get_all()
            item = items[0]
            specification_modbus_device_id_text = item['specification_modbus_device_id_text']
            specification_modbus_function_code_text = '1'
            # print(json.dumps(items, indent=4))
            # quit()
            # specification_modbus_function_fc01_response_coil_status_hb_text = (int(specification_modbus_function_fc01_response_coil_status_text) >> 8) & 0xFF
            # specification_modbus_function_fc01_response_coil_status_lb_text = int(specification_modbus_function_fc01_response_coil_status_text) & 0xFF
            specification_modbus_function_fc01_response_coil_status_hb_text = specification_modbus_function_fc01_response_coil_status_text
            specification_modbus_function_fc01_response_coil_status_lb_text = specification_modbus_function_fc01_response_coil_status_text
            hex_list = [
                f'{specification_modbus_device_id_text}',
                f'{specification_modbus_function_code_text}',
                f'{specification_modbus_function_fc01_response_byte_count_text}',
                f'{specification_modbus_function_fc01_response_coil_status_hb_text}',
                f'{specification_modbus_function_fc01_response_coil_status_lb_text}',
            ]
            print(json.dumps(hex_list, indent=4))
            ###
            try: 
                data = bytes(int(x, 16) for x in hex_list)
                crc = crc16(data)
                high_byte = (crc >> 8) & 0xFF
                low_byte  = crc & 0xFF
                high_byte = f'{high_byte:02X}'
                low_byte = f'{low_byte:02X}'
            except:
                high_byte = 'XX'
                low_byte  = 'XX'
            output_text += dedent(f'''
                | Field                           | Value (HEX)                          |
                | --------------------------------- | ------------------------------------ |
                | Slave Address                     | {str(specification_modbus_device_id_text)} |
                | Function Code                     | {str(specification_modbus_function_code_text)} |
                | Byte Count                        | {str(specification_modbus_function_fc01_response_byte_count_text)} |
                | Register Data - High Byte         | {str(specification_modbus_function_fc01_response_coil_status_hb_text)} |
                | Register Data - Low Byte          | {str(specification_modbus_function_fc01_response_coil_status_lb_text)} |
                | CRC-16 - High Byte                | {high_byte} |
                | CRC-16 - Low Byte                 | {low_byte}  |
            ''')
            data_frame = ' '.join([
                specification_modbus_device_id_text, 
                specification_modbus_function_code_text, 
                specification_modbus_function_fc01_response_byte_count_text, 
                specification_modbus_function_fc01_response_coil_status_hb_text, 
                specification_modbus_function_fc01_response_coil_status_lb_text, 
                f'{low_byte}',
                f'{high_byte}',
            ])
            print(data_frame)
            print(specification_modbus_device_id_text)
            print(specification_modbus_function_code_text)
            print(specification_modbus_function_fc01_response_byte_count_text)
            print(specification_modbus_function_fc01_response_coil_status_hb_text)
            print(specification_modbus_function_fc01_response_coil_status_lb_text)
            # quit()

            output_text += dedent(f'''
                The complete response data frame is: {data_frame}
            ''')
            
            output_text += dedent(f'''
                ---
            ''')

            ###
            ###
            ###

            output_text += dedent(f'''
                The Relay Module (Slave) shall respond to CORE (Master) with an Error code if the request is not valid using the following message.
            ''')
            output_text += dedent(f'''
                | Field                           | Value (HEX)                          |
                | --------------------------------- | ------------------------------------ |
                | Slave Address                     | {str(specification_modbus_device_id_text)} |
                | Function Code                     | {str(specification_modbus_function_code_text)} |
                | Exception Code                    | XX |
                | CRC-16 - High Byte                | XX |
                | CRC-16 - Low Byte                 | XX |
            ''')

            data_frame = ' '.join([
                specification_modbus_device_id_text, 
                specification_modbus_function_code_text, 
                f'XX', 
                f'XX',
                f'XX',
            ])

            output_text += dedent(f'''
                The complete response data frame is: {data_frame}
            ''')
            
            output_text += dedent(f'''
                ---
            ''')

            output_text += dedent(f'''
                Example CORE (Master) Code:
            ''')
            adr = specification_modbus_function_fc01_request_starting_address_text
            qty = specification_modbus_function_fc01_request_quantity_of_coils_text
            output_text += dedent(f'''
                ```arduino
                void loop()
                {{
                    // ...

                    const char* address_coil_{adr} = "0000{adr}";
                    uint16_t address_coil_{adr}_zero_based = atoi(address_coil_{adr}) - 1;
                    ret = node.readDiscreteInputs(address_coil_{adr}_zero_based, {qty});
                    if (ret == node.ku8MBSuccess)
                    {{
                        int nn = node.getResponseBuffer(0);
                        Serial.print("digital read RELAY_DRIVER_{adr}_PIN:");
                        Serial.println(nn);
                        lcd.setCursor(0, 1);
                        lcd.print(nn);
                    }}
                    
                    // ...
                }}
                ```
            ''')
            
            output_text += dedent(f'''
                ---
            ''')

            output_text += dedent(f'''
                Example Module Realy (Slave) Code:
            ''')
            byte_count = specification_modbus_function_fc01_response_byte_count_text
            coil_status = specification_modbus_function_fc01_response_coil_status_text

            output_text += dedent(f'''
                ```arduino
                #include <ModbusSlave.h>      
                
                HardwareSerial rs485_serial(1);          
                #define RE_DE_PIN 16

                Modbus slave(rs485_serial, 1, RE_DE_PIN);

                // ...

                uint8_t relay1_state = LOW;
                
                // ...

                void setup() 
                {{
                    // ...

                    slave.cbVector[CB_READ_DISCRETE_INPUTS] = readDiscreteInputs; // FC02
                    
                    // ...
                    
                    slave.begin(9600);
                }}

                void loop()
                {{
                    // ...

                    slave.poll();

                    // ...
                }}

                uint8_t readDiscreteInputs(uint8_t fc, uint16_t address, uint16_t length, void* data)
                {{
                    // Serial.printf("FC=%u, Address=%u, Length=%u -> ", fc, address, length);

                    if (length != {byte_count}) return STATUS_ILLEGAL_DATA_VALUE;
                        
                    // ...

                    if (address == {adr})
                    {{
                        // Serial.print("RELAY {adr} STATE: ");
                        // Serial.println(relay1_state);

                        slave.writeCoilToBuffer({adr}, relay1_state);
                        
                        return STATUS_OK;
                    }}
                
                    // ...

                    return STATUS_ILLEGAL_DATA_ADDRESS;
                }}
                ```
            ''')
            """

            # output_text += dedent(f'''
            #     ---
            # ''')
            
            

        output_text += dedent(f'''
            ---
        ''')

        # print(json.dumps(specification_item, indent=4))
        # quit()

    output_text += f'\n\n'
    output_text += dedent(f'''
        </body>
    ''').strip() + '\n'
    with open(output_filepath, 'w', encoding="utf-8") as f: f.write(output_text)


###########################################################
# TKINTER UI
###########################################################

padx = 10

root = tk.Tk()
root.geometry("1280x720")

menu = tk.Menu(root)
root.config(menu=menu)

file_menu = tk.Menu(menu, tearoff=False)
menu.add_cascade(label="File", menu=file_menu)

file_menu.add_command(label="New", command=new_project)
file_menu.add_command(label="Open...", command=open_project)
file_menu.add_command(label="Save", command=save_project)
file_menu.add_separator()
file_menu.add_command(label="Exit", command=root.destroy)

tabs = ttk.Notebook(root)
tabs.pack(fill="both", expand=True)

# ----------------------------------------------------------
# STAKEHOLDERS TAB
# ----------------------------------------------------------

stakeholders_tab = tk.Frame(tabs)
tabs.add(stakeholders_tab, text="Stakeholders")

# ..........................................................
# STAKEHOLDERS FRAME LEFT
# ..........................................................

frame_left = tk.Frame(stakeholders_tab, width=200)
frame_left.pack(side="left", fill="y")
frame_left.pack_propagate(False)

tk.Label(frame_left, text="Stakeholder First Name").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
entry_stakeholder_name_first = tk.Entry(frame_left)
entry_stakeholder_name_first.pack(fill="x", padx=(padx, padx))

tk.Label(frame_left, text="Stakeholder Last Name").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
entry_stakeholder_name_last = tk.Entry(frame_left)
entry_stakeholder_name_last.pack(fill="x", padx=(padx, padx))

tk.Label(frame_left, text="Stakeholder Role").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
dropdown = ttk.Combobox(frame_left, values=stakeholder_roles)
dropdown.pack(fill="x", padx=(padx, padx))

tk.Label(frame_left, text="Stakeholder Category").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
entry_stakeholder_category = tk.Entry(frame_left)
entry_stakeholder_category.pack(fill="x", padx=(padx, padx))

tk.Label(frame_left, text="Stakeholder Purpose").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
entry_stakeholder_purpose = tk.Entry(frame_left)
entry_stakeholder_purpose.pack(fill="x", padx=(padx, padx))

tk.Button(frame_left, text="Insert Stakeholder", command=tk_stakeholder_insert).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# ..........................................................
# STAKEHOLDERS FRAME CENTER
# ..........................................................

frame_center = tk.Frame(stakeholders_tab)
frame_center.pack(side="left", fill="both", expand=True)

cols = [
    "stakeholder_id", 
    "stakeholder_name_first",
    "stakeholder_name_last",
    "stakeholder_role",
    "stakeholder_category",
    "stakeholder_purpose",
]

tree = ttk.Treeview(frame_center, columns=cols, show="headings")
tree.pack(fill="both", expand=True)

for col in cols:
    tree.heading(col, text=col)
    tree.column(col, width=1)

tk_stakeholder_view()

tree.bind("<Delete>", tk_stakeholder_delete)

def stakeholder_select(event):
    if not tree.selection(): return
    values = tree.item(tree.selection()[0])["values"]
    entry_stakeholder_name_first.delete(0, tk.END)
    entry_stakeholder_name_first.insert(0, values[1])
    entry_stakeholder_name_last.delete(0, tk.END)
    entry_stakeholder_name_last.insert(0, values[2])
    dropdown.set(values[3])
    entry_stakeholder_category.delete(0, tk.END)
    entry_stakeholder_category.insert(0, values[4])
    entry_stakeholder_purpose.delete(0, tk.END)
    entry_stakeholder_purpose.insert(0, values[5])

tree.bind("<<TreeviewSelect>>", stakeholder_select)


tk.Button(
    frame_left,
    text="Update",
    command=tk_stakeholder_update
).pack(fill="x", padx=padx, pady=10)



###########################################################
# QUESTIONS TAB
###########################################################
questions_tab = tk.Frame(tabs)
tabs.add(questions_tab, text="Questions")

questions_frame_left = tk.Frame(questions_tab, width=200)
questions_frame_left.pack(side="left", fill="y")
questions_frame_left.pack_propagate(False)

padx = 10
tk.Label(questions_frame_left, text="Question Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
questions_entry_question_text = tk.Entry(questions_frame_left)
questions_entry_question_text.pack(fill="x", padx=(padx, padx))

questions_combobox_stakeholder_values = [
    f'''
        {item['stakeholder_id']} ({item['stakeholder_role']} - {item['stakeholder_name_first']} {item['stakeholder_name_last']})
    ''' for item in sql_stakeholders_get_all()
]
tk.Label(questions_frame_left, text="Question Stakeholder ID").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
questions_combobox_stakeholder = ttk.Combobox(
    questions_frame_left, 
    values=questions_combobox_stakeholder_values
)
questions_combobox_stakeholder.pack(fill="x", padx=(padx, padx))

questions_frame_center = tk.Frame(questions_tab)
questions_frame_center.pack(side="left", fill="both", expand=True)

tk.Button(questions_frame_left, text="Insert Question", command=question_insert).pack(fill="x", padx=(padx, padx), pady=(10, 0))

questions_fields = [
    "question_id", 
    "question_text",
    "stakeholder_id",
    "stakeholder",
]

questions_tree = ttk.Treeview(
    questions_frame_center, 
    columns=questions_fields, 
    show="headings"
)
questions_tree.pack(fill="both", expand=True)

for col in questions_fields:
    questions_tree.heading(col, text=col)
    questions_tree.column(col, width=1)

questions_view()

# if tabs.nametowidget(tabs.select()) == questions_tab:
questions_tree.bind("<Delete>", questions_delete)


questions_tree.bind("<<TreeviewSelect>>", questions_select)


tk.Button(
    questions_frame_left,
    text="Update",
    command=questions_update
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    questions_frame_left,
    text="Print Questions",
    command=questions_print
).pack(fill="x", padx=(padx, padx), pady=(10, 0))



###########################################################
# ANSWERS TAB
###########################################################

padx = 10

answers_fields = [
    "answer_id", 
    "answer_text",
    "question_id",
    "question_text",
    "stakeholder_id",
    "stakeholder_text",
]

answers_tab = tk.Frame(tabs)
tabs.add(answers_tab, text="Answers")

answers_frame_left = tk.Frame(answers_tab, width=200)
answers_frame_left.pack(side="left", fill="y")
answers_frame_left.pack_propagate(False)

# tk.Label(answers_frame_left, text="Answer Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# answers_entry_answer_text = tk.Entry(answers_frame_left)
# answers_entry_answer_text.pack(fill="x", padx=(padx, padx))

# answers_combobox_stakeholder_values = [
#     f'''
#         {item['question_id']} ({item['question_text']})
#     '''.strip()
#     for item in sql_questions_get_all()
# ]
# tk.Label(answers_frame_left, text="Question ID").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# answers_combobox_stakeholder = ttk.Combobox(
#     answers_frame_left, 
#     values=answers_combobox_stakeholder_values
# )
# answers_combobox_stakeholder.pack(fill="x", padx=(padx, padx))

tk.Label(answers_frame_left, text="Question ID").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
answers_entry_question_id = tk.Entry(answers_frame_left)
answers_entry_question_id.pack(fill="x", padx=(padx, padx))
answers_entry_question_id.config(state="disabled")

# answers_entry_question_text = tk.Entry(answers_frame_left)
# answers_entry_question_text.pack(fill="x", padx=(padx, padx))

entry = tk.Entry(root)
entry.config(state="disabled")
bg = entry.cget("disabledbackground")
fg = entry.cget("disabledforeground")

tk.Label(answers_frame_left, text="Question Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
answers_text_question_text = tk.Text(answers_frame_left, wrap="word", height=5)
answers_text_question_text.pack(fill="x", padx=(padx, padx))
answers_text_question_text.config(state="disabled", bg=bg, fg=fg)

tk.Label(answers_frame_left, text="Answer Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
answers_text_answer_text = tk.Text(answers_frame_left, wrap="word", height=10)
answers_text_answer_text.pack(fill="x", padx=(padx, padx))

tk.Button(
    answers_frame_left,
    text="Insert Answer",
    command=tk_answers_insert
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    answers_frame_left,
    text="Update Answer",
    command=tk_answers_update
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# ..........................................................
# ANSWERS FRAME CENTER
# ..........................................................

answers_frame_center = tk.Frame(answers_tab)
answers_frame_center.pack(side="left", fill="both", expand=True)

answers_tree = ttk.Treeview(
    answers_frame_center, 
    columns=answers_fields, 
    show="headings"
)
answers_tree.pack(fill="both", expand=True)

for col in answers_fields:
    answers_tree.heading(col, text=col)
    answers_tree.column(col, width=1)

tk_answers_view()

answers_tree.bind("<Delete>", tk_answers_delete)
answers_tree.bind("<<TreeviewSelect>>", tk_answers_select)



###########################################################
# STATEMENTS TAB
###########################################################

padx = 10

statements_fields = [
    "statement_id",
    "statement_text",
    "answer_id",
    "answer_text",
]

statements_tab = tk.Frame(tabs)
tabs.add(statements_tab, text="Statements")

statements_frame_left = tk.Frame(statements_tab, width=200)
statements_frame_left.pack(side="left", fill="y")
statements_frame_left.pack_propagate(False)

tk.Label(statements_frame_left, text="Answer ID").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
statements_entry_answer_id = tk.Entry(statements_frame_left)
statements_entry_answer_id.pack(fill="x", padx=(padx, padx))
statements_entry_answer_id.config(state="disabled")

tk.Label(statements_frame_left, text="Answer Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
statements_text_answer_text = tk.Text(statements_frame_left, wrap="word", height=15)
statements_text_answer_text.pack(fill="x", padx=(padx, padx))
statements_text_answer_text.config(state="disabled", bg=bg, fg=fg)

tk.Label(statements_frame_left, text="Statement Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
statements_text_statement_text = tk.Text(statements_frame_left, wrap="word", height=10)
statements_text_statement_text.pack(fill="x", padx=(padx, padx))

tk.Button(
    statements_frame_left,
    text="Insert Statement",
    command=tk_statements_insert
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    statements_frame_left,
    text="Update Statement",
    command=tk_statements_update
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# ..........................................................
# STATEMENTS FRAME CENTER
# ..........................................................

statement_frame_center = tk.Frame(statements_tab)
statement_frame_center.pack(side="left", fill="both", expand=True)

statements_tree = ttk.Treeview(
    statement_frame_center, 
    columns=statements_fields, 
    show="headings"
)
statements_tree.pack(fill="both", expand=True)

for col in statements_fields:
    statements_tree.heading(col, text=col)
    statements_tree.column(
        col, 
        stretch=False
    )
statements_tree.column(
    "statement_id", 
    width=100,
    stretch=False,
)
statements_tree.column(
    "statement_text", 
    width=120,
    stretch=True,
)
statements_tree.column(
    "answer_id", 
    width=100,
    stretch=False,
)
statements_tree.column(
    "answer_text", 
    width=100,
    stretch=False,
)

statements_tree.tag_configure("blank", background="white")
statements_tree.tag_configure("tmp", background="yellow")
statements_tree.tag_configure("done", background="green")

tk_statements_view()

statements_tree.bind("<Delete>", tk_statements_delete)
statements_tree.bind("<<TreeviewSelect>>", tk_statements_select)


###########################################################
# REQUIREMENTS TAB
###########################################################

padx = 10

requirements_fields = [
    "requirement_id",
    "requirement_text",
    "requirements_statements_ids",
]

requirements_statements_fields = [
    "statement_id",
    "statement_text",
]

requirements_tab = tk.Frame(tabs)
tabs.add(requirements_tab, text="Requirements")

requirements_frame_left = tk.Frame(requirements_tab, width=200)
requirements_frame_left.pack(side="left", fill="y")
requirements_frame_left.pack_propagate(False)

tk.Label(requirements_frame_left, text="Statement ID").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
requirements_entry_statement_id = tk.Entry(requirements_frame_left)
requirements_entry_statement_id.pack(fill="x", padx=(padx, padx))
requirements_entry_statement_id.config(state="disabled")

tk.Label(requirements_frame_left, text="Statement Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
requirements_text_statement_text = tk.Text(requirements_frame_left, wrap="word", height=5)
requirements_text_statement_text.pack(fill="x", padx=(padx, padx))
requirements_text_statement_text.config(state="disabled", bg=bg, fg=fg)

tk.Button(
    requirements_frame_left,
    text="Add Statement",
    command=tk_requirements_statement_add
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# Listbox with multiple selection
tk.Label(requirements_frame_left, text="Statement List").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
requirements_listbox = tk.Listbox(requirements_frame_left, selectmode=tk.EXTENDED, height=5)
requirements_listbox.pack(fill="both", expand=True, padx=10, pady=10)

tk.Label(requirements_frame_left, text="Requirement Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
requirements_text_requirement_text = tk.Text(requirements_frame_left, wrap="word", height=10)
requirements_text_requirement_text.pack(fill="x", padx=(padx, padx))

def requirements_listbox_item_delete(event=None):
    for index in reversed(requirements_listbox.curselection()):
        text = requirements_listbox.get(index)
        requirements_statements_list_cur.remove(text)  # Remove matching string from your list
        requirements_listbox.delete(index)
        tk_statements_view()

requirements_listbox.bind("<Delete>", requirements_listbox_item_delete)

tk.Button(
    requirements_frame_left,
    text="Insert Requirement",
    command=tk_requirements_insert
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    requirements_frame_left,
    text="Update Requirement",
    command=tk_requirements_update
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# ..........................................................
# REQUIREMENTS FRAME CENTER
# ..........................................................

requirements_frame_center = tk.Frame(requirements_tab)
requirements_frame_center.pack(side="left", fill="both", expand=True)

tk.Label(requirements_frame_center, text="Search").pack(anchor="w", pady=(10, 0))
requirements_entry_search = tk.Entry(requirements_frame_center)
requirements_entry_search.pack(fill="x", pady=(0, padx))

def on_key_release(event):
    entry_text = requirements_entry_search.get()
    sql_requirements_items = sql_requirements_get_all()
    sql_requirements_items_filter = [
        item
        for item in sql_requirements_items
        if entry_text in item['requirement_text']
    ]
    tk_requirements_view(sql_requirements_items_filter)

    print(entry_text)  # Current text
    print(sql_requirements_items)

requirements_entry_search.bind("<KeyRelease>", on_key_release)



requirements_tree = ttk.Treeview(
    requirements_frame_center,
    columns=requirements_fields,
    show="headings"
)
requirements_tree.pack(fill="both", expand=True)

for col in requirements_fields:
    requirements_tree.heading(col, text=col)
    requirements_tree.column(
        col, 
        stretch=False
    )
requirements_tree.column(
    "requirement_id",
    width=100,
    stretch=False,
)
requirements_tree.column(
    "requirement_text",
    width=120,
    stretch=True,
)
requirements_tree.column(
    "requirements_statements_ids",
    width=100,
    stretch=False,
)

tk_requirements_view()

requirements_tree.bind("<Delete>", tk_requirements_delete)
requirements_tree.bind("<<TreeviewSelect>>", tk_requirements_select)



requirements_tree.tag_configure("blank", background="white")
requirements_tree.tag_configure("tmp", background="yellow")
requirements_tree.tag_configure("done", background="green")

requirements_statements_tree = ttk.Treeview(
    requirements_frame_center,
    columns=requirements_statements_fields,
    show="headings"
)
requirements_statements_tree.pack(fill="both", expand=True)
for col in requirements_statements_fields:
    requirements_statements_tree.heading(col, text=col)
    requirements_statements_tree.column(
        col, 
        stretch=False
    )
requirements_statements_tree.column(
    "statement_id",
    width=100,
    stretch=False,
)
requirements_statements_tree.column(
    "statement_text",
    width=120,
    stretch=True,
)

requirements_tree.bind("<Control-Up>", lambda e: move_record("up"))
requirements_tree.bind("<Control-Down>", lambda e: move_record("down"))

###########################################################
# CATEGORIES TAB
###########################################################

categories_fields = [
    "category_id",
    "category_lvl1_text",
    "category_lvl2_text",
]

categories_tab = tk.Frame(tabs)
tabs.add(categories_tab, text="Categories")

categories_frame_left = tk.Frame(categories_tab, width=200)
categories_frame_left.pack(side="left", fill="y")
categories_frame_left.pack_propagate(False)

# tk.Label(categories_frame_left, text="Category LVL1 ID").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# categories_entry_category_lvl1_id = tk.Entry(categories_frame_left)
# categories_entry_category_lvl1_id.pack(fill="x", padx=(padx, padx))

tk.Label(categories_frame_left, text="Category LVL1 Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
categories_entry_category_lvl1_text = tk.Entry(categories_frame_left)
categories_entry_category_lvl1_text.pack(fill="x", padx=(padx, padx))

tk.Label(categories_frame_left, text="Category LVL2 Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
categories_entry_category_lvl2_text = tk.Entry(categories_frame_left)
categories_entry_category_lvl2_text.pack(fill="x", padx=(padx, padx))

tk.Button(
    categories_frame_left,
    text="Insert Category",
    command=tk_categories_insert
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    categories_frame_left,
    text="Update Category",
    command=tk_categories_update
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Label(categories_frame_left, text="Requirement ID").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
categories_entry_requirement_id = tk.Entry(categories_frame_left)
categories_entry_requirement_id.pack(fill="x", padx=(padx, padx))
categories_entry_requirement_id.config(state="disabled")

tk.Label(categories_frame_left, text="Requirement Text").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
categories_text_requirement_text = tk.Text(categories_frame_left, wrap="word", height=5)
categories_text_requirement_text.pack(fill="x", padx=(padx, padx))
categories_text_requirement_text.config(state="disabled", bg=bg, fg=fg)

tk.Button(
    categories_frame_left,
    text="Insert Requirement",
    command=tk_categories_requirements_insert
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# ..........................................................
# CATEGORIES FRAME CENTER
# ..........................................................

categories_frame_center = tk.Frame(categories_tab)
categories_frame_center.pack(side="left", fill="both", expand=True)

categories_tree = ttk.Treeview(
    categories_frame_center,
    columns=categories_fields,
    show="headings"
)
categories_tree.pack(fill="both", expand=True)

for col in categories_fields:
    categories_tree.heading(col, text=col)
    categories_tree.column(
        col, 
        stretch=False
    )
categories_tree.column(
    "category_id",
    width=120,
    stretch=False,
)
categories_tree.column(
    "category_lvl1_text",
    width=120,
    stretch=False,
)
categories_tree.column(
    "category_lvl2_text",
    width=120,
    stretch=False,
)

tk_categories_view()

categories_tree.bind("<Delete>", tk_categories_delete)
categories_tree.bind("<<TreeviewSelect>>", tk_categories_select)

categories_tree.bind("<Control-Up>", lambda e: tk_categories_move_record("up"))
categories_tree.bind("<Control-Down>", lambda e: tk_categories_move_record("down"))


# requirements_tree.bind("<<TreeviewSelect>>", tk_requirements_select)

categories_requirements_fields = [
    "category_id",
    "category_lvl1_text",
    "category_lvl2_text",
    "requirement_id",
    "requirement_text",
]

categories_requirements_tree = ttk.Treeview(
    categories_frame_center,
    columns=categories_requirements_fields,
    show="headings"
)
categories_requirements_tree.pack(fill="both", expand=True)
for col in categories_requirements_fields:
    categories_requirements_tree.heading(col, text=col)
    categories_requirements_tree.column(col, stretch=False)
categories_requirements_tree.column(
    "category_id",
    width=120,
    stretch=False,
)
categories_requirements_tree.column(
    "category_lvl1_text",
    width=120,
    stretch=False,
)
categories_requirements_tree.column(
    "category_lvl2_text",
    width=120,
    stretch=False,
)
categories_requirements_tree.column(
    "requirement_id",
    width=120,
    stretch=False,
)
categories_requirements_tree.column(
    "requirement_text",
    width=120,
    stretch=True,
)

# tk_categories_requirements_view()

categories_requirements_tree.bind("<Delete>", tk_categories_requirements_delete)


###########################################################
# SPECIFICATIONS TAB
###########################################################

# ..........................................................
# SPECIFICATIONS FRAME LEFT
# ..........................................................

specifications_tab = tk.Frame(tabs)
tabs.add(specifications_tab, text="Specifications")

specifications_frame_left = tk.Frame(specifications_tab, width=200)
specifications_frame_left.pack(side="left", fill="y")
specifications_frame_left.pack_propagate(False)

tk.Label(specifications_frame_left, text="Heading 1").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_entry_heading_1_text = tk.Entry(specifications_frame_left)
specifications_entry_heading_1_text.pack(fill="x", padx=(padx, padx))

tk.Label(specifications_frame_left, text="Heading 2").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_entry_heading_2_text = tk.Entry(specifications_frame_left)
specifications_entry_heading_2_text.pack(fill="x", padx=(padx, padx))

tk.Label(specifications_frame_left, text="Heading 3").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_entry_heading_3_text = tk.Entry(specifications_frame_left)
specifications_entry_heading_3_text.pack(fill="x", padx=(padx, padx))

tk.Label(specifications_frame_left, text="Heading 4").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_entry_heading_4_text = tk.Entry(specifications_frame_left)
specifications_entry_heading_4_text.pack(fill="x", padx=(padx, padx))

tk.Label(specifications_frame_left, text="Template").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_entry_template_text = tk.Entry(specifications_frame_left)
specifications_entry_template_text.pack(fill="x", padx=(padx, padx))

tk.Button(
    specifications_frame_left,
    text="Insert Specification",
    command=tk_specifications_insert
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    specifications_frame_left,
    text="Update Specification",
    command=tk_specifications_update
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# ..........................................................
# SPECIFICATIONS FRAME CENTER
# ..........................................................

specifications_fields = [
    "_id",
    "_number",
    "_heading_1_text",
    "_heading_2_text",
    "_heading_3_text",
    "_heading_4_text",
    "_template_text",
]

specifications_frame_center = tk.Frame(specifications_tab)
specifications_frame_center.pack(side="left", fill="both", expand=True)

specifications_frame_center_top = tk.Frame(specifications_frame_center)
specifications_frame_center_top.pack(side="top", fill="both", expand=False)
specifications_frame_center_top.configure(height=300)
specifications_frame_center_top.pack_propagate(False)

specifications_tree = ttk.Treeview(
    specifications_frame_center_top,
    columns=specifications_fields,
    show="headings"
)
specifications_tree.pack(fill="both", expand=True)

for col in specifications_fields:
    specifications_tree.heading(col, text=col)
    specifications_tree.column(
        col, 
        stretch=False
    )
specifications_tree.column(
    "_id",
    width=140,
    stretch=False,
)
specifications_tree.column(
    "_number",
    width=140,
    stretch=False,
)
specifications_tree.column(
    "_heading_1_text",
    width=140,
    stretch=False,
)
specifications_tree.column(
    "_heading_2_text",
    width=140,
    stretch=False,
)
specifications_tree.column(
    "_heading_3_text",
    width=140,
    stretch=False,
)
specifications_tree.column(
    "_heading_4_text",
    width=140,
    stretch=False,
)
specifications_tree.column(
    "_template_text",
    width=140,
    stretch=False,
)

# tk_categories_view()
tk_specifications_view()

# categories_tree.bind("<Delete>", tk_categories_delete)
specifications_tree.bind("<Delete>", tk_specifications_delete)

# specifications_tree.bind("<Control-Down>", lambda e: tk_categories_move_record("down"))
specifications_tree.bind("<Control-Up>", lambda e: tk_specifications_move_record("up"))
specifications_tree.bind("<Control-Down>", lambda e: tk_specifications_move_record("down"))

specifications_tree.bind("<<TreeviewSelect>>", tk_specifications_select)

# ..........................................................
# SPECIFICATIONS CENTER BOTTOM
# ..........................................................

specifications_frame_center_bottom = tk.Frame(specifications_frame_center)
specifications_frame_center_bottom = tk.Frame(specifications_frame_center)
specifications_frame_center_bottom.pack(side="top", fill="both", expand=True)

# MODBUS
# ..........................................................

specifications_frame_center_bottom_tabs = ttk.Notebook(specifications_frame_center_bottom)
specifications_frame_center_bottom_tabs.pack(fill="both", expand=True)

specifications_frame_center_bottom_modbus_tab = tk.Frame(specifications_frame_center_bottom_tabs)
specifications_frame_center_bottom_tabs.add(specifications_frame_center_bottom_modbus_tab, text="Modbus")

specifications_frame_modbus = tk.Frame(specifications_frame_center_bottom_modbus_tab)
specifications_frame_modbus.pack(side="left", fill="both", expand=True)

specifications_frame_modbus_tabs = ttk.Notebook(specifications_frame_modbus)
specifications_frame_modbus_tabs.pack(fill="both", expand=True)

specifications_frame_modbus_general_tab = tk.Frame(specifications_frame_modbus_tabs)
specifications_frame_modbus_tabs.add(specifications_frame_modbus_general_tab, text="Modbus General")

specifications_frame_modbus_general = tk.Frame(specifications_frame_modbus_general_tab)
specifications_frame_modbus_general.pack(side="left", fill="both", expand=True)



specifications_frame_modbus_1 = tk.Frame(specifications_frame_modbus_general, width=100)
specifications_frame_modbus_1.pack(side="left", fill="y")
specifications_frame_modbus_1.pack_propagate(False)

tk.Label(specifications_frame_modbus_1, text="Mode").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_entry_mode_text = tk.Entry(specifications_frame_modbus_1)
specifications_modbus_entry_mode_text.pack(fill="x", padx=(padx, padx))
specifications_modbus_entry_mode_text.delete(0, tk.END)
specifications_modbus_entry_mode_text.insert(0, "RTU")

tk.Label(specifications_frame_modbus_1, text="Role").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_entry_role_text = tk.Entry(specifications_frame_modbus_1)
specifications_modbus_entry_role_text.pack(fill="x", padx=(padx, padx))
specifications_modbus_entry_role_text.delete(0, tk.END)
specifications_modbus_entry_role_text.insert(0, "Slave")

tk.Label(specifications_frame_modbus_1, text="Baud rate").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_entry_baud_rate_text = tk.Entry(specifications_frame_modbus_1)
specifications_modbus_entry_baud_rate_text.pack(fill="x", padx=(padx, padx))
specifications_modbus_entry_baud_rate_text.delete(0, tk.END)
specifications_modbus_entry_baud_rate_text.insert(0, 9600)

tk.Label(specifications_frame_modbus_1, text="Device ID").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_entry_device_id_text = tk.Entry(specifications_frame_modbus_1)
specifications_modbus_entry_device_id_text.pack(fill="x", padx=(padx, padx))
specifications_modbus_entry_device_id_text.delete(0, tk.END)
specifications_modbus_entry_device_id_text.insert(0, 1)

tk.Label(specifications_frame_modbus_1, text="Data bits").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_entry_data_bits_text = tk.Entry(specifications_frame_modbus_1)
specifications_modbus_entry_data_bits_text.pack(fill="x", padx=(padx, padx))
specifications_modbus_entry_data_bits_text.delete(0, tk.END)
specifications_modbus_entry_data_bits_text.insert(0, 8)

tk.Label(specifications_frame_modbus_1, text="Parity").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_entry_parity_text = tk.Entry(specifications_frame_modbus_1)
specifications_modbus_entry_parity_text.pack(fill="x", padx=(padx, padx))
specifications_modbus_entry_parity_text.delete(0, tk.END)
specifications_modbus_entry_parity_text.insert(0, 'None')

tk.Label(specifications_frame_modbus_1, text="Stop bits").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_entry_stop_bits_text = tk.Entry(specifications_frame_modbus_1)
specifications_modbus_entry_stop_bits_text.pack(fill="x", padx=(padx, padx))
specifications_modbus_entry_stop_bits_text.delete(0, tk.END)
specifications_modbus_entry_stop_bits_text.insert(0, 1)

specifications_frame_modbus_2 = tk.Frame(specifications_frame_modbus_general, width=200)
specifications_frame_modbus_2.pack(side="left", fill="y")
specifications_frame_modbus_2.pack_propagate(False)

tk.Button(
    specifications_frame_modbus_2,
    text="Set Specifications",
    command=tk_specifications_modbus_set
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    specifications_frame_modbus_2,
    text="Delete Specifications",
    command=tk_specifications_modbus_delete
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# MODBUS - REGISTER MAP
# ..........................................................

specifications_frame_center_bottom_modbus_register_map_tab = tk.Frame(specifications_frame_modbus_tabs)
specifications_frame_modbus_tabs.add(specifications_frame_center_bottom_modbus_register_map_tab, text="Modbus Register Map")

specifications_frame_modbus_register_map = tk.Frame(specifications_frame_center_bottom_modbus_register_map_tab)
specifications_frame_modbus_register_map.pack(side="left", fill="both", expand=True)

specifications_frame_modbus_register_map_tabs = ttk.Notebook(specifications_frame_modbus_register_map)
specifications_frame_modbus_register_map_tabs.pack(fill="both", expand=True)

# MODBUS - REGISTER MAP - RANGE
# ..........................................................

specifications_frame_center_bottom_modbus_register_map_range_tab = tk.Frame(specifications_frame_modbus_register_map_tabs)
specifications_frame_modbus_register_map_tabs.add(specifications_frame_center_bottom_modbus_register_map_range_tab, text="Range")

specifications_frame_modbus_register_map_range = tk.Frame(specifications_frame_center_bottom_modbus_register_map_range_tab)
specifications_frame_modbus_register_map_range.pack(side="left", fill="both", expand=True)

# MODBUS - REGISTER MAP - RANGE - MODIFY
# ..........................................................

specifications_frame_modbus_register_map_range_col_1 = tk.LabelFrame(specifications_frame_modbus_register_map_range, text="Modify", width=240)
specifications_frame_modbus_register_map_range_col_1.pack(side="left", fill="y")
specifications_frame_modbus_register_map_range_col_1.pack_propagate(False)

label_w = 10

specifications_modbus_register_map_range_modify_frame_address_start = tk.Frame(specifications_frame_modbus_register_map_range_col_1)
specifications_modbus_register_map_range_modify_frame_address_start.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_register_map_range_modify_frame_address_start, text="Address Start", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_register_map_range_modify_entry_address_start_text = tk.Entry(specifications_modbus_register_map_range_modify_frame_address_start)
specifications_modbus_write_register_map_range_modify_entry_address_start_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_register_map_range_modify_entry_address_start_text.insert(0, "40001")

specifications_modbus_register_map_range_modify_frame_address_end = tk.Frame(specifications_frame_modbus_register_map_range_col_1)
specifications_modbus_register_map_range_modify_frame_address_end.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_register_map_range_modify_frame_address_end, text="Address End", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_register_map_range_modify_entry_address_end_text = tk.Entry(specifications_modbus_register_map_range_modify_frame_address_end)
specifications_modbus_write_register_map_range_modify_entry_address_end_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_register_map_range_modify_entry_address_end_text.insert(0, "40001")

specifications_modbus_register_map_range_modify_frame_category = tk.Frame(specifications_frame_modbus_register_map_range_col_1)
specifications_modbus_register_map_range_modify_frame_category.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_register_map_range_modify_frame_category, text="Category", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_register_map_range_modify_entry_category_text = tk.Entry(specifications_modbus_register_map_range_modify_frame_category)
specifications_modbus_write_register_map_range_modify_entry_category_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_register_map_range_modify_entry_category_text.insert(0, "Device Status")

tk.Button(
    specifications_frame_modbus_register_map_range_col_1,
    text="Insert Record",
    command=tk_specifications_modbus_register_map_range_insert
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    specifications_frame_modbus_register_map_range_col_1,
    text="Update Record",
    command=tk_specifications_modbus_register_map_range_update
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# MODBUS - REGISTER MAP - RANGE - TREE
# ..........................................................

specifications_frame_modbus_register_map_range_col_2 = tk.LabelFrame(specifications_frame_modbus_register_map_range, text="Tree", width=240)
specifications_frame_modbus_register_map_range_col_2.pack(side="left", fill="both", expand=True)
specifications_frame_modbus_register_map_range_col_2.pack_propagate(False)

specifications_modbus_register_map_range_fields = [
    "_id",
    "specification_id",
    "_address_start",
    "_address_end",
    "_category",
]

specifications_modbus_register_map_range_tree = ttk.Treeview(
    specifications_frame_modbus_register_map_range_col_2,
    columns=specifications_modbus_register_map_range_fields,
    show="headings"
)
specifications_modbus_register_map_range_tree.pack(fill="both", expand=True)

for col in specifications_modbus_register_map_range_fields:
    specifications_modbus_register_map_range_tree.heading(col, text=col)
    specifications_modbus_register_map_range_tree.column(
        col, 
        stretch=False
    )
specifications_modbus_register_map_range_tree.column(
    "_id",
    width=120,
    stretch=False,
)
specifications_modbus_register_map_range_tree.column(
    "specification_id",
    width=120,
    stretch=False,
)
specifications_modbus_register_map_range_tree.column(
    "_address_start",
    width=120,
    stretch=False,
)
specifications_modbus_register_map_range_tree.column(
    "_address_end",
    width=120,
    stretch=False,
)
specifications_modbus_register_map_range_tree.column(
    "_category",
    width=120,
    stretch=False,
)

tk_specifications_modbus_register_map_range_view()

specifications_modbus_register_map_range_tree.bind("<Delete>", tk_specifications_modbus_register_map_range_delete)

specifications_modbus_register_map_range_tree.bind("<Control-Up>", lambda e: tk_specifications_modbus_register_map_range_move_record("up"))
specifications_modbus_register_map_range_tree.bind("<Control-Down>", lambda e: tk_specifications_modbus_register_map_range_move_record("down"))


# MODBUS - REGISTER MAP - VALUE
# ..........................................................

specifications_frame_center_bottom_modbus_register_map_value_tab = tk.Frame(specifications_frame_modbus_register_map_tabs)
specifications_frame_modbus_register_map_tabs.add(specifications_frame_center_bottom_modbus_register_map_value_tab, text="Value")

specifications_frame_modbus_register_map = tk.Frame(specifications_frame_center_bottom_modbus_register_map_value_tab)
specifications_frame_modbus_register_map.pack(side="left", fill="both", expand=True)

# MODBUS - REGISTER MAP - VALUE - MODIFY
# ..........................................................

specifications_frame_modbus_register_map_1 = tk.LabelFrame(specifications_frame_modbus_register_map, text="Modify", width=240)
specifications_frame_modbus_register_map_1.pack(side="left", fill="y")
specifications_frame_modbus_register_map_1.pack_propagate(False)

label_w = 10

specifications_modbus_register_map_modify_frame_address = tk.Frame(specifications_frame_modbus_register_map_1)
specifications_modbus_register_map_modify_frame_address.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_register_map_modify_frame_address, text="Address", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_register_map_modify_entry_address_text = tk.Entry(specifications_modbus_register_map_modify_frame_address)
specifications_modbus_write_register_map_modify_entry_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_register_map_modify_entry_address_text.insert(0, "40001")

specifications_modbus_register_map_modify_frame_parameter = tk.Frame(specifications_frame_modbus_register_map_1)
specifications_modbus_register_map_modify_frame_parameter.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_register_map_modify_frame_parameter, text="Parameter", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_register_map_modify_entry_parameter_text = tk.Entry(specifications_modbus_register_map_modify_frame_parameter)
specifications_modbus_write_register_map_modify_entry_parameter_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_register_map_modify_entry_parameter_text.insert(0, "Device Status")


tk.Button(
    specifications_frame_modbus_register_map_1,
    text="Insert Record",
    command=tk_specifications_modbus_register_map_insert
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    specifications_frame_modbus_register_map_1,
    text="Update Record",
    command=tk_specifications_modbus_register_map_update
).pack(fill="x", padx=(padx, padx), pady=(10, 0))


specifications_frame_modbus_register_map_2 = tk.LabelFrame(specifications_frame_modbus_register_map, text="Tree", width=240)
specifications_frame_modbus_register_map_2.pack(side="left", fill="both", expand=True)
specifications_frame_modbus_register_map_2.pack_propagate(False)

specifications_modbus_register_map_fields = [
    "specification_id",
    "_id",
    "_address",
    "_parameter",
]

specifications_modbus_register_map_tree = ttk.Treeview(
    specifications_frame_modbus_register_map_2,
    columns=specifications_modbus_register_map_fields,
    show="headings"
)
specifications_modbus_register_map_tree.pack(fill="both", expand=True)

for col in specifications_modbus_register_map_fields:
    specifications_modbus_register_map_tree.heading(col, text=col)
    specifications_modbus_register_map_tree.column(
        col, 
        stretch=False
    )
specifications_modbus_register_map_tree.column(
    "_id",
    width=120,
    stretch=False,
)
specifications_modbus_register_map_tree.column(
    "specification_id",
    width=120,
    stretch=False,
)
specifications_modbus_register_map_tree.column(
    "_address",
    width=120,
    stretch=False,
)
specifications_modbus_register_map_tree.column(
    "_parameter",
    width=120,
    stretch=False,
)

tk_specifications_modbus_register_map_view()

specifications_modbus_register_map_tree.bind("<Delete>", tk_specifications_modbus_register_map_delete)
# specifications_tree.bind("<Delete>", tk_specifications_delete)

specifications_modbus_register_map_tree.bind("<Control-Up>", lambda e: tk_specifications_modbus_register_map_move_record("up"))
specifications_modbus_register_map_tree.bind("<Control-Down>", lambda e: tk_specifications_modbus_register_map_move_record("down"))


# MODBUS - FUNCTION
# ..........................................................

specifications_frame_center_bottom_modbus_function_tab = tk.Frame(specifications_frame_modbus_tabs)
specifications_frame_modbus_tabs.add(specifications_frame_center_bottom_modbus_function_tab, text="Modbus Function")

specifications_frame_modbus_function = tk.Frame(specifications_frame_center_bottom_modbus_function_tab)
specifications_frame_modbus_function.pack(side="left", fill="both", expand=True)

specifications_frame_modbus_function_tabs = ttk.Notebook(specifications_frame_modbus_function)
specifications_frame_modbus_function_tabs.pack(fill="both", expand=True)

# MODBUS - FUNCTION - FC01
# ..........................................................

specifications_frame_center_bottom_modbus_function_fc01_tab = tk.Frame(specifications_frame_modbus_function_tabs)
specifications_frame_modbus_function_tabs.add(specifications_frame_center_bottom_modbus_function_fc01_tab, text="FC01")

specifications_frame_modbus_function_fc01 = tk.Frame(specifications_frame_center_bottom_modbus_function_fc01_tab)
specifications_frame_modbus_function_fc01.pack(side="left", fill="both", expand=True)


# MODBUS - FUNCTION - FC01 - DESCRIPTION
# ..........................................................

frame_width = 220

specifications_frame_modbus_function_fc01_col_1 = tk.LabelFrame(specifications_frame_modbus_function_fc01, text="Description", width=frame_width)
specifications_frame_modbus_function_fc01_col_1.pack(side="left", fill="y")
specifications_frame_modbus_function_fc01_col_1.pack_propagate(False)

label_w = frame_width - padx - padx - padx

tk.Label(
    specifications_frame_modbus_function_fc01_col_1,
    text="01 (0x01) Read Coils",
    width=label_w,
    wraplength=label_w,
    anchor="nw",
).pack(side="top", padx=(padx, padx), pady=(10, 0))

tk.Label(
    specifications_frame_modbus_function_fc01_col_1,
    text='''
This function code is used to read from 1 to 2000 contiguous status of coils in a remote
device. The Request PDU specifies the starting address, i.e. the address of the first coil
specified, and the number of coils. In the PDU Coils are addressed starting at zero. Therefore
coils numbered 1-16 are addressed as 0-15.'''.replace('\n', ' '),
    width=label_w,
    wraplength=label_w,
    anchor="nw",
    justify="left",
).pack(side="top", padx=(padx, padx), pady=(10, 0))


# MODBUS - FUNCTION - FC01 - REQUEST
# ..........................................................

specifications_frame_modbus_function_fc01_col_2 = tk.LabelFrame(specifications_frame_modbus_function_fc01, text="Request", width=frame_width)
specifications_frame_modbus_function_fc01_col_2.pack(side="left", fill="y")
specifications_frame_modbus_function_fc01_col_2.pack_propagate(False)

tk.Label(specifications_frame_modbus_function_fc01_col_2, text="Prose").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_function_fc01_request_text_intro_text = tk.Text(specifications_frame_modbus_function_fc01_col_2, wrap="word", height=5)
specifications_modbus_function_fc01_request_text_intro_text.pack(fill="x", padx=(padx, padx))

label_w = 18

# specifications_modbus_function_fc01_request_frame_slave_address = tk.Frame(specifications_frame_modbus_function_fc01_col_2)
# specifications_modbus_function_fc01_request_frame_slave_address.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_function_fc01_request_frame_slave_address, text="Slave Address", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_function_fc01_request_entry_slave_address_text = tk.Entry(specifications_modbus_function_fc01_request_frame_slave_address)
# specifications_modbus_function_fc01_request_entry_slave_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_function_fc01_request_entry_slave_address_text.insert(0, "01")

specifications_modbus_function_fc01_request_frame_starting_address = tk.Frame(specifications_frame_modbus_function_fc01_col_2)
specifications_modbus_function_fc01_request_frame_starting_address.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_function_fc01_request_frame_starting_address, text="Starting Address", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc01_request_entry_starting_address_text = tk.Entry(specifications_modbus_function_fc01_request_frame_starting_address)
specifications_modbus_function_fc01_request_entry_starting_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc01_request_entry_starting_address_text.insert(0, "0")

specifications_modbus_function_fc01_request_frame_quantity_of_coils = tk.Frame(specifications_frame_modbus_function_fc01_col_2)
specifications_modbus_function_fc01_request_frame_quantity_of_coils.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_function_fc01_request_frame_quantity_of_coils, text="Quantity of coils", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc01_request_entry_quantity_of_coils_text = tk.Entry(specifications_modbus_function_fc01_request_frame_quantity_of_coils)
specifications_modbus_function_fc01_request_entry_quantity_of_coils_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc01_request_entry_quantity_of_coils_text.insert(0, "1")

# MODBUS - FUNCTION - FC01 - RESPONSE
# ..........................................................

specifications_frame_modbus_function_fc01_col_3 = tk.LabelFrame(specifications_frame_modbus_function_fc01, text="Response", width=frame_width)
specifications_frame_modbus_function_fc01_col_3.pack(side="left", fill="y")
specifications_frame_modbus_function_fc01_col_3.pack_propagate(False)

tk.Label(specifications_frame_modbus_function_fc01_col_3, text="Prose").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_function_fc01_response_text_intro_text = tk.Text(specifications_frame_modbus_function_fc01_col_3, wrap="word", height=5)
specifications_modbus_function_fc01_response_text_intro_text.pack(fill="x", padx=(padx, padx))

specifications_modbus_function_fc01_response_frame_byte_count = tk.Frame(specifications_frame_modbus_function_fc01_col_3)
specifications_modbus_function_fc01_response_frame_byte_count.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_function_fc01_response_frame_byte_count, text="Byte count", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc01_response_entry_byte_count_text = tk.Entry(specifications_modbus_function_fc01_response_frame_byte_count)
specifications_modbus_function_fc01_response_entry_byte_count_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc01_response_entry_byte_count_text.insert(0, "1")

specifications_modbus_function_fc01_response_frame_coil_status = tk.Frame(specifications_frame_modbus_function_fc01_col_3)
specifications_modbus_function_fc01_response_frame_coil_status.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_function_fc01_response_frame_coil_status, text="Coil status", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc01_response_entry_coil_status_text = tk.Entry(specifications_modbus_function_fc01_response_frame_coil_status)
specifications_modbus_function_fc01_response_entry_coil_status_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc01_response_entry_coil_status_text.insert(0, "1")


# MODBUS - FUNCTION - FC01 - ERROR (TODO: autogenerate?)
# ..........................................................

# specifications_frame_modbus_function_fc01_col_4 = tk.LabelFrame(specifications_frame_modbus_function_fc01, text="Error", width=frame_width)
# specifications_frame_modbus_function_fc01_col_4.pack(side="left", fill="y")
# specifications_frame_modbus_function_fc01_col_4.pack_propagate(False)

# specifications_modbus_function_fc01_request_frame_byte_count = tk.Frame(specifications_frame_modbus_function_fc01_col_4)
# specifications_modbus_function_fc01_request_frame_byte_count.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_function_fc01_request_frame_byte_count, text="Byte count", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_function_fc01_request_entry_byte_count_text = tk.Entry(specifications_modbus_function_fc01_request_frame_byte_count)
# specifications_modbus_function_fc01_request_entry_byte_count_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_function_fc01_request_entry_byte_count_text.insert(0, "0")

# specifications_modbus_function_fc01_request_frame_coil_status = tk.Frame(specifications_frame_modbus_function_fc01_col_4)
# specifications_modbus_function_fc01_request_frame_coil_status.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_function_fc01_request_frame_coil_status, text="Coil status", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_function_fc01_request_entry_coil_status_text = tk.Entry(specifications_modbus_function_fc01_request_frame_coil_status)
# specifications_modbus_function_fc01_request_entry_coil_status_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_function_fc01_request_entry_coil_status_text.insert(0, "1")



# MODBUS - FUNCTION - FC01 - ACTIONS
# ..........................................................

specifications_frame_modbus_function_fc01_col_5 = tk.LabelFrame(specifications_frame_modbus_function_fc01, text="Actions", width=frame_width)
specifications_frame_modbus_function_fc01_col_5.pack(side="left", fill="y")
specifications_frame_modbus_function_fc01_col_5.pack_propagate(False)

tk.Button(
    specifications_frame_modbus_function_fc01_col_5,
    text="Set",
    command=tk_specifications_modbus_function_fc01_set
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    specifications_frame_modbus_function_fc01_col_5,
    text="Delete",
    command=tk_specifications_modbus_write_delete
).pack(fill="x", padx=(padx, padx), pady=(10, 0))



# MODBUS - FUNCTION - FC05
# ..........................................................

specifications_frame_center_bottom_modbus_function_fc05_tab = tk.Frame(specifications_frame_modbus_function_tabs)
specifications_frame_modbus_function_tabs.add(specifications_frame_center_bottom_modbus_function_fc05_tab, text="FC05")

specifications_frame_modbus_function_fc05 = tk.Frame(specifications_frame_center_bottom_modbus_function_fc05_tab)
specifications_frame_modbus_function_fc05.pack(side="left", fill="both", expand=True)


# MODBUS - FUNCTION - FC05 - DESCRIPTION
# ..........................................................

frame_width = 220

specifications_frame_modbus_function_fc05_col_1 = tk.LabelFrame(specifications_frame_modbus_function_fc05, text="Description", width=frame_width)
specifications_frame_modbus_function_fc05_col_1.pack(side="left", fill="y")
specifications_frame_modbus_function_fc05_col_1.pack_propagate(False)

label_w = frame_width - padx - padx - padx

tk.Label(
    specifications_frame_modbus_function_fc05_col_1,
    text="05 (0x05) Read Coils",
    width=label_w,
    wraplength=label_w,
    anchor="nw",
).pack(side="top", padx=(padx, padx), pady=(10, 0))

tk.Label(
    specifications_frame_modbus_function_fc05_col_1,
    text='''
This function code is used to write a single output to either ON or OFF in a remote device.
The requested ON/OFF state is specified by a constant in the request data field. A value of FF
00 hex requests the output to be ON. A value of 00 00 requests it to be OFF. All other values
are illegal and will not affect the output.
The Request PDU specifies the address of the coil to be forced. Coils are addressed starting
at zero. Therefore coil numbered 1 is addressed as 0. The requested ON/OFF state is
specified by a constant in the Coil Value field. A value of 0XFF00 requests the coil to be ON.
A value of 0X0000 requests the coil to be off. All other values are illegal and will not affect the
coil.'''.replace('\n', ' '),
    width=label_w,
    wraplength=label_w,
    anchor="nw",
    justify="left",
).pack(side="top", padx=(padx, padx), pady=(10, 0))


# MODBUS - FUNCTION - FC05 - REQUEST
# ..........................................................

specifications_frame_modbus_function_fc05_col_2 = tk.LabelFrame(specifications_frame_modbus_function_fc05, text="Request", width=frame_width)
specifications_frame_modbus_function_fc05_col_2.pack(side="left", fill="y")
specifications_frame_modbus_function_fc05_col_2.pack_propagate(False)

tk.Label(specifications_frame_modbus_function_fc05_col_2, text="Prose").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_function_fc05_request_text_intro_text = tk.Text(specifications_frame_modbus_function_fc05_col_2, wrap="word", height=5)
specifications_modbus_function_fc05_request_text_intro_text.pack(fill="x", padx=(padx, padx))

label_w = 18

specifications_modbus_function_fc05_request_frame_output_address = tk.Frame(specifications_frame_modbus_function_fc05_col_2)
specifications_modbus_function_fc05_request_frame_output_address.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_function_fc05_request_frame_output_address, text="Output Address", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc05_request_entry_output_address_text = tk.Entry(specifications_modbus_function_fc05_request_frame_output_address)
specifications_modbus_function_fc05_request_entry_output_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc05_request_entry_output_address_text.insert(0, "1")

specifications_modbus_function_fc05_request_frame_output_value = tk.Frame(specifications_frame_modbus_function_fc05_col_2)
specifications_modbus_function_fc05_request_frame_output_value.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_function_fc05_request_frame_output_value, text="Output Value", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc05_request_entry_output_value_text = tk.Entry(specifications_modbus_function_fc05_request_frame_output_value)
specifications_modbus_function_fc05_request_entry_output_value_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc05_request_entry_output_value_text.insert(0, "1")


# MODBUS - FUNCTION - FC05 - RESPONSE
# ..........................................................

specifications_frame_modbus_function_fc05_col_3 = tk.LabelFrame(specifications_frame_modbus_function_fc05, text="Response", width=frame_width)
specifications_frame_modbus_function_fc05_col_3.pack(side="left", fill="y")
specifications_frame_modbus_function_fc05_col_3.pack_propagate(False)

# jump
tk.Label(specifications_frame_modbus_function_fc05_col_3, text="Prose").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_function_fc05_response_text_intro_text = tk.Text(specifications_frame_modbus_function_fc05_col_3, wrap="word", height=5)
specifications_modbus_function_fc05_response_text_intro_text.pack(fill="x", padx=(padx, padx))

specifications_modbus_function_fc05_response_frame_output_address = tk.Frame(specifications_frame_modbus_function_fc05_col_3)
specifications_modbus_function_fc05_response_frame_output_address.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_function_fc05_response_frame_output_address, text="Output Address", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc05_response_entry_output_address_text = tk.Entry(specifications_modbus_function_fc05_response_frame_output_address)
specifications_modbus_function_fc05_response_entry_output_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc05_response_entry_output_address_text.insert(0, "1")

specifications_modbus_function_fc05_response_frame_output_value = tk.Frame(specifications_frame_modbus_function_fc05_col_3)
specifications_modbus_function_fc05_response_frame_output_value.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_function_fc05_response_frame_output_value, text="Output Value", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc05_response_entry_output_value_text = tk.Entry(specifications_modbus_function_fc05_response_frame_output_value)
specifications_modbus_function_fc05_response_entry_output_value_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_function_fc05_response_entry_output_value_text.insert(0, "X")

# MODBUS - FUNCTION - FC05 - ACTIONS
# ..........................................................

specifications_frame_modbus_function_fc05_col_5 = tk.LabelFrame(specifications_frame_modbus_function_fc05, text="Actions", width=frame_width)
specifications_frame_modbus_function_fc05_col_5.pack(side="left", fill="y")
specifications_frame_modbus_function_fc05_col_5.pack_propagate(False)

tk.Button(
    specifications_frame_modbus_function_fc05_col_5,
    text="Set",
    command=tk_specifications_modbus_function_fc05_set
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# tk.Button(
#     specifications_frame_modbus_function_fc05_col_5,
#     text="Delete",
#     command=tk_specifications_modbus_write_delete
# ).pack(fill="x", padx=(padx, padx), pady=(10, 0))



# MODBUS WRITE
# ..........................................................

specifications_frame_center_bottom_modbus_write_tab = tk.Frame(specifications_frame_modbus_tabs)
specifications_frame_modbus_tabs.add(specifications_frame_center_bottom_modbus_write_tab, text="Modbus Write")

specifications_frame_modbus_write = tk.Frame(specifications_frame_center_bottom_modbus_write_tab)
specifications_frame_modbus_write.pack(side="left", fill="both", expand=True)

# MODBUS WRITE REQUEST
# ..........................................................

specifications_frame_modbus_write_1 = tk.LabelFrame(specifications_frame_modbus_write, text="Request", width=240)
specifications_frame_modbus_write_1.pack(side="left", fill="y")
specifications_frame_modbus_write_1.pack_propagate(False)

tk.Label(specifications_frame_modbus_write_1, text="Intro").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_write_request_text_intro_text = tk.Text(specifications_frame_modbus_write_1, wrap="word", height=5)
specifications_modbus_write_request_text_intro_text.pack(fill="x", padx=(padx, padx))

label_w = 20

specifications_modbus_write_request_frame_slave_address = tk.Frame(specifications_frame_modbus_write_1)
specifications_modbus_write_request_frame_slave_address.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_request_frame_slave_address, text="Slave Address", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_slave_address_text = tk.Entry(specifications_modbus_write_request_frame_slave_address)
specifications_modbus_write_request_entry_slave_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_slave_address_text.insert(0, "01")

specifications_modbus_write_request_frame_function_code = tk.Frame(specifications_frame_modbus_write_1)
specifications_modbus_write_request_frame_function_code.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_request_frame_function_code, text="Function Code", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_function_code_text = tk.Entry(specifications_modbus_write_request_frame_function_code)
specifications_modbus_write_request_entry_function_code_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_function_code_text.insert(0, "05")

specifications_modbus_write_request_frame_coil_address_hb = tk.Frame(specifications_frame_modbus_write_1)
specifications_modbus_write_request_frame_coil_address_hb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_request_frame_coil_address_hb, text="Coil Address - High Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_coil_address_hb_text = tk.Entry(specifications_modbus_write_request_frame_coil_address_hb)
specifications_modbus_write_request_entry_coil_address_hb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_coil_address_hb_text.insert(0, "00")

specifications_modbus_write_request_frame_coil_address_lb = tk.Frame(specifications_frame_modbus_write_1)
specifications_modbus_write_request_frame_coil_address_lb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_request_frame_coil_address_lb, text="Coil Address - Low Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_coil_address_lb_text = tk.Entry(specifications_modbus_write_request_frame_coil_address_lb)
specifications_modbus_write_request_entry_coil_address_lb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_coil_address_lb_text.insert(0, "00")

specifications_modbus_write_request_frame_coil_value_hb = tk.Frame(specifications_frame_modbus_write_1)
specifications_modbus_write_request_frame_coil_value_hb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_request_frame_coil_value_hb, text="Coil Value - High Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_coil_value_hb_text = tk.Entry(specifications_modbus_write_request_frame_coil_value_hb)
specifications_modbus_write_request_entry_coil_value_hb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_coil_value_hb_text.insert(0, "FF")

specifications_modbus_write_request_frame_coil_value_lb = tk.Frame(specifications_frame_modbus_write_1)
specifications_modbus_write_request_frame_coil_value_lb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_request_frame_coil_value_lb, text="Coil Value - Low Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_coil_value_lb_text = tk.Entry(specifications_modbus_write_request_frame_coil_value_lb)
specifications_modbus_write_request_entry_coil_value_lb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_request_entry_coil_value_lb_text.insert(0, "00")

# MODBUS WRITE RESPONSE
# ..........................................................

specifications_frame_modbus_write_2 = tk.LabelFrame(specifications_frame_modbus_write, text="Response Successful", width=240)
specifications_frame_modbus_write_2.pack(side="left", fill="y")
specifications_frame_modbus_write_2.pack_propagate(False)

tk.Label(specifications_frame_modbus_write_2, text="Intro").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_write_response_text_intro_text = tk.Text(specifications_frame_modbus_write_2, wrap="word", height=5)
specifications_modbus_write_response_text_intro_text.pack(fill="x", padx=(padx, padx))

label_w = 20

specifications_modbus_write_response_frame_slave_address = tk.Frame(specifications_frame_modbus_write_2)
specifications_modbus_write_response_frame_slave_address.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_response_frame_slave_address, text="Slave Address", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_slave_address_text = tk.Entry(specifications_modbus_write_response_frame_slave_address)
specifications_modbus_write_response_entry_slave_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_slave_address_text.insert(0, "01")

specifications_modbus_write_response_frame_function_code = tk.Frame(specifications_frame_modbus_write_2)
specifications_modbus_write_response_frame_function_code.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_response_frame_function_code, text="Function Code", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_function_code_text = tk.Entry(specifications_modbus_write_response_frame_function_code)
specifications_modbus_write_response_entry_function_code_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_function_code_text.insert(0, "05")

specifications_modbus_write_response_frame_coil_address_hb = tk.Frame(specifications_frame_modbus_write_2)
specifications_modbus_write_response_frame_coil_address_hb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_response_frame_coil_address_hb, text="Coil Address - High Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_coil_address_hb_text = tk.Entry(specifications_modbus_write_response_frame_coil_address_hb)
specifications_modbus_write_response_entry_coil_address_hb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_coil_address_hb_text.insert(0, "00")

specifications_modbus_write_response_frame_coil_address_lb = tk.Frame(specifications_frame_modbus_write_2)
specifications_modbus_write_response_frame_coil_address_lb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_response_frame_coil_address_lb, text="Coil Address - Low Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_coil_address_lb_text = tk.Entry(specifications_modbus_write_response_frame_coil_address_lb)
specifications_modbus_write_response_entry_coil_address_lb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_coil_address_lb_text.insert(0, "00")

specifications_modbus_write_response_frame_coil_value_hb = tk.Frame(specifications_frame_modbus_write_2)
specifications_modbus_write_response_frame_coil_value_hb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_response_frame_coil_value_hb, text="Coil Value - High Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_coil_value_hb_text = tk.Entry(specifications_modbus_write_response_frame_coil_value_hb)
specifications_modbus_write_response_entry_coil_value_hb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_coil_value_hb_text.insert(0, "FF")

specifications_modbus_write_response_frame_coil_value_lb = tk.Frame(specifications_frame_modbus_write_2)
specifications_modbus_write_response_frame_coil_value_lb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_write_response_frame_coil_value_lb, text="Coil Value - Low Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_coil_value_lb_text = tk.Entry(specifications_modbus_write_response_frame_coil_value_lb)
specifications_modbus_write_response_entry_coil_value_lb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_write_response_entry_coil_value_lb_text.insert(0, "00")


# tk.Label(specifications_frame_modbus_write_2, text="Module ID").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_write_entry_module_id_text = tk.Entry(specifications_frame_modbus_write_2)
# specifications_modbus_write_entry_module_id_text.pack(fill="x", padx=(padx, padx))
# specifications_modbus_write_entry_module_id_text.delete(0, tk.END)
# specifications_modbus_write_entry_module_id_text.insert(0, "0x01")

# tk.Label(specifications_frame_modbus_write_2, text="Function Code").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_write_entry_function_code_text = tk.Entry(specifications_frame_modbus_write_2)
# specifications_modbus_write_entry_function_code_text.pack(fill="x", padx=(padx, padx))
# specifications_modbus_write_entry_function_code_text.delete(0, tk.END)
# specifications_modbus_write_entry_function_code_text.insert(0, "0x05")

# tk.Label(specifications_frame_modbus_write_2, text="Register Address").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_write_entry_register_address_text = tk.Entry(specifications_frame_modbus_write_2)
# specifications_modbus_write_entry_register_address_text.pack(fill="x", padx=(padx, padx))
# specifications_modbus_write_entry_register_address_text.delete(0, tk.END)
# specifications_modbus_write_entry_register_address_text.insert(0, "0x00 0x00")

# tk.Label(specifications_frame_modbus_write_2, text="Action").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_write_entry_action_text = tk.Entry(specifications_frame_modbus_write_2)
# specifications_modbus_write_entry_action_text.pack(fill="x", padx=(padx, padx))
# specifications_modbus_write_entry_action_text.delete(0, tk.END)
# specifications_modbus_write_entry_action_text.insert(0, "0xFF 0x00")

# tk.Label(specifications_frame_modbus_write_2, text="CRC16").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_write_entry_crc16_text = tk.Entry(specifications_frame_modbus_write_2)
# specifications_modbus_write_entry_crc16_text.pack(fill="x", padx=(padx, padx))
# specifications_modbus_write_entry_crc16_text.delete(0, tk.END)
# specifications_modbus_write_entry_crc16_text.insert(0, "0xXX 0xXX")



# MODBUS WRITE RESPONSE (EXCEPTION)
# ..........................................................

# specifications_frame_modbus_write_2 = tk.LabelFrame(specifications_frame_modbus_write, text="Response Exception", width=240)
# specifications_frame_modbus_write_2.pack(side="left", fill="y")
# specifications_frame_modbus_write_2.pack_propagate(False)

# label_w = 20

# specifications_modbus_write_response_exception_frame_slave_address = tk.Frame(specifications_frame_modbus_write_2)
# specifications_modbus_write_response_exception_frame_slave_address.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_write_response_exception_frame_slave_address, text="Slave Address", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_write_response_exception_entry_slave_address_text = tk.Entry(specifications_modbus_write_response_exception_frame_slave_address)
# specifications_modbus_write_response_exception_entry_slave_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_write_response_exception_entry_slave_address_text.insert(0, "01")

# specifications_modbus_write_response_exception_frame_function_code = tk.Frame(specifications_frame_modbus_write_2)
# specifications_modbus_write_response_exception_frame_function_code.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_write_response_exception_frame_function_code, text="Function Code", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_write_response_exception_entry_function_code_text = tk.Entry(specifications_modbus_write_response_exception_frame_function_code)
# specifications_modbus_write_response_exception_entry_function_code_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_write_response_exception_entry_function_code_text.insert(0, "85")

# specifications_modbus_write_response_exception_frame_exception_code = tk.Frame(specifications_frame_modbus_write_2)
# specifications_modbus_write_response_exception_frame_exception_code.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_write_response_exception_frame_exception_code, text="Exception Code", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_write_response_exception_entry_exception_code_text = tk.Entry(specifications_modbus_write_response_exception_frame_exception_code)
# specifications_modbus_write_response_exception_entry_exception_code_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_write_response_exception_entry_exception_code_text.insert(0, "02")

# ..........................................................

specifications_frame_modbus_write_3 = tk.Frame(specifications_frame_modbus_write, width=200)
specifications_frame_modbus_write_3.pack(side="left", fill="y")
specifications_frame_modbus_write_3.pack_propagate(False)

tk.Button(
    specifications_frame_modbus_write_3,
    text="Set Specifications",
    command=tk_specifications_modbus_write_set
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    specifications_frame_modbus_write_3,
    text="Delete Specifications",
    command=tk_specifications_modbus_write_delete
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# MODBUS READ
# ..........................................................

specifications_frame_center_bottom_modbus_read_tab = tk.Frame(specifications_frame_modbus_tabs)
specifications_frame_modbus_tabs.add(specifications_frame_center_bottom_modbus_read_tab, text="Modbus Read")

specifications_frame_modbus_read = tk.Frame(specifications_frame_center_bottom_modbus_read_tab)
specifications_frame_modbus_read.pack(side="left", fill="both", expand=True)

# specifications_frame_modbus_read_1 = tk.Frame(specifications_frame_modbus_read, width=200)
# specifications_frame_modbus_read_1.pack(side="left", fill="y")
# specifications_frame_modbus_read_1.pack_propagate(False)

# tk.Label(specifications_frame_modbus_read_1, text="Intro").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_read_text_intro_text = tk.Text(specifications_frame_modbus_read_1, wrap="word", height=5)
# specifications_modbus_read_text_intro_text.pack(fill="x", padx=(padx, padx))
# # specifications_text_specification_text.config(state="disabled", bg=bg, fg=fg)

# MODBUS READ REQUEST
# ..........................................................

specifications_frame_modbus_read_1 = tk.LabelFrame(specifications_frame_modbus_read, text="Request", width=280)
specifications_frame_modbus_read_1.pack(side="left", fill="y")
specifications_frame_modbus_read_1.pack_propagate(False)

tk.Label(specifications_frame_modbus_read_1, text="Intro").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_read_request_text_intro_text = tk.Text(specifications_frame_modbus_read_1, wrap="word", height=5)
specifications_modbus_read_request_text_intro_text.pack(fill="x", padx=(padx, padx))

label_w = 25

specifications_modbus_read_request_frame_slave_address = tk.Frame(specifications_frame_modbus_read_1)
specifications_modbus_read_request_frame_slave_address.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_request_frame_slave_address, text="Slave Address", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_slave_address_text = tk.Entry(specifications_modbus_read_request_frame_slave_address)
specifications_modbus_read_request_entry_slave_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_slave_address_text.insert(0, "01")

specifications_modbus_read_request_frame_function_code = tk.Frame(specifications_frame_modbus_read_1)
specifications_modbus_read_request_frame_function_code.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_request_frame_function_code, text="Function Code", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_function_code_text = tk.Entry(specifications_modbus_read_request_frame_function_code)
specifications_modbus_read_request_entry_function_code_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_function_code_text.insert(0, "04")

specifications_modbus_read_request_frame_starting_address_hb = tk.Frame(specifications_frame_modbus_read_1)
specifications_modbus_read_request_frame_starting_address_hb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_request_frame_starting_address_hb, text="Starting Address - High Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_starting_address_hb_text = tk.Entry(specifications_modbus_read_request_frame_starting_address_hb)
specifications_modbus_read_request_entry_starting_address_hb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_starting_address_hb_text.insert(0, "00")

specifications_modbus_read_request_frame_starting_address_lb = tk.Frame(specifications_frame_modbus_read_1)
specifications_modbus_read_request_frame_starting_address_lb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_request_frame_starting_address_lb, text="Starting Address - Low Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_starting_address_lb_text = tk.Entry(specifications_modbus_read_request_frame_starting_address_lb)
specifications_modbus_read_request_entry_starting_address_lb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_starting_address_lb_text.insert(0, "00")

specifications_modbus_read_request_frame_quantity_of_registers_hb = tk.Frame(specifications_frame_modbus_read_1)
specifications_modbus_read_request_frame_quantity_of_registers_hb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_request_frame_quantity_of_registers_hb, text="Quantity of Registers - High Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_quantity_of_registers_hb_text = tk.Entry(specifications_modbus_read_request_frame_quantity_of_registers_hb)
specifications_modbus_read_request_entry_quantity_of_registers_hb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_quantity_of_registers_hb_text.insert(0, "00")

specifications_modbus_read_request_frame_quantity_of_registers_lb = tk.Frame(specifications_frame_modbus_read_1)
specifications_modbus_read_request_frame_quantity_of_registers_lb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_request_frame_quantity_of_registers_lb, text="Quantity of Registers - Low Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_quantity_of_registers_lb_text = tk.Entry(specifications_modbus_read_request_frame_quantity_of_registers_lb)
specifications_modbus_read_request_entry_quantity_of_registers_lb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_request_entry_quantity_of_registers_lb_text.insert(0, "01")


# specifications_frame_modbus_read_2 = tk.LabelFrame(specifications_frame_modbus_read, text="Request", width=400)
# specifications_frame_modbus_read_2.pack(side="left", fill="y")
# specifications_frame_modbus_read_2.pack_propagate(False)

# label_w = 20

# specifications_modbus_read_request_frame_slave_address = tk.Frame(specifications_frame_modbus_read_2)
# specifications_modbus_read_request_frame_slave_address.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_read_request_frame_slave_address, text="Slave Address", width=label_w,).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_slave_address_text = tk.Entry(specifications_modbus_read_request_frame_slave_address)
# specifications_modbus_read_request_entry_slave_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_slave_address_text.insert(0, "01")

# specifications_modbus_read_request_frame_function_code = tk.Frame(specifications_frame_modbus_read_2)
# specifications_modbus_read_request_frame_function_code.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_read_request_frame_function_code, text="Function Code", width=label_w,).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_function_code_text = tk.Entry(specifications_modbus_read_request_frame_function_code)
# specifications_modbus_read_request_entry_function_code_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_function_code_text.insert(0, "05")

# specifications_modbus_read_request_frame_coil_address_hb = tk.Frame(specifications_frame_modbus_read_2)
# specifications_modbus_read_request_frame_coil_address_hb.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_read_request_frame_coil_address_hb, text="Coil Address - High Byte", width=label_w,).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_coil_address_hb_text = tk.Entry(specifications_modbus_read_request_frame_coil_address_hb)
# specifications_modbus_read_request_entry_coil_address_hb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_coil_address_hb_text.insert(0, "00")

# specifications_modbus_read_request_frame_coil_address_lb = tk.Frame(specifications_frame_modbus_read_2)
# specifications_modbus_read_request_frame_coil_address_lb.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_read_request_frame_coil_address_lb, text="Coil Address - Low Byte", width=label_w,).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_coil_address_lb_text = tk.Entry(specifications_modbus_read_request_frame_coil_address_lb)
# specifications_modbus_read_request_entry_coil_address_lb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_coil_address_lb_text.insert(0, "00")

# specifications_modbus_read_request_frame_coil_value_hb = tk.Frame(specifications_frame_modbus_read_2)
# specifications_modbus_read_request_frame_coil_value_hb.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_read_request_frame_coil_value_hb, text="Coil Value - High Byte", width=label_w,).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_coil_value_hb_text = tk.Entry(specifications_modbus_read_request_frame_coil_value_hb)
# specifications_modbus_read_request_entry_coil_value_hb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_coil_value_hb_text.insert(0, "FF")

# specifications_modbus_read_request_frame_coil_value_lb = tk.Frame(specifications_frame_modbus_read_2)
# specifications_modbus_read_request_frame_coil_value_lb.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_read_request_frame_coil_value_lb, text="Coil Value - Low Byte", width=label_w,).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_coil_value_lb_text = tk.Entry(specifications_modbus_read_request_frame_coil_value_lb)
# specifications_modbus_read_request_entry_coil_value_lb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_coil_value_lb_text.insert(0, "00")

# specifications_modbus_read_request_frame_crc16_hb = tk.Frame(specifications_frame_modbus_read_2)
# specifications_modbus_read_request_frame_crc16_hb.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_read_request_frame_crc16_hb, text="CRC-16 - High Byte", width=label_w,).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_crc16_hb_text = tk.Entry(specifications_modbus_read_request_frame_crc16_hb)
# specifications_modbus_read_request_entry_crc16_hb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_crc16_hb_text.insert(0, "3A")

# specifications_modbus_read_request_frame_crc16_lb = tk.Frame(specifications_frame_modbus_read_2)
# specifications_modbus_read_request_frame_crc16_lb.pack(side="top", anchor="nw", fill="x")
# tk.Label(specifications_modbus_read_request_frame_crc16_lb, text="CRC-16 - Low Byte", width=label_w,).pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_crc16_lb_text = tk.Entry(specifications_modbus_read_request_frame_crc16_lb)
# specifications_modbus_read_request_entry_crc16_lb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
# specifications_modbus_read_request_entry_crc16_lb_text.insert(0, "8C")


# MODBUS READ RESPONSE (OK)
# ..........................................................

specifications_frame_modbus_read_2 = tk.LabelFrame(specifications_frame_modbus_read, text="Response (OK)", width=280)
specifications_frame_modbus_read_2.pack(side="left", fill="y")
specifications_frame_modbus_read_2.pack_propagate(False)

tk.Label(specifications_frame_modbus_read_2, text="Intro").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_modbus_read_response_text_intro_text = tk.Text(specifications_frame_modbus_read_2, wrap="word", height=5)
specifications_modbus_read_response_text_intro_text.pack(fill="x", padx=(padx, padx))

label_w = 25

specifications_modbus_read_response_frame_slave_address = tk.Frame(specifications_frame_modbus_read_2)
specifications_modbus_read_response_frame_slave_address.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_response_frame_slave_address, text="Slave Address", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_response_entry_slave_address_text = tk.Entry(specifications_modbus_read_response_frame_slave_address)
specifications_modbus_read_response_entry_slave_address_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_response_entry_slave_address_text.insert(0, "01")

specifications_modbus_read_response_frame_function_code = tk.Frame(specifications_frame_modbus_read_2)
specifications_modbus_read_response_frame_function_code.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_response_frame_function_code, text="Function Code", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_response_entry_function_code_text = tk.Entry(specifications_modbus_read_response_frame_function_code)
specifications_modbus_read_response_entry_function_code_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_response_entry_function_code_text.insert(0, "04")

specifications_modbus_read_response_frame_byte_count = tk.Frame(specifications_frame_modbus_read_2)
specifications_modbus_read_response_frame_byte_count.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_response_frame_byte_count, text="Byte Count", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_response_entry_byte_count_text = tk.Entry(specifications_modbus_read_response_frame_byte_count)
specifications_modbus_read_response_entry_byte_count_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_response_entry_byte_count_text.insert(0, "02")

specifications_modbus_read_response_frame_register_data_hb = tk.Frame(specifications_frame_modbus_read_2)
specifications_modbus_read_response_frame_register_data_hb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_response_frame_register_data_hb, text="Register Data - High Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_response_entry_register_data_hb_text = tk.Entry(specifications_modbus_read_response_frame_register_data_hb)
specifications_modbus_read_response_entry_register_data_hb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_response_entry_register_data_hb_text.insert(0, "00")

specifications_modbus_read_response_frame_register_data_lb = tk.Frame(specifications_frame_modbus_read_2)
specifications_modbus_read_response_frame_register_data_lb.pack(side="top", anchor="nw", fill="x")
tk.Label(specifications_modbus_read_response_frame_register_data_lb, text="Register Data - Low Byte", width=label_w, anchor="w",).pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_response_entry_register_data_lb_text = tk.Entry(specifications_modbus_read_response_frame_register_data_lb)
specifications_modbus_read_response_entry_register_data_lb_text.pack(side="left", padx=(padx, padx), pady=(10, 0))
specifications_modbus_read_response_entry_register_data_lb_text.insert(0, "00")


# specifications_frame_modbus_read_3 = tk.Frame(specifications_frame_modbus_read, width=200)
# specifications_frame_modbus_read_3.pack(side="left", fill="y")
# specifications_frame_modbus_read_3.pack_propagate(False)

# tk.Label(specifications_frame_modbus_read_3, text="Module ID").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_read_entry_slave_address_text = tk.Entry(specifications_frame_modbus_read_3)
# specifications_modbus_read_entry_slave_address_text.pack(fill="x", padx=(padx, padx))
# specifications_modbus_read_entry_slave_address_text.delete(0, tk.END)
# specifications_modbus_read_entry_slave_address_text.insert(0, "0x01")

# tk.Label(specifications_frame_modbus_read_3, text="Function Code").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_read_entry_function_code_text = tk.Entry(specifications_frame_modbus_read_3)
# specifications_modbus_read_entry_function_code_text.pack(fill="x", padx=(padx, padx))
# specifications_modbus_read_entry_function_code_text.delete(0, tk.END)
# specifications_modbus_read_entry_function_code_text.insert(0, "0x04")

# tk.Label(specifications_frame_modbus_read_3, text="Number of data bytes").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_read_entry_bytes_number_text = tk.Entry(specifications_frame_modbus_read_3)
# specifications_modbus_read_entry_bytes_number_text.pack(fill="x", padx=(padx, padx))
# specifications_modbus_read_entry_bytes_number_text.delete(0, tk.END)
# specifications_modbus_read_entry_bytes_number_text.insert(0, "0x00 0x02")

# tk.Label(specifications_frame_modbus_read_3, text="Register value").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_read_entry_register_value_text = tk.Entry(specifications_frame_modbus_read_3)
# specifications_modbus_read_entry_register_value_text.pack(fill="x", padx=(padx, padx))
# specifications_modbus_read_entry_register_value_text.delete(0, tk.END)
# specifications_modbus_read_entry_register_value_text.insert(0, "0x00 0x00")

# tk.Label(specifications_frame_modbus_read_3, text="CRC16").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
# specifications_modbus_read_entry_crc16_text = tk.Entry(specifications_frame_modbus_read_3)
# specifications_modbus_read_entry_crc16_text.pack(fill="x", padx=(padx, padx))
# specifications_modbus_read_entry_crc16_text.delete(0, tk.END)
# specifications_modbus_read_entry_crc16_text.insert(0, "0xXX 0xXX")

specifications_frame_modbus_read_3 = tk.Frame(specifications_frame_modbus_read, width=200)
specifications_frame_modbus_read_3.pack(side="left", fill="y")
specifications_frame_modbus_read_3.pack_propagate(False)

tk.Button(
    specifications_frame_modbus_read_3,
    text="Set Specifications",
    command=tk_specifications_modbus_read_set
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    specifications_frame_modbus_read_3,
    text="Delete Specifications",
    command=tk_specifications_modbus_read_delete
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

# RS485
# ..........................................................

specifications_frame_center_bottom_rs485_tab = tk.Frame(specifications_frame_center_bottom_tabs)
specifications_frame_center_bottom_tabs.add(specifications_frame_center_bottom_rs485_tab, text="RS485")

specifications_frame_rs485 = tk.Frame(specifications_frame_center_bottom_rs485_tab)
specifications_frame_rs485.pack(side="left", fill="both", expand=True)

specifications_frame_rs485_1 = tk.Frame(specifications_frame_rs485, width=100)
specifications_frame_rs485_1.pack(side="left", fill="y")
specifications_frame_rs485_1.pack_propagate(False)

tk.Label(specifications_frame_rs485_1, text="Wires").pack(anchor="w", pady=(10, 0), padx=(padx, padx))
specifications_rs485_entry_wires_text = tk.Entry(specifications_frame_rs485_1)
specifications_rs485_entry_wires_text.pack(fill="x", padx=(padx, padx))
specifications_rs485_entry_wires_text.delete(0, tk.END)
specifications_rs485_entry_wires_text.insert(0, "2 wires (A, B)")

specifications_frame_rs485_2 = tk.Frame(specifications_frame_rs485, width=200)
specifications_frame_rs485_2.pack(side="left", fill="y")
specifications_frame_rs485_2.pack_propagate(False)

tk.Button(
    specifications_frame_rs485_2,
    text="Set Specifications",
    command=tk_specifications_rs485_set
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

tk.Button(
    specifications_frame_rs485_2,
    text="Delete Specifications",
    command=tk_specifications_rs485_delete
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

###########################################################
# TAB COMPILE
###########################################################

compile_tab = tk.Frame(tabs)
tabs.add(compile_tab, text="Compile")

compile_frame_left = tk.Frame(compile_tab, width=200)
compile_frame_left.pack(side="left", fill="y")
compile_frame_left.pack_propagate(False)

tk.Button(
    compile_frame_left,
    text="Compile Markdown",
    command=tk_compile_markdown
).pack(fill="x", padx=(padx, padx), pady=(10, 0))

root.mainloop()
