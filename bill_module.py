import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
from db import DatabaseConnection

class BillModule:
    def __init__(self, parent):
        # Main Frame
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title frame (title left, add button right)
        title_frame = ctk.CTkFrame(self.frame, corner_radius=0)
        title_frame.pack(fill="x", padx=10, pady=(10, 0))

        ctk.CTkLabel(
            title_frame,
            text="💰 Billing Management",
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
        self.load_bills()

    def create_form(self):
        """Create input fields for bill details (match actual DB `Bills` table)
        Actual DB columns observed: B_ID, Amount, P_ID, Bill_Date, Payment_Mode
        """
        labels = ["Bill ID", "Patient ID", "Amount", "Bill Date", "Payment Mode"]
        self.entries = {}

        for i, label_text in enumerate(labels):
            lbl = ctk.CTkLabel(self.form_frame, text=label_text, font=ctk.CTkFont(size=14))
            lbl.grid(row=i, column=0, padx=10, pady=6, sticky="e")

            if label_text == "Payment Mode":
                # Common payment modes; adjust if your DB uses different values
                self.mode_var = ctk.StringVar(value="Select")
                entry = ctk.CTkOptionMenu(
                    self.form_frame,
                    variable=self.mode_var,
                    values=["Cash", "Card", "UPI", "NetBanking", "Other"]
                )
            elif label_text == "Bill Date":
                entry = ctk.CTkEntry(self.form_frame, width=250)
                entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
            else:
                entry = ctk.CTkEntry(self.form_frame, width=250)

            entry.grid(row=i, column=1, padx=10, pady=6, sticky="w")
            self.entries[label_text] = entry

    def create_buttons(self):
        """Buttons for CRUD operations"""
        btn_frame = ctk.CTkFrame(self.frame)
        btn_frame.pack(pady=10)

        buttons = [
            ("✏️ Update", self.update_bill, "#F9A825"),
            ("🗑️ Delete", self.delete_bill, "#D32F2F"),
            ("🔄 Refresh", self.load_bills, "#388E3C"),
            ("🧾 Print", self.print_bill, "#0277BD"),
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
        """Create Treeview to show bill list"""
        table_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        columns = ("B_ID", "P_ID", "Amount", "Bill_Date", "Payment_Mode")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")

        # Add vertical scrollbar
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

    def load_bills(self):
        """Load all bill data from database"""
        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Use Bills table with actual column names
            cursor.execute("SELECT B_ID, P_ID, Amount, Bill_Date, Payment_Mode FROM Bills")
            records = cursor.fetchall()

            for item in self.tree.get_children():
                self.tree.delete(item)

            for row in records:
                self.tree.insert("", "end", values=row)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load bills:\n{e}")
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
        """Save the bill data"""
        self.add_bill()
        self.show_form = True
        self.toggle_add_form()

    def add_bill(self):
        data = self.get_form_data()
        if not data:
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Insert using actual DB columns: B_ID, Amount, P_ID, Bill_Date, Payment_Mode
            query = "INSERT INTO Bills (B_ID, Amount, P_ID, Bill_Date, Payment_Mode) VALUES (%s, %s, %s, %s, %s)"
            # data: (bill_id, patient_id, amount, bill_date, payment_mode)
            bill_id, patient_id, amount, bill_date, payment_mode = data
            cursor.execute(query, (bill_id, amount, patient_id, bill_date, payment_mode))
            conn.commit()
            messagebox.showinfo("Success", "Bill added successfully!")
            self.load_bills()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add bill:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def update_bill(self):
        data = self.get_form_data()
        if not data:
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Update using actual DB columns
            query = "UPDATE Bills SET Amount=%s, P_ID=%s, Bill_Date=%s, Payment_Mode=%s WHERE B_ID=%s"
            # data returned is (bill_id, patient_id, amount, bill_date, payment_mode)
            bill_id, patient_id, amount, bill_date, payment_mode = data
            cursor.execute(query, (amount, patient_id, bill_date, payment_mode, bill_id))
            conn.commit()
            messagebox.showinfo("Success", "Bill updated successfully!")
            self.load_bills()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update bill:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def delete_bill(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select", "Please select a bill to delete.")
            return

        bill_no = self.tree.item(selected[0])["values"][0]
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete Bill {bill_no}?"):
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM Bills WHERE B_ID = %s", (bill_no,))
            conn.commit()
            messagebox.showinfo("Success", "Bill deleted successfully!")
            self.load_bills()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete bill:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def print_bill(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select", "Please select a bill to print.")
            return

        # Get bill data
        values = self.tree.item(selected[0])["values"]
        
        # Create print preview window
        preview = ctk.CTkToplevel()
        preview.title("Bill Print Preview")
        preview.geometry("600x800")

        # Bill content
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
            text="123 Healthcare Street\nCity, State - 12345\nPhone: (555) 123-4567",
            font=ctk.CTkFont(size=14)
        ).pack(pady=(0,20))

        # Bill details (tree columns: B_ID, P_ID, Amount, Bill_Date, Payment_Mode)
        details = [
            ("Bill ID:", values[0]),
            ("Patient ID:", values[1]),
            ("Amount:", f"₹{values[2]:,.2f}"),
            ("Date:", values[3]),
            ("Payment Mode:", values[4])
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
            text="🖨️ Print",
            command=lambda: preview.destroy(),
            width=120,
            fg_color="#0277BD",
            font=ctk.CTkFont(size=14)
        ).pack(pady=30)

    def get_form_data(self):
        try:
            bill_id = self.entries["Bill ID"].get().strip()
            patient_id = self.entries["Patient ID"].get().strip()
            amount = self.entries["Amount"].get().strip()
            payment_mode = self.mode_var.get()
            bill_date = self.entries["Bill Date"].get().strip()

            if not all([bill_id, patient_id, amount, bill_date]) or payment_mode == "Select":
                messagebox.showwarning("Input Error", "Please fill in all fields.")
                return None

            amount = float(amount)
            return (bill_id, patient_id, amount, bill_date, payment_mode)
        except ValueError:
            messagebox.showerror("Error", "Charges must be valid numbers.")
            return None
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return None

    def clear_form(self):
        """Clear all form fields"""
        for entry in self.entries.values():
            if isinstance(entry, ctk.CTkEntry):
                entry.delete(0, "end")
        # reset option menus and default date
        try:
            self.mode_var.set("Select")
        except Exception:
            pass
        try:
            self.entries["Bill Date"].insert(0, datetime.now().strftime("%Y-%m-%d"))
        except Exception:
            pass

    def on_row_select(self, event):
        """Load selected row data into form"""
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0])["values"]
        fields = ["Bill ID", "Patient ID", "Amount", "Bill Date", "Payment Mode"]

        for i, key in enumerate(fields):
            if key == "Payment Mode":
                # Payment Mode is an OptionMenu backed by self.mode_var
                try:
                    self.mode_var.set(values[i])
                except Exception:
                    pass
            else:
                # regular entry fields
                try:
                    self.entries[key].delete(0, "end")
                    self.entries[key].insert(0, values[i])
                except Exception:
                    pass