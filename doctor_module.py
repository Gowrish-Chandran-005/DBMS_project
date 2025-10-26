import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
from db import DatabaseConnection


class DoctorModule:
    def __init__(self, parent):
        # Main Frame
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title frame (title left, add button right)
        title_frame = ctk.CTkFrame(self.frame, corner_radius=0)
        title_frame.pack(fill="x", padx=10, pady=(10, 0))

        ctk.CTkLabel(
            title_frame,
            text="🩺 Doctor Management",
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
        self.load_doctors()

    def create_form(self):
        """Create input fields for doctor details"""
        # Form fields updated to reflect Employee + Doctor schema
        labels = ["Employee ID", "Name", "Dept", "Qualification", "Mobile No", "Salary", "Sex"]
        self.entries = {}

        for i, label_text in enumerate(labels):
            lbl = ctk.CTkLabel(self.form_frame, text=label_text, font=ctk.CTkFont(size=14))
            lbl.grid(row=i, column=0, padx=10, pady=6, sticky="e")

            # Sex field uses an option menu; others are text entries
            if label_text == "Sex":
                self.sex_var = ctk.StringVar(value="Select")
                entry = ctk.CTkOptionMenu(
                    self.form_frame,
                    variable=self.sex_var,
                    values=["Male", "Female", "Other"]
                )
            else:
                entry = ctk.CTkEntry(self.form_frame, width=250)

            entry.grid(row=i, column=1, padx=10, pady=6, sticky="w")
            self.entries[label_text] = entry

    def create_buttons(self):
        """Buttons for CRUD operations"""
        btn_frame = ctk.CTkFrame(self.frame)
        btn_frame.pack(pady=10)

        buttons = [
            ("✏️ Update", self.update_doctor, "#F9A825"),
            ("🗑️ Delete", self.delete_doctor, "#D32F2F"),
            ("🔄 Refresh", self.load_doctors, "#388E3C"),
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
        """Create Treeview to show doctor list"""
        table_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Adjusted columns to match DB schema (Employee + Doctor)
        columns = ("E_ID", "Name", "Dept", "Qualification", "Mobile", "Salary", "Sex")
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

    def load_doctors(self):
        """Load all doctor data from database"""
        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Join Employee and Doctor to fetch doctor details
            cursor.execute(
                "SELECT e.E_ID, e.Name, d.Dept, d.Qualification, e.Mob_No, e.Salary, e.Sex "
                "FROM Employee e JOIN Doctor d ON e.E_ID = d.E_ID"
            )
            records = cursor.fetchall()

            for item in self.tree.get_children():
                self.tree.delete(item)

            for row in records:
                self.tree.insert("", "end", values=row)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load doctors:\n{e}")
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
        """Save the doctor data"""
        self.add_doctor()
        self.show_form = True
        self.toggle_add_form()

    def add_doctor(self):
        data = self.get_form_data()
        if not data:
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Insert into Employee then Doctor. Address_ID left NULL.
            emp_query = "INSERT INTO Employee (E_ID, Name, Mob_No, Salary, Sex, Address_ID) VALUES (%s, %s, %s, %s, %s, %s)"
            doc_query = "INSERT INTO Doctor (E_ID, Dept, Qualification) VALUES (%s, %s, %s)"
            # data: (e_id, name, dept, qualification, mobile, salary, sex)
            e_id, name, dept, qualification, mobile, salary, sex = data
            cursor.execute(emp_query, (e_id, name, mobile, salary, sex, None))
            cursor.execute(doc_query, (e_id, dept, qualification))
            conn.commit()
            messagebox.showinfo("Success", "Doctor added successfully!")
            self.load_doctors()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add doctor:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def update_doctor(self):
        data = self.get_form_data()
        if not data:
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Update Employee and Doctor records
            e_id, name, dept, qualification, mobile, salary, sex = data
            emp_query = "UPDATE Employee SET Name=%s, Mob_No=%s, Salary=%s, Sex=%s WHERE E_ID=%s"
            doc_query = "UPDATE Doctor SET Dept=%s, Qualification=%s WHERE E_ID=%s"
            cursor.execute(emp_query, (name, mobile, salary, sex, e_id))
            cursor.execute(doc_query, (dept, qualification, e_id))
            conn.commit()
            messagebox.showinfo("Success", "Doctor updated successfully!")
            self.load_doctors()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update doctor:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def delete_doctor(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select", "Please select a doctor to delete.")
            return

        d_id = self.tree.item(selected[0])["values"][0]
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete Doctor ID {d_id}?"):
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Delete from Doctor then Employee
            cursor.execute("DELETE FROM Doctor WHERE E_ID = %s", (d_id,))
            cursor.execute("DELETE FROM Employee WHERE E_ID = %s", (d_id,))
            conn.commit()
            messagebox.showinfo("Success", "Doctor deleted successfully!")
            self.load_doctors()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete doctor:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def get_form_data(self):
        try:
            e_id = self.entries["Employee ID"].get().strip()
            name = self.entries["Name"].get().strip()
            dept = self.entries["Dept"].get().strip()
            qualification = self.entries["Qualification"].get().strip()
            mobile = self.entries["Mobile No"].get().strip()
            salary = self.entries["Salary"].get().strip()
            sex = self.sex_var.get() if hasattr(self, 'sex_var') else "Select"

            if not all([e_id, name, dept, qualification, mobile, salary]) or sex == "Select":
                messagebox.showwarning("Input Error", "Please fill in all fields.")
                return None

            return (e_id, name, dept, qualification, mobile, salary, sex)
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return None

    def clear_form(self):
        """Clear all form fields"""
        for entry in self.entries.values():
            if isinstance(entry, ctk.CTkEntry):
                entry.delete(0, "end")
        if hasattr(self, 'sex_var'):
            self.sex_var.set("Select")

    def on_row_select(self, event):
        """Load selected row data into form"""
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0])["values"]
        fields = ["Employee ID", "Name", "Dept", "Qualification", "Mobile No", "Salary", "Sex"]

        for i, key in enumerate(fields):
            if key == "Sex":
                if hasattr(self, 'sex_var'):
                    self.sex_var.set(values[i])
            else:
                self.entries[key].delete(0, "end")
                self.entries[key].insert(0, values[i])