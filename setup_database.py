from db import DatabaseConnection
import os

def execute_sql_file(filename):
    """Execute SQL commands from a file"""
    # Read the SQL file
    with open(filename, 'r') as file:
        sql_commands = file.read()

    # Split commands by semicolon (basic parsing)
    commands = sql_commands.split(';')

    # Get DB connection
    conn = DatabaseConnection.create_connection()
    if not conn:
        print("Failed to connect to database!")
        return False

    cursor = conn.cursor()
    success = True

    try:
        # Execute each command
        for command in commands:
            # Skip empty commands
            if command.strip():
                try:
                    cursor.execute(command.strip())
                    print(f"✅ Executed: {command[:60]}...")
                except Exception as e:
                    print(f"❌ Error executing: {command[:60]}...")
                    print(f"Error details: {str(e)}")
                    success = False

        # Commit the changes
        conn.commit()
        print("\n✨ Database setup completed!")

    except Exception as e:
        print(f"❌ Database error: {str(e)}")
        success = False
    finally:
        cursor.close()
        DatabaseConnection.close_connection(conn)
        
    return success

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sql_file = os.path.join(script_dir, "create_tables.sql")
    
    print("🔄 Setting up database tables...")
    if execute_sql_file(sql_file):
        print("✅ Database tables created successfully!")
    else:
        print("❌ There were errors setting up the database. Check the messages above.")