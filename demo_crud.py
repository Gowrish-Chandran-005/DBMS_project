import sys
from db import DatabaseConnection
from datetime import datetime


def format_rows(columns, rows):
    # Simple table formatter
    widths = [len(col) for col in columns]
    for row in rows:
        for i, val in enumerate(row):
            s = str(val) if val is not None else ""
            if len(s) > widths[i]:
                widths[i] = len(s)
    sep = "+" + "+".join(["-" * (w + 2) for w in widths]) + "+"
    header = "| " + " | ".join([columns[i].ljust(widths[i]) for i in range(len(columns))]) + " |"
    lines = [sep, header, sep]
    for row in rows:
        line = "| " + " | ".join([(str(row[i]) if row[i] is not None else "").ljust(widths[i]) for i in range(len(columns))]) + " |"
        lines.append(line)
    lines.append(sep)
    return "\n".join(lines)


class DemoCRUD:
    def __init__(self):
        self.conn = DatabaseConnection.create_connection()
        if not self.conn:
            raise SystemExit("Cannot connect to database. Set DB env vars or check credentials in db.py")
        self.cursor = self.conn.cursor()

    def close(self):
        DatabaseConnection.close_connection(self.conn)

    def insert_patient(self, p_id, name, gender=None, dob=None, mob_no=None, address_id=None):
        q = "INSERT INTO Patient (P_ID, Name, Gender, DOB, Mob_No, Address_ID) VALUES (%s, %s, %s, %s, %s, %s)"
        self.cursor.execute(q, (p_id, name, gender, dob, mob_no, address_id))
        self.conn.commit()
        print(f"Inserted Patient {p_id} - {name}")

    def insert_bill(self, b_id, amount, bill_date, payment_mode, p_id):
        q = "INSERT INTO Bills (B_ID, Amount, P_ID, Bill_Date, Payment_Mode) VALUES (%s, %s, %s, %s, %s)"
        self.cursor.execute(q, (b_id, amount, p_id, bill_date, payment_mode))
        self.conn.commit()
        print(f"Inserted Bill {b_id} for Patient {p_id}")

    def insert_test(self, test_id, test_type, result, test_date, p_id, r_id=None):
        q = "INSERT INTO Test_Report (Test_ID, Test_Type, Result, Test_Date, P_ID, R_ID) VALUES (%s, %s, %s, %s, %s, %s)"
        self.cursor.execute(q, (test_id, test_type, result, test_date, p_id, r_id))
        self.conn.commit()
        print(f"Inserted Test {test_id} for Patient {p_id}")

    def update_bill_amount(self, b_id, new_amount):
        q = "UPDATE Bills SET Amount=%s WHERE B_ID=%s"
        self.cursor.execute(q, (new_amount, b_id))
        self.conn.commit()
        print(f"Updated Bill {b_id} amount to {new_amount}")

    def delete_bill(self, b_id):
        q = "DELETE FROM Bills WHERE B_ID=%s"
        self.cursor.execute(q, (b_id,))
        self.conn.commit()
        print(f"Deleted Bill {b_id}")

    def select_patient_data(self, user_input):
        # Accept patient ID or name; perform a join across Patient, Bills, Test_Report
        # Use parameterized queries to avoid injection
        # We'll search by P_ID if input matches a known pattern, else by name LIKE
        if user_input.strip() == "":
            print("Empty input - cancelling select")
            return
        # choose search mode
        if user_input.startswith("P") or user_input.isdigit():
            # treat as P_ID
            q = """
            SELECT p.P_ID, p.Name, b.B_ID, b.Amount, b.Bill_Date, t.Test_ID, t.Test_Type, t.Result
            FROM Patient p
            LEFT JOIN Bills b ON p.P_ID = b.P_ID
            LEFT JOIN Test_Report t ON p.P_ID = t.P_ID
            WHERE p.P_ID = %s
            ORDER BY b.Bill_Date DESC
            """
            params = (user_input,)
        else:
            q = """
            SELECT p.P_ID, p.Name, b.B_ID, b.Amount, b.Bill_Date, t.Test_ID, t.Test_Type, t.Result
            FROM Patient p
            LEFT JOIN Bills b ON p.P_ID = b.P_ID
            LEFT JOIN Test_Report t ON p.P_ID = t.P_ID
            WHERE p.Name LIKE %s
            ORDER BY b.Bill_Date DESC
            """
            params = (f"%{user_input}%",)

        self.cursor.execute(q, params)
        rows = self.cursor.fetchall()
        if not rows:
            print("No rows found for that query.")
            return
        cols = [desc[0] for desc in self.cursor.description]
        print(format_rows(cols, rows))

    def demo_run(self):
        print("Running non-interactive demo (will rollback inserts at the end to avoid changing your data)")
        try:
            # Start a transaction
            self.conn.start_transaction()
            now = datetime.now().strftime('%Y-%m-%d')
            # insert a patient
            pid = "DEMO1"
            self.insert_patient(pid, "Demo Patient", "Other", now, "9999999999", None)
            # insert a bill
            self.insert_bill("DBILL1", 1234.5, now, "Cash", pid)
            # insert a test
            self.insert_test("DT1", "Blood Test", "Normal", now, pid, None)
            # select by id
            print('\nSelect by P_ID:')
            self.select_patient_data(pid)
            # update bill
            self.update_bill_amount("DBILL1", 2000.0)
            print('\nAfter update:')
            self.select_patient_data(pid)
            # delete bill
            self.delete_bill("DBILL1")
            print('\nAfter deletion:')
            self.select_patient_data(pid)
        finally:
            # rollback so demo doesn't persist
            self.conn.rollback()
            print('\nDemo finished - changes rolled back.')


