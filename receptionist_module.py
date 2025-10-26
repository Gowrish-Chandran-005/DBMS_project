import customtkinter as ctk
from tkinter import messagebox, ttk
from db import DatabaseConnection


class ReceptionistModule:
    def __init__(self, parent):
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

        title_frame = ctk.CTkFrame(self.frame, corner_radius=0)
        title_frame.pack(fill="x", padx=10, pady=(10, 0))

        ctk.CTkLabel(
            title_frame,
            text="🧾 Receptionist Management",
            font=ctk.CTkFont(size=28, weight="bold")
        ).pack(side="left", pady=10)

        self.show_form = False
        ctk.CTkButton(
            title_frame,
            text="➕ Add",
            width=100,
            command=self.toggle_add_form
        ).pack(side="right", padx=10, pady=10)

        self.create_table()

        self.form_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        self.form_frame.pack(fill="x", padx=20, pady=10)
        self.form_frame.pack_forget()

        self.create_form()

        self.form_actions = ctk.CTkFrame(self.form_frame)
        self.form_actions.grid(row=99, column=0, columnspan=2, pady=8)
        ctk.CTkButton(self.form_actions, text="Save", command=self.on_save_click, fg_color="#1976D2").grid(row=0, column=0, padx=8)
        ctk.CTkButton(self.form_actions, text="Cancel", command=self.toggle_add_form, fg_color="#9E9E9E").grid(row=0, column=1, padx=8)

        self.create_buttons()
        self.load_receptionists()

    def create_form(self):
        labels = ["Employee ID", "Name", "Mobile No", "Salary", "Sex"]
        self.entries = {}

        for i, label_text in enumerate(labels):
            lbl = ctk.CTkLabel(self.form_frame, text=label_text, font=ctk.CTkFont(size=14))
            lbl.grid(row=i, column=0, padx=10, pady=6, sticky="e")

            if label_text == "Sex":
                self.sex_var = ctk.StringVar(value="Select")
                entry = ctk.CTkOptionMenu(self.form_frame, variable=self.sex_var, values=["Male", "Female", "Other"]) 
            else:
                entry = ctk.CTkEntry(self.form_frame, width=250)

            entry.grid(row=i, column=1, padx=10, pady=6, sticky="w")
            self.entries[label_text] = entry

    def create_buttons(self):
        btn_frame = ctk.CTkFrame(self.frame)
        btn_frame.pack(pady=10)

        buttons = [
            ("✏️ Update", self.update_receptionist, "#F9A825"),
            ("🗑️ Delete", self.delete_receptionist, "#D32F2F"),
            ("🔄 Refresh", self.load_receptionists, "#388E3C"),
        ]

        for i, (text, cmd, color) in enumerate(buttons):
            ctk.CTkButton(btn_frame, text=text, command=cmd, width=120, fg_color=color, hover_color="#222", font=ctk.CTkFont(size=14)).grid(row=0, column=i, padx=10, pady=10)

    def create_table(self):
        table_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("E_ID", "Name", "Mobile", "Salary", "Sex")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=140, anchor="center")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

    def load_receptionists(self):
        conn = DatabaseConnection.create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        try:
            # Join Employee and Receptionist
            cursor.execute("SELECT e.E_ID, e.Name, e.Mob_No, e.Salary, e.Sex FROM Employee e JOIN Receptionist r ON e.E_ID = r.E_ID")
            rows = cursor.fetchall()

            for item in self.tree.get_children():
                self.tree.delete(item)
            for r in rows:
                self.tree.insert("", "end", values=r)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load receptionists:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def toggle_add_form(self):
        self.show_form = not getattr(self, 'show_form', False)
        if self.show_form:
            self.form_frame.pack(fill="x", padx=20, pady=10)
        else:
            self.form_frame.pack_forget()
            self.clear_form()

    def on_save_click(self):
        self.add_receptionist()
        self.show_form = True
        self.toggle_add_form()

    def add_receptionist(self):
        data = self.get_form_data()
        if not data:
            return
        conn = DatabaseConnection.create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        try:
            emp_q = "INSERT INTO Employee (E_ID, Name, Mob_No, Salary, Sex, Address_ID) VALUES (%s, %s, %s, %s, %s, %s)"
            rec_q = "INSERT INTO Receptionist (E_ID) VALUES (%s)"
            e_id, name, mobile, salary, sex = data
            cursor.execute(emp_q, (e_id, name, mobile, salary, sex, None))
            cursor.execute(rec_q, (e_id,))
            conn.commit()
            messagebox.showinfo("Success", "Receptionist added successfully!")
            self.load_receptionists()
            self.clear_form()
        except Exception as e:
            try:
                conn.rollback()
            except Exception:
                pass
            messagebox.showerror("Error", f"Failed to add receptionist:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def update_receptionist(self):
        data = self.get_form_data()
        if not data:
            return
        conn = DatabaseConnection.create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        try:
            e_id, name, mobile, salary, sex = data
            emp_q = "UPDATE Employee SET Name=%s, Mob_No=%s, Salary=%s, Sex=%s WHERE E_ID=%s"
            cursor.execute(emp_q, (name, mobile, salary, sex, e_id))
            conn.commit()
            messagebox.showinfo("Success", "Receptionist updated successfully!")
            self.load_receptionists()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update receptionist:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def delete_receptionist(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select", "Please select a receptionist to delete.")
            return
        e_id = self.tree.item(selected[0])["values"][0]
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete Receptionist ID {e_id}?"):
            return
        conn = DatabaseConnection.create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        try:
            # Delete from Receptionist then Employee
            cursor.execute("DELETE FROM Receptionist WHERE E_ID = %s", (e_id,))
            cursor.execute("DELETE FROM Employee WHERE E_ID = %s", (e_id,))
            conn.commit()
            messagebox.showinfo("Success", "Receptionist deleted successfully!")
            self.load_receptionists()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete receptionist:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def get_form_data(self):
        try:
            e_id = self.entries["Employee ID"].get().strip()
            name = self.entries["Name"].get().strip()
            mobile = self.entries["Mobile No"].get().strip()
            salary = self.entries["Salary"].get().strip()
            sex = self.sex_var.get() if hasattr(self, 'sex_var') else "Select"
            if not all([e_id, name, mobile, salary]) or sex == "Select":
                messagebox.showwarning("Input Error", "Please fill in all fields.")
                return None
            return (e_id, name, mobile, salary, sex)
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return None

    def clear_form(self):
        for entry in self.entries.values():
            if isinstance(entry, ctk.CTkEntry):
                entry.delete(0, "end")
        if hasattr(self, 'sex_var'):
            self.sex_var.set("Select")

    def on_row_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0])["values"]
        fields = ["Employee ID", "Name", "Mobile No", "Salary", "Sex"]
        for i, key in enumerate(fields):
            if key == "Sex":
                if hasattr(self, 'sex_var'):
                    self.sex_var.set(values[i])
            else:
                self.entries[key].delete(0, "end")
                self.entries[key].insert(0, values[i])
