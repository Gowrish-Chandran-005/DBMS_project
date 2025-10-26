# patient_module.py
# -----------------------------------------------
# Patient Management Module for Hospital System
# Author: Gowrish & Team
# -----------------------------------------------

import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
from db import DatabaseConnection


class PatientModule:
    """Handles the Patient Management section"""

    def __init__(self, parent):
        # Main Frame
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title frame (title left, add button right)
        title_frame = ctk.CTkFrame(self.frame, corner_radius=0)
        title_frame.pack(fill="x", padx=10, pady=(10, 0))

        ctk.CTkLabel(
            title_frame,
            text="👤 Patient Management",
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

        # Action buttons (Save / Cancel) for the collapsible form
        self.form_actions = ctk.CTkFrame(self.form_frame)
        # place action buttons directly after the created input rows so they're visible without scrolling too far
        try:
            rows_count = len(self.entries)
        except Exception:
            rows_count = 8
        self.form_actions.grid(row=rows_count + 1, column=0, columnspan=2, pady=8)
        ctk.CTkButton(self.form_actions, text="Save", command=self.on_save_click, fg_color="#1976D2").grid(row=0, column=0, padx=8)
        ctk.CTkButton(self.form_actions, text="Cancel", command=self.toggle_add_form, fg_color="#9E9E9E").grid(row=0, column=1, padx=8)

        # Top-level control buttons (Refresh, Update, Delete) below the table
        self.create_buttons()

        # Load data
        self.load_patients()

    def toggle_add_form(self):
        """Toggle visibility of the add/edit form"""
        self.show_form = not self.show_form
        if self.show_form:
            self.form_frame.pack(fill="x", padx=20, pady=10)
            self.clear_form()
        else:
            self.form_frame.pack_forget()

    def on_save_click(self):
        """Handle save button click - Add or Update patient"""
        if not hasattr(self, 'selected_id'):
            # No patient selected = Add new
            self.add_patient()
        else:
            # Patient selected = Update
            self.update_patient()
        self.toggle_add_form()

    # ============================================================
    # 🔹 FORM
    # ============================================================
    def create_form(self):
        """Create input fields for patient details. Matches schema: P_ID, Name, Gender, DOB, Mob_No, Address_ID, R_ID"""
        # Two-column layout: left side basic patient info, right side address + room
        left_labels = ["Patient ID", "Name", "Gender", "DOB (YYYY-MM-DD)", "Mobile No"]
        right_labels = ["Address Line", "City", "State", "Pin_no", "Room"]
        self.entries = {}

        rows = max(len(left_labels), len(right_labels))
        for i in range(rows):
            # Left column
            if i < len(left_labels):
                label_text = left_labels[i]
                lbl = ctk.CTkLabel(self.form_frame, text=label_text, font=ctk.CTkFont(size=14))
                lbl.grid(row=i, column=0, padx=10, pady=6, sticky="e")

                if label_text == "Gender":
                    self.gender_var = ctk.StringVar(value="Select")
                    widget = ctk.CTkOptionMenu(self.form_frame, variable=self.gender_var, values=["Male", "Female", "Other"]) 
                elif label_text == "DOB (YYYY-MM-DD)":
                    widget = ctk.CTkEntry(self.form_frame, width=250)
                    widget.insert(0, datetime.now().strftime("%Y-%m-%d"))
                else:
                    widget = ctk.CTkEntry(self.form_frame, width=250)

                widget.grid(row=i, column=1, padx=10, pady=6, sticky="w")
                self.entries[label_text] = widget

            # Right column
            if i < len(right_labels):
                rlabel = right_labels[i]
                rlbl = ctk.CTkLabel(self.form_frame, text=rlabel, font=ctk.CTkFont(size=14))
                rlbl.grid(row=i, column=2, padx=20, pady=6, sticky="e")

                if rlabel == "Address Line":
                    rwidget = ctk.CTkEntry(self.form_frame, width=350)
                elif rlabel == "City":
                    rwidget = ctk.CTkEntry(self.form_frame, width=200)
                elif rlabel == "State":
                    rwidget = ctk.CTkEntry(self.form_frame, width=200)
                elif rlabel == "Pin_no":
                    rwidget = ctk.CTkEntry(self.form_frame, width=120)
                elif rlabel == "Room":
                    self.room_var = ctk.StringVar(value="Select")
                    rwidget = ctk.CTkOptionMenu(self.form_frame, variable=self.room_var, values=["Loading..."])
                else:
                    rwidget = ctk.CTkEntry(self.form_frame, width=250)

                rwidget.grid(row=i, column=3, padx=10, pady=6, sticky="w")
                self.entries[rlabel] = rwidget

        # After widgets created, populate rooms (addresses are entered inline now)
        self.load_rooms()

    # ============================================================
    # 🔹 BUTTONS
    # ============================================================
    def create_buttons(self):
        """Buttons for CRUD operations"""
        btn_frame = ctk.CTkFrame(self.frame)
        btn_frame.pack(pady=10)

        buttons = [
            ("✏️ Update", self.update_patient, "#F9A825"),
            ("🗑️ Delete", self.delete_patient, "#D32F2F"),
            ("🔄 Refresh", self.load_patients, "#388E3C"),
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

    # ============================================================
    # 🔹 TABLE
    # ============================================================
    def create_table(self):
        """Create Treeview to show patient list"""
        table_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        # Show Address and Room
        # Make heading font slightly larger and darker for better readability
        try:
            style = ttk.Style()
            # Heading font: slightly larger and bold; dark gray color
            style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), foreground="#222222")
        except Exception:
            # If styling fails (older ttk), ignore and continue
            pass

        columns = ("ID", "Name", "Gender", "DOB", "Mobile", "Address", "Room")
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

    def on_row_select(self, event=None):
        """Handle row selection in table"""
        selected = self.tree.selection()
        if not selected:
            return
        
        # Get the selected row's data
        row = self.tree.item(selected[0])["values"]
        if not row:
            return

        # Store selected ID for update operations
        self.selected_id = row[0]
        
        # Populate form fields
        field_names = ["Patient ID", "Name", "Gender", "DOB (YYYY-MM-DD)", "Mobile No"]
        for i, field in enumerate(field_names):
            if i < len(row):
                self.entries[field].delete(0, 'end')
                self.entries[field].insert(0, row[i])
                
        # Set gender
        if len(row) > 2:
            self.gender_var.set(row[2])

        # Find and set address from DB: fetch Address_ID from Patient and then Address row
        try:
            conn = DatabaseConnection.create_connection()
            if conn:
                cur = conn.cursor()
                cur.execute("SELECT Address_ID FROM Patient WHERE P_ID = %s", (self.selected_id,))
                res = cur.fetchone()
                if res and res[0]:
                    addr_id = res[0]
                    cur.execute("SELECT Address, City, State, Pin_no FROM Address WHERE Address_ID = %s", (addr_id,))
                    arow = cur.fetchone()
                    if arow:
                        # populate address fields
                        if "Address Line" in self.entries:
                            try:
                                self.entries["Address Line"].delete(0, 'end')
                                self.entries["Address Line"].insert(0, arow[0] if arow[0] else '')
                            except Exception:
                                pass
                        if "City" in self.entries:
                            try:
                                self.entries["City"].delete(0, 'end')
                                self.entries["City"].insert(0, arow[1] if arow[1] else '')
                            except Exception:
                                pass
                        if "State" in self.entries:
                            try:
                                self.entries["State"].delete(0, 'end')
                                self.entries["State"].insert(0, arow[2] if arow[2] else '')
                            except Exception:
                                pass
                        if "Pin_no" in self.entries:
                            try:
                                self.entries["Pin_no"].delete(0, 'end')
                                self.entries["Pin_no"].insert(0, arow[3] if arow[3] else '')
                            except Exception:
                                pass
                DatabaseConnection.close_connection(conn)
        except Exception:
            # ignore address-population failures to avoid breaking selection
            try:
                DatabaseConnection.close_connection(conn)
            except Exception:
                pass

        # Find and set room from display value
        if len(row) > 6 and row[6]:
            room_display = row[6]
            self.room_var.set(room_display)

    def load_addresses(self):
        """Load addresses from Address table and populate the Address OptionMenu."""
        conn = DatabaseConnection.create_connection()
        if not conn:
            # Set a fallback value
            try:
                self.entries["Address"].configure(values=["No addresses"])
            except Exception:
                pass
            return

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT Address_ID, Address, City, State, Pin_no FROM Address")
            rows = cursor.fetchall()

            values = ["Select"]
            self.address_map = {}
            for row in rows:
                aid = row[0]
                addr = row[1] or ''
                city = row[2] or ''
                state = row[3] or ''
                pin = row[4] or ''
                disp = f"{addr}, {city}, {state} - {pin}".strip().strip(',')
                values.append(disp)
                self.address_map[disp] = aid

            # Keep address_map for lookup in case other code expects it
            self.address_map = {}
            for row in rows:
                aid = row[0]
                addr = row[1] or ''
                city = row[2] or ''
                state = row[3] or ''
                pin = row[4] or ''
                disp = f"{addr}, {city}, {state} - {pin}".strip().strip(',')
                self.address_map[disp] = aid

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load addresses:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def load_rooms(self):
        """Load rooms from Rooms table and populate the Room OptionMenu."""
        conn = DatabaseConnection.create_connection()
        if not conn:
            try:
                self.entries["Room"].configure(values=["No rooms"])
            except Exception:
                pass
            return

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT R_ID, Type, Availability FROM Rooms WHERE Availability = 'Available'")
            rows = cursor.fetchall()

            values = ["Select"]
            self.room_map = {}
            for row in rows:
                rid = row[0]
                rtype = row[1] or ''
                avail = row[2] or ''
                disp = f"{rtype} (Room {rid}) - {avail}"
                values.append(disp)
                self.room_map[disp] = rid

            try:
                self.entries["Room"].configure(values=values)
            except Exception:
                pass

            if hasattr(self, 'room_var'):
                self.room_var.set("Select")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load rooms:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    # ============================================================
    # 🔹 LOAD DATA
    # ============================================================
    def load_patients(self):
        """Load all patient data from database"""
        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Join with Address and Rooms to display full information
            cursor.execute("""
                SELECT p.P_ID, p.Name, p.Gender, p.DOB, p.Mob_No,
                       CONCAT(IFNULL(a.Address,''), ' ', IFNULL(a.City,''), ' ', IFNULL(a.State,''), ' ', IFNULL(a.Pin_no,'')) as Address,
                       CONCAT(r.Type, ' - ', r.Availability) as Room
                FROM Patient p
                LEFT JOIN Address a ON p.Address_ID = a.Address_ID
                LEFT JOIN Rooms r ON p.R_ID = r.R_ID
            """)
            records = cursor.fetchall()

            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Insert new data
            for row in records:
                self.tree.insert("", "end", values=row)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load patients:\n{e}")

        finally:
            DatabaseConnection.close_connection(conn)

    # ============================================================
    # 🔹 CRUD OPERATIONS
    # ============================================================
    def add_patient(self):
        """Add new patient"""
        data = self.get_form_data()
        if not data:
            return

        # data: (p_id, name, gender, dob, mob, addr_line, city, state, pin, room_id)
        p_id, name, gender, dob, mob, addr_line, city, state, pin, room_id = data

        conn = DatabaseConnection.create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        try:
            # Insert address first and get Address_ID (use next integer id)
            try:
                cursor.execute("SELECT IFNULL(MAX(Address_ID),0)+1 FROM Address")
                new_addr_id = cursor.fetchone()[0]
            except Exception:
                # If Address table missing or query fails, raise
                raise

            cursor.execute("INSERT INTO Address (Address_ID, Address, City, State, Pin_no) VALUES (%s, %s, %s, %s, %s)",
                           (new_addr_id, addr_line, city, state, pin))

            # Insert patient with the new address id
            query = "INSERT INTO Patient (P_ID, Name, Gender, DOB, Mob_No, Address_ID, R_ID) VALUES (%s, %s, %s, %s, %s, %s, %s)"
            cursor.execute(query, (p_id, name, gender, dob, mob, new_addr_id, room_id))
            conn.commit()
            messagebox.showinfo("Success", "Patient added successfully!")
            self.load_patients()
            self.clear_form()
        except Exception as e:
            # If something failed, rollback and show error
            try:
                conn.rollback()
            except Exception:
                pass
            messagebox.showerror("Error", f"Failed to add patient:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def update_patient(self):
        """Update patient record"""
        data = self.get_form_data()
        if not data:
            return

        # data: (p_id, name, gender, dob, mob, addr_line, city, state, pin, room_id)
        p_id, name, gender, dob, mob, addr_line, city, state, pin, room_id = data

        conn = DatabaseConnection.create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        try:
            # Insert new address row (we keep history; updating address creates a new address row)
            cursor.execute("SELECT IFNULL(MAX(Address_ID),0)+1 FROM Address")
            new_addr_id = cursor.fetchone()[0]
            cursor.execute("INSERT INTO Address (Address_ID, Address, City, State, Pin_no) VALUES (%s, %s, %s, %s, %s)",
                           (new_addr_id, addr_line, city, state, pin))

            # Update patient to point to new address
            query = "UPDATE Patient SET Name=%s, Gender=%s, DOB=%s, Mob_No=%s, Address_ID=%s, R_ID=%s WHERE P_ID=%s"
            cursor.execute(query, (name, gender, dob, mob, new_addr_id, room_id, p_id))
            conn.commit()
            messagebox.showinfo("Success", "Patient updated successfully!")
            self.load_patients()
            self.clear_form()
        except Exception as e:
            try:
                conn.rollback()
            except Exception:
                pass
            messagebox.showerror("Error", f"Failed to update patient:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def delete_patient(self):
        """Delete selected patient"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select", "Please select a patient to delete.")
            return

        p_id = self.tree.item(selected[0])["values"][0]
        # Check for dependent rows in known tables
        conn = DatabaseConnection.create_connection()
        if not conn:
            return
        cursor = conn.cursor()

        dependent_tables = [
            ("Appointments", "appointment", "P_ID"),
            ("Consults", "Consults", "P_ID"),
            ("Test Reports", "Test_Report", "P_ID"),
            ("Records", "Records", "P_ID"),
            ("Bills", "Bills", "P_ID"),
            ("Room Assignments", "Room_Assignment", "P_ID"),
        ]

        deps_found = {}
        try:
            for label, table, col in dependent_tables:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM `{table}` WHERE `{col}` = %s", (p_id,))
                    cnt = cursor.fetchone()[0]
                    if cnt and int(cnt) > 0:
                        deps_found[label] = int(cnt)
                except Exception:
                    # ignore missing tables/columns
                    continue

            if deps_found:
                # Show a clear confirmation dialog listing dependent counts
                lines = [f"{k}: {v} row(s)" for k, v in deps_found.items()]
                msg = (f"Patient ID {p_id} has related data in other tables:\n\n" + "\n".join(lines) +
                       "\n\nYou can cancel to keep the related data, or confirm to delete the related rows AND the patient.\n(This is irreversible)")

                if not messagebox.askyesno("Confirm delete with dependencies", msg):
                    DatabaseConnection.close_connection(conn)
                    return

                # User confirmed: delete dependents first, then patient, inside a transaction
                try:
                    # Use autocommit=False to group deletes into a transaction. Some connectors already
                    # have a transaction in progress (from earlier selects), so calling start_transaction()
                    # can raise "Transaction already in progress". Setting autocommit to False
                    # around the delete block is safer and portable.
                    prev_autocommit = getattr(conn, 'autocommit', True)
                    try:
                        conn.autocommit = False
                    except Exception:
                        # if setting autocommit not supported, try start_transaction as a fallback
                        try:
                            if not getattr(conn, 'in_transaction', False):
                                conn.start_transaction()
                        except Exception:
                            pass

                    # Delete in safe order: child tables -> parent
                    for _, table, col in dependent_tables:
                        try:
                            cursor.execute(f"DELETE FROM `{table}` WHERE `{col}` = %s", (p_id,))
                        except Exception:
                            # ignore failures per-table (log would be useful)
                            pass

                    # Finally delete patient
                    cursor.execute("DELETE FROM Patient WHERE P_ID = %s", (p_id,))
                    conn.commit()
                    messagebox.showinfo("Deleted", "Patient and related data deleted successfully.")
                    self.load_patients()
                except Exception as e:
                    try:
                        conn.rollback()
                    except Exception:
                        pass
                    messagebox.showerror("Error", f"Failed to delete patient and dependencies:\n{e}")
                finally:
                    # restore autocommit
                    try:
                        conn.autocommit = prev_autocommit
                    except Exception:
                        pass
                    DatabaseConnection.close_connection(conn)
                return

            # No dependent rows found: proceed with simple delete
            if not messagebox.askyesno("Confirm", f"Are you sure you want to delete Patient ID {p_id}?"):
                DatabaseConnection.close_connection(conn)
                return

            try:
                cursor.execute("DELETE FROM Patient WHERE P_ID = %s", (p_id,))
                conn.commit()
                messagebox.showinfo("Deleted", "Patient deleted successfully!")
                self.load_patients()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete patient:\n{e}")
        finally:
            try:
                DatabaseConnection.close_connection(conn)
            except Exception:
                pass

    # ============================================================
    # 🔹 UTILITIES
    # ============================================================
    def get_form_data(self):
        """Retrieve data from form"""
        try:
            p_id = self.entries["Patient ID"].get().strip()
            name = self.entries["Name"].get().strip()
            gender = self.gender_var.get()
            dob = self.entries["DOB (YYYY-MM-DD)"].get().strip()
            mob = self.entries["Mobile No"].get().strip()

            # Address fields (entered inline)
            addr_line = self.entries["Address Line"].get().strip() if "Address Line" in self.entries else ''
            city = self.entries["City"].get().strip() if "City" in self.entries else ''
            state = self.entries["State"].get().strip() if "State" in self.entries else ''
            pin = self.entries["Pin_no"].get().strip() if "Pin_no" in self.entries else ''

            # Get room ID from selection
            room_display = self.room_var.get() if hasattr(self, 'room_var') else ''
            room_id = None
            if hasattr(self, 'room_map') and room_display and room_display != "Select":
                room_id = self.room_map.get(room_display)

            if not all([p_id, name, gender, dob, mob, addr_line, city, state, pin]) or not room_id:
                messagebox.showwarning("Input Error", "Please fill in all fields and select a room.")
                return None

            return (p_id, name, gender, dob, mob, addr_line, city, state, pin, room_id)
        except KeyError as e:
            messagebox.showerror("Error", f"Missing field: {e}")
            return None

    def clear_form(self):
        """Clear all entry fields"""
        for key, entry in self.entries.items():
            # CTkOptionMenu isn't cleared via delete; reset vars where needed
            if key == "Gender":
                self.gender_var.set("Select")
            elif key == "Address":
                if hasattr(self, 'address_var'):
                    self.address_var.set("Select")
            else:
                try:
                    entry.delete(0, "end")
                except Exception:
                    pass
        # reset room selection
        if hasattr(self, 'room_var'):
            self.room_var.set("Select")
        # reset address fields explicitly if present
        for k in ["Address Line", "City", "State", "Pin_no"]:
            if k in self.entries and k != "Gender":
                try:
                    self.entries[k].delete(0, 'end')
                except Exception:
                    pass

    def on_row_select(self, event):
        """Load selected row data into form"""
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0])["values"]
        # values: (P_ID, Name, Gender, DOB, Mob_No, Address_display)

        # Map table values into form fields
        try:
            self.entries["Patient ID"].delete(0, "end")
            self.entries["Patient ID"].insert(0, values[0])

            self.entries["Name"].delete(0, "end")
            self.entries["Name"].insert(0, values[1])

            # Gender
            if hasattr(self, 'gender_var'):
                self.gender_var.set(values[2] if values[2] else "Select")

            # DOB
            self.entries["DOB (YYYY-MM-DD)"].delete(0, "end")
            self.entries["DOB (YYYY-MM-DD)"].insert(0, values[3] if values[3] else "")

            # Mobile
            self.entries["Mobile No"].delete(0, "end")
            self.entries["Mobile No"].insert(0, values[4] if values[4] else "")

            # Address: set display string if present and map to var
            addr_display = values[5] if len(values) > 5 and values[5] else "Select"
            if hasattr(self, 'address_var'):
                # If address_map not available, just set display
                if hasattr(self, 'address_map') and addr_display in self.address_map:
                    self.address_var.set(addr_display)
                else:
                    # try to pick the closest matching key
                    found = None
                    if hasattr(self, 'address_map'):
                        for k in self.address_map.keys():
                            if addr_display and addr_display in k:
                                found = k
                                break
                    self.address_var.set(found if found else (addr_display if addr_display else "Select"))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to populate form:\n{e}")