def interactive():
    d = DemoCRUD()
    try:
        while True:
            print("\n--- Demo CRUD Menu ---")
            print("1) Insert Patient")
            print("2) Insert Bill")
            print("3) Insert Test")
            print("4) Update Bill Amount")
            print("5) Delete Bill")
            print("6) Select (join Patient+Bills+Test_Report)")
            print("7) Exit")
            choice = input("Choose: ").strip()
            if choice == '1':
                p_id = input("P_ID: ").strip()
                name = input("Name: ").strip()
                gender = input("Gender: ").strip() or None
                dob = input("DOB (YYYY-MM-DD) (optional): ").strip() or None
                mob = input("Mobile (optional): ").strip() or None
                d.insert_patient(p_id, name, gender, dob, mob, None)
            elif choice == '2':
                b_id = input("B_ID: ").strip()
                p_id = input("Patient P_ID: ").strip()
                amount = float(input("Amount: ").strip())
                bill_date = input("Bill Date (YYYY-MM-DD) or leave blank: ").strip() or datetime.now().strftime('%Y-%m-%d')
                mode = input("Payment Mode (Cash/Card/etc): ").strip() or 'Cash'
                d.insert_bill(b_id, amount, bill_date, mode, p_id)
            elif choice == '3':
                t_id = input("Test ID: ").strip()
                p_id = input("Patient P_ID: ").strip()
                ttype = input("Test Type: ").strip()
                result = input("Result: ").strip() or None
                tdate = input("Test Date (YYYY-MM-DD) or leave blank: ").strip() or datetime.now().strftime('%Y-%m-%d')
                d.insert_test(t_id, ttype, result, tdate, p_id, None)
            elif choice == '4':
                b_id = input("B_ID to update: ").strip()
                amt = float(input("New amount: ").strip())
                d.update_bill_amount(b_id, amt)
            elif choice == '5':
                b_id = input("B_ID to delete: ").strip()
                d.delete_bill(b_id)
            elif choice == '6':
                ui = input("Enter Patient P_ID or Name to search: ")
                d.select_patient_data(ui)
            elif choice == '7':
                break
            else:
                print("Invalid choice")
    finally:
        d.close()


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--demo':
        dm = DemoCRUD()
        try:
            dm.demo_run()
        finally:
            dm.close()
    else:
        interactive()
