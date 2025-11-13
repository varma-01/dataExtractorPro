import sqlite3
import json
# 1. Connect to the database (creates the file if it doesn't exist)
# 2. Create a cursor object to execute SQL commands

def create_connection():

    conn = sqlite3.connect('test_data.db') 

    cursor = conn.cursor()

    return cursor, conn


# 3. Create a table
def crete_data_table(cursor):


    cursor.execute("DROP TABLE IF EXISTS EmployeeCertification;")
    print("Existing table dropped.")

    cursor.execute('''
        CREATE TABLE EmployeeCertification (
            employee_name VARCHAR(100) PRIMARY KEY,
            employer_name VARCHAR(100),
            date_certification_requested DATE,
            date_certification_due DATE,
            employee_job_title VARCHAR(100),
            job_description_attached BOOLEAN,
            employee_regular_work_schedule TEXT,
            employee_essential_job_function TEXT,
            health_care_provider_name VARCHAR(100),
            health_care_provider_address TEXT,
            health_care_provider_type VARCHAR(100),
            health_care_provider_phone VARCHAR(20),
            health_care_provider_fax VARCHAR(20),
            health_care_provider_email VARCHAR(100),
            condition_start_date DATE,
            condition_duration VARCHAR(100),
            has_inpatient_care BOOLEAN,
            inpatient_care_dates TEXT, -- Stored as a delimited string (e.g., '2025-01-01,2025-01-05')
            has_incapacity_plus_treatment BOOLEAN,
            incapacity_start_date DATE,
            incapacity_end_date DATE,
            incapacity_treatment_dates TEXT, -- Stored as a delimited string
            has_continuing_treatment BOOLEAN,
            has_pregnancy BOOLEAN,
            expected_delivery_date DATE,
            has_chronic_condition BOOLEAN,
            has_permanent_or_long_term_condition BOOLEAN,
            has_conditions_requiring_multiple_treatments BOOLEAN,
            treatment_details TEXT,
            planned_treatment_dates TEXT, -- Stored as a delimited string
            referral_nature_of_treatment TEXT,
            referral_start_date DATE,
            referral_end_date DATE,
            referral_duration VARCHAR(100),
            reduced_schedule_start_date DATE,
            reduced_schedule_end_date DATE,
            reduced_schedule_details TEXT,
            incapacity_continuous_start_date DATE,
            incapacity_continuous_end_date DATE,
            intermittent_frequency_times VARCHAR(100),
            intermittent_duration_value VARCHAR(100),
            unable_to_perform_job_functions BOOLEAN,
            healthcare_provider_signature_date DATE
        );
    ''')
    print("Employee data table created successfully.")

def view_table_schema(cursor, table_name):
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    for column in columns:
        print(column)



# 4. Insert data
def insert_data(cursor, emp_data):
    """
    Inserts employee certification data into the EmployeeCertification table.

    Args:
        cursor: A sqlite3 cursor object.
        emp_data: A dictionary containing the employee data.
    """
    
    # Define the columns (keys) and a string of placeholders (?, ?, ...)
    columns = ', '.join(emp_data.keys())
    placeholders = ', '.join('?' * len(emp_data))
    
    # Prepare the SQL INSERT statement
    sql_query = f"INSERT INTO EmployeeCertification ({columns}) VALUES ({placeholders})"
    
    # Execute the query, passing the values as a tuple
    try:
        cursor.execute(sql_query, tuple(emp_data.values()))
        print("Data inserted successfully.")
    except sqlite3.Error as e:
        print(f"An error occurred: {e}")


# 5. Commit changes

def commit_changes(conn):
    conn.commit()
    print("Changes committed to the database.")

# 6. Query data
def query_data(cursor, table_name, limit=5):
    cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit}")
    rows = cursor.fetchall()
    for row in rows:
        print(row)

def query_all_emp_names(cursor):
    cursor.execute("SELECT employee_name FROM EmployeeCertification")
    rows = cursor.fetchall()
    return rows

#get data from name
def query_emp_data(cursor, emp_name):
    """
    Queries the EmployeeCertification table for a specific employee name.

    Args:
        cursor: A sqlite3 cursor object.
        emp_name: The name of the employee to search for (string).
    
    Returns:
        A list of dictionaries, where each dictionary represents a row 
        from the database, or an empty list if no results are found.
    """
    
    # Use parameterized queries to prevent SQL injection vulnerabilities.
    # The '?' placeholder is replaced safely by the second argument (a tuple).
    sql_query = "SELECT * FROM EmployeeCertification WHERE employee_name = ?"
    
    cursor.execute(sql_query, (emp_name,))
    
    # Fetch all results from the executed query
    records = cursor.fetchall()

    # Get column names from cursor description to format output nicely
    columns = [desc[0] for desc in cursor.description]

    # Convert the list of tuples into a list of dictionaries for easier use
    results_list = []
    for record in records:
        results_list.append(dict(zip(columns, record)))

    return results_list[0]

# 7. Close the connection
def close_connection(conn):
    conn.close()