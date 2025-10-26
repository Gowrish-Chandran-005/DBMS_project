from db import DatabaseConnection

def check_database_tables():
    conn = DatabaseConnection.create_connection()
    if not conn:
        print("❌ Failed to connect to database")
        return
    
    cursor = conn.cursor()
    try:
        # Show all tables in the database
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print("\n📊 Existing tables in DBMS database:")
        print("-" * 40)
        
        for table in tables:
            # Get the table name
            table_name = table[0]
            print(f"\n🔹 {table_name}")
            
            # Show table structure
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  - {col[0]}: {col[1]}")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    finally:
        cursor.close()
        DatabaseConnection.close_connection(conn)

if __name__ == "__main__":
    print("🔍 Checking database connection and structure...")
    check_database_tables()