from db import DatabaseConnection

if __name__ == '__main__':
    conn = DatabaseConnection.create_connection()
    if conn:
        print('DB connection OK')
        DatabaseConnection.close_connection(conn)
    else:
        print('DB connection FAILED')
