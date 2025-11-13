import mydb
import json

def prepare_database():
    pass
    # Step 1: Create a connection and cursor
    # cursor, conn = mydb.create_connection()

    # Step 2: Create the data table
    # mydb.crete_data_table(cursor)
    
    # view table schema
    # mydb.view_table_schema(cursor, 'EmployeeCertification')

    # Step 3: Insert sample data
    # with open('employee_certification_data.json') as f:
    #     import json
    #     sample_data = json.load(f)
    
    # for emp in sample_data:
    #     mydb.insert_data(cursor, emp)
        

    # # Step 4: Commit the changes
    # mydb.commit_changes(conn)

    # # Step 5: Query and display the data
    # mydb.query_data(cursor, 'EmployeeCertification', limit=20)

    # query emp data by name
    # emp_name = "Noah Smith"
    # data = mydb.query_emp_data(cursor, emp_name)


    # Step 6: Close the connection
    # mydb.close_connection(conn)


if __name__ == "__main__":
    prepare_database()
    print("Prep DB complete")  