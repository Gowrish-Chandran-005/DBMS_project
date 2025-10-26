import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
from db import DatabaseConnection

class TestModule:
    def __init__(self, parent):
        # Main Frame
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title frame (title left, add button right)
        title_frame = ctk.CTkFrame(self.frame, corner_radius=0)
        title_frame.pack(fill="x", padx=10, pady=(10, 0))

        ctk.CTkLabel(
            title_frame,
            text="🔬 Medical Tests",
            font=ctk.CTkFont(size=28, weight="bold")
        ).pack(side="left", pady=10)

        # Add button at top-right
        self.show_form = False
        ctk.CTkButton(
            title_frame,
            text="➕ Add",
            width=100,
            command=self.toggle_add_form
        ).pack(side="right", padx=10, pady=10)

        # Table (Treeview) - displayed first
        self.create_table()

        # Collapsible form frame (hidden by default)
        self.form_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        self.form_frame.pack(fill="x", padx=20, pady=10)
        self.form_frame.pack_forget()

        # Input fields (created but hidden)
        self.create_form()

        # Action buttons (Save / Cancel) for form
        self.form_actions = ctk.CTkFrame(self.form_frame)
        self.form_actions.grid(row=99, column=0, columnspan=2, pady=8)
        ctk.CTkButton(
            self.form_actions,
            text="Save",
            command=self.on_save_click,
            fg_color="#1976D2"
        ).grid(row=0, column=0, padx=8)
        ctk.CTkButton(
            self.form_actions,
            text="Cancel",
            command=self.toggle_add_form,
            fg_color="#9E9E9E"
        ).grid(row=0, column=1, padx=8)

        # Control buttons below table
        self.create_buttons()

        # Load data
        self.load_tests()

    def create_form(self):
        """Create input fields for test details matching DB `Test_Report` table
        DB columns: Test_ID, Test_Type, Result, Test_Date, P_ID, R_ID
        """
        labels = ["Test ID", "Patient ID", "Test Type", "Result", "Test Date", "Room ID"]
        self.entries = {}

        for i, label_text in enumerate(labels):
            lbl = ctk.CTkLabel(self.form_frame, text=label_text, font=ctk.CTkFont(size=14))
            lbl.grid(row=i, column=0, padx=10, pady=6, sticky="e")

            if label_text == "Test Type":
                self.test_var = ctk.StringVar(value="Select")
                entry = ctk.CTkOptionMenu(
                    self.form_frame,
                    variable=self.test_var,
                    values=["Blood Test", "Urine Test", "X-Ray", "CT Scan", "MRI", 
                           "ECG", "Ultrasound", "Biopsy"]
                )
            elif label_text == "Result":
                # free text result field
                entry = ctk.CTkEntry(self.form_frame, width=350)
            elif label_text == "Test Date":
                entry = ctk.CTkEntry(self.form_frame, width=250)
                entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
            elif label_text == "Room ID":
                entry = ctk.CTkEntry(self.form_frame, width=250)
            else:
                entry = ctk.CTkEntry(self.form_frame, width=250)
            
            entry.grid(row=i, column=1, padx=10, pady=6, sticky="w")
            self.entries[label_text] = entry

    def create_buttons(self):
        """Buttons for CRUD operations"""
        btn_frame = ctk.CTkFrame(self.frame)
        btn_frame.pack(pady=10)

        buttons = [
            ("✏️ Update", self.update_test, "#F9A825"),
            ("🗑️ Delete", self.delete_test, "#D32F2F"),
            ("🔄 Refresh", self.load_tests, "#388E3C"),
            ("📋 Report", self.view_report, "#0277BD"),
        ]

        for i, (text, cmd, color) in enumerate(buttons):
            ctk.CTkButton(
                btn_frame,
                text=text,
                command=cmd,
                width=120,
                fg_color=color,
                hover_color="#222",
                font=ctk.CTkFont(size=14)
            ).grid(row=0, column=i, padx=10, pady=10)

    def create_table(self):
        """Create Treeview to show test list"""
        table_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("Test_ID", "P_ID", "Test_Type", "Result", "Test_Date", "R_ID")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130, anchor="center")

        # Add vertical scrollbar
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

    def load_tests(self):
        """Load all test data from database"""
        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Try expected column set first
            try:
                cursor.execute("SELECT Test_ID, P_ID, Test_Type, Result, Test_Date, R_ID FROM Test_Report")
                records = cursor.fetchall()

                # Clear existing rows
                for item in self.tree.get_children():
                    self.tree.delete(item)

                for row in records:
                    self.tree.insert("", "end", values=row)
                return
            except Exception:
                # Fallback: inspect actual columns in Test_Report and select all
                try:
                    cursor.execute("SHOW COLUMNS FROM Test_Report")
                    cols = [c[0] for c in cursor.fetchall()]
                    if not cols:
                        raise Exception("No columns found for Test_Report")

                    # Rebuild tree columns dynamically to match DB
                    self.tree.config(columns=tuple(cols))
                    for col in cols:
                        self.tree.heading(col, text=col)
                        self.tree.column(col, width=130, anchor="center")

                    cursor.execute(f"SELECT {', '.join(cols)} FROM Test_Report")
                    records = cursor.fetchall()

                    for item in self.tree.get_children():
                        self.tree.delete(item)

                    for row in records:
                        self.tree.insert("", "end", values=row)
                    return
                except Exception as inner_e:
                    raise inner_e

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load tests:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def toggle_add_form(self):
        """Show/hide the add form"""
        self.show_form = not getattr(self, "show_form", False)
        if self.show_form:
            self.form_frame.pack(fill="x", padx=20, pady=10)
        else:
            self.form_frame.pack_forget()
            self.clear_form()

    def on_save_click(self):
        """Save the test data"""
        self.add_test()
        self.show_form = True
        self.toggle_add_form()

    def add_test(self):
        data = self.get_form_data()
        if not data:
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Insert into Test_Report: Test_ID, Test_Type, Result, Test_Date, P_ID, R_ID
            query = "INSERT INTO Test_Report (Test_ID, Test_Type, Result, Test_Date, P_ID, R_ID) VALUES (%s, %s, %s, %s, %s, %s)"
            # data expected: (test_id, patient_id, test_type, result, test_date, room_id)
            test_id, patient_id, test_type, result, test_date, room_id = data
            cursor.execute(query, (test_id, test_type, result, test_date, patient_id, room_id))
            conn.commit()
            messagebox.showinfo("Success", "Test added successfully!")
            self.load_tests()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add test:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def update_test(self):
        data = self.get_form_data()
        if not data:
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Update Test_Report: Test_Type, Result, Test_Date, P_ID, R_ID
            query = "UPDATE Test_Report SET Test_Type=%s, Result=%s, Test_Date=%s, P_ID=%s, R_ID=%s WHERE Test_ID=%s"
            # data: (test_id, patient_id, test_type, result, test_date, room_id)
            test_id, patient_id, test_type, result, test_date, room_id = data
            cursor.execute(query, (test_type, result, test_date, patient_id, room_id, test_id))
            conn.commit()
            messagebox.showinfo("Success", "Test updated successfully!")
            self.load_tests()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update test:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def delete_test(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select", "Please select a test to delete.")
            return

        test_id = self.tree.item(selected[0])["values"][0]
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete Test {test_id}?"):
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM Test_Report WHERE Test_ID = %s", (test_id,))
            conn.commit()
            messagebox.showinfo("Success", "Test deleted successfully!")
            self.load_tests()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete test:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def view_report(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select", "Please select a test to view report.")
            return

        # Get test data
        values = self.tree.item(selected[0])["values"]
        
        # Create report preview window
        preview = ctk.CTkToplevel()
        preview.title("Test Report")
        preview.geometry("600x800")

        # Report content
        content = ctk.CTkFrame(preview)
        content.pack(fill="both", expand=True, padx=40, pady=20)

        # Hospital name and address
        ctk.CTkLabel(
            content,
            text="CITY HOSPITAL",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(pady=(20,5))

        ctk.CTkLabel(
            content,
            text="LABORATORY REPORT",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(0,20))

        # Test details
        # values correspond to (Test_ID, P_ID, Test_Type, Result, Test_Date, R_ID)
        details = [
            ("Test ID:", values[0]),
            ("Patient ID:", values[1]),
            ("Test Type:", values[2]),
            ("Result:", values[3]),
            ("Test Date:", values[4]),
            ("Room ID:", values[5])
        ]

        for label, value in details:
            row = ctk.CTkFrame(content)
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(
                row,
                text=label,
                font=ctk.CTkFont(size=14, weight="bold"),
                width=200
            ).pack(side="left", padx=10)
            ctk.CTkLabel(
                row,
                text=str(value),
                font=ctk.CTkFont(size=14),
                width=200
            ).pack(side="right", padx=10)

        # Print button
        ctk.CTkButton(
            content,
            text="🖨️ Print Report",
            command=lambda: preview.destroy(),
            width=120,
            fg_color="#0277BD",
            font=ctk.CTkFont(size=14)
        ).pack(pady=30)

    def get_form_data(self):
        try:
            test_id = self.entries["Test ID"].get().strip()
            patient_id = self.entries["Patient ID"].get().strip()
            test_type = self.test_var.get()
            result = self.entries["Result"].get().strip()
            test_date = self.entries["Test Date"].get().strip()
            room_id = self.entries["Room ID"].get().strip()

            if not all([test_id, patient_id, test_type, test_date]):
                messagebox.showwarning("Input Error", "Please fill in all required fields.")
                return None

            return (test_id, patient_id, test_type, result, test_date, room_id)
        except ValueError:
            messagebox.showerror("Error", "Cost must be a valid number.")
            return None
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return None

    def clear_form(self):
        """Clear all form fields"""
        for entry in self.entries.values():
            if isinstance(entry, ctk.CTkEntry):
                entry.delete(0, "end")
        try:
            self.test_var.set("Select")
        except Exception:
            pass
        try:
            self.entries["Test Date"].insert(0, datetime.now().strftime("%Y-%m-%d"))
        except Exception:
            pass

    def on_row_select(self, event):
        """Load selected row data into form"""
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0])["values"]
        fields = ["Test ID", "Patient ID", "Test Type", "Result", "Test Date", "Room ID"]

        for i, key in enumerate(fields):
            if key == "Test Type":
                try:
                    self.test_var.set(values[i])
                except Exception:
                    pass
            else:
                try:
                    self.entries[key].delete(0, "end")
                    self.entries[key].insert(0, values[i])
                except Exception:
                    pass