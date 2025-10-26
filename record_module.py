import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
from db import DatabaseConnection


class RecordModule:
    def __init__(self, parent):
        # Main Frame
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title frame (title left, add button right)
        title_frame = ctk.CTkFrame(self.frame, corner_radius=0)
        title_frame.pack(fill="x", padx=10, pady=(10, 0))

        ctk.CTkLabel(
            title_frame,
            text="📋 Medical Records",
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
        # track current record columns (used to adapt to actual DB schema)
        self.records_columns = ["Record_No", "App_No", "P_ID", "Record_Date", "Record_Type", "Notes"]
        self.load_records()

    def create_form(self):
        """Create input fields matching `Records` table
        DDL: Records(Record_No, App_No, P_ID, Record_Date, Record_Type, Notes)
        """
        labels = ["Record No", "App No", "Patient ID", "Record Date", "Record Type", "Notes"]
        self.entries = {}

        for i, label_text in enumerate(labels):
            lbl = ctk.CTkLabel(self.form_frame, text=label_text, font=ctk.CTkFont(size=14))
            lbl.grid(row=i, column=0, padx=10, pady=6, sticky="e")

            if label_text == "Record Date":
                entry = ctk.CTkEntry(self.form_frame, width=250)
                entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
            elif label_text == "Notes":
                entry = ctk.CTkTextbox(self.form_frame, width=350, height=80)
            else:
                entry = ctk.CTkEntry(self.form_frame, width=250)

            entry.grid(row=i, column=1, padx=10, pady=6, sticky="w")
            self.entries[label_text] = entry

    def create_buttons(self):
        """Buttons for CRUD operations"""
        btn_frame = ctk.CTkFrame(self.frame)
        btn_frame.pack(pady=10)

        buttons = [
            ("✏️ Update", self.update_record, "#F9A825"),
            ("🗑️ Delete", self.delete_record, "#D32F2F"),
            ("🔄 Refresh", self.load_records, "#388E3C"),
            ("📄 View Details", self.view_details, "#0277BD"),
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
        """Create Treeview to show medical records list"""
        table_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Start with Records canonical columns; load_records may reconfigure tree to include appointment columns
        columns = ("Record_No", "App_No", "P_ID", "Record_Date", "Record_Type")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            width = 220 if col in ("Record_Type", "Record_No") else 120
            self.tree.column(col, width=width, anchor="center")

        # Add vertical scrollbar
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

    def load_records(self):
        """Load all medical record data from database"""
        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            # Try expected column set first
            # We'll attempt an enriched load: if an 'appointment' table exists, join and show its columns too
            try:
                # Detect appointment table existence
                ap_exists = False
                try:
                    cursor.execute("SHOW TABLES LIKE 'appointment'")
                    ap_exists = cursor.fetchone() is not None
                except Exception:
                    ap_exists = False

                # Base record columns to select
                rec_cols = ["Record_No", "App_No", "P_ID", "Record_Date", "Record_Type"]

                if ap_exists:
                    # Discover appointment columns
                    try:
                        cursor.execute("SHOW COLUMNS FROM appointment")
                        ap_cols_all = [c[0] for c in cursor.fetchall()]
                    except Exception:
                        ap_cols_all = []

                    # Choose a join key in appointment: prefer names with 'appointment' or ending with 'id' or containing 'id'
                    join_candidates = [c for c in ap_cols_all if 'appointment' in c.lower() or c.lower().endswith('_id') or c.lower().endswith('id')]
                    ap_join_col = join_candidates[0] if join_candidates else (ap_cols_all[0] if ap_cols_all else None)

                    # Choose a few appointment columns to show (avoid duplicating P_ID)
                    ap_display = []
                    for c in ap_cols_all:
                        if c.upper() in ("P_ID", "PID"):
                            continue
                        if c == ap_join_col:
                            # include join id as App_ID for clarity
                            ap_display.append(c)
                        else:
                            ap_display.append(c)
                        if len(ap_display) >= 4:
                            break

                    # Build select with join
                    if ap_join_col:
                        select_cols = ", ".join([f"mr.`{c}`" for c in rec_cols] + [f"ap.`{c}`" for c in ap_display])
                        query = f"SELECT {select_cols} FROM Records mr LEFT JOIN appointment ap ON mr.App_No = ap.`{ap_join_col}`"
                    else:
                        # fallback: just select records
                        query = "SELECT Record_No, App_No, P_ID, Record_Date, Record_Type FROM Records"
                else:
                    query = "SELECT Record_No, App_No, P_ID, Record_Date, Record_Type FROM Records"

                cursor.execute(query)
                records = cursor.fetchall()

                # If appointment columns were included, rebuild tree columns accordingly
                if ap_exists and ap_cols_all and ap_join_col:
                    display_columns = rec_cols + ap_display
                    # reconfigure tree
                    self.tree.config(columns=tuple(display_columns))
                    for col in display_columns:
                        self.tree.heading(col, text=col)
                        width = 200 if col == "Record_Type" or col in ap_display else 120
                        self.tree.column(col, width=width, anchor="center")
                    # store records_columns to reflect DB fields
                    self.records_columns = display_columns
                else:
                    # ensure tree matches rec_cols
                    self.tree.config(columns=tuple(rec_cols))
                    for col in rec_cols:
                        self.tree.heading(col, text=col)
                        self.tree.column(col, width=120, anchor="center")
                    self.records_columns = rec_cols

                # clear and insert
                for item in self.tree.get_children():
                    self.tree.delete(item)

                for row in records:
                    row_list = list(row)
                    # truncate long text for display
                    for i, val in enumerate(row_list):
                        if isinstance(val, str) and len(val) > 200:
                            row_list[i] = val[:197] + '...'
                    self.tree.insert("", "end", values=tuple(row_list))
                return
            except Exception:
                # fall back to metadata-driven select below
                pass

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load records:\n{e}")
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
        """Save the medical record data"""
        self.add_record()
        # ensure form closes after save
        self.show_form = True
        self.toggle_add_form()

    def add_record(self):
        data = self.get_form_data()
        if not data:
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Insert into Records: Record_No, App_No, P_ID, Record_Date, Record_Type, Notes
            query = "INSERT INTO Records (Record_No, App_No, P_ID, Record_Date, Record_Type, Notes) VALUES (%s, %s, %s, %s, %s, %s)"
            record_no, app_no, patient_id, record_date, record_type, notes = data
            cursor.execute(query, (record_no, app_no, patient_id, record_date, record_type, notes))
            conn.commit()
            messagebox.showinfo("Success", "Medical record added successfully!")
            self.load_records()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add record:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def update_record(self):
        data = self.get_form_data()
        if not data:
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Update Records table
            query = "UPDATE Records SET App_No=%s, P_ID=%s, Record_Date=%s, Record_Type=%s, Notes=%s WHERE Record_No=%s"
            # data: (record_no, app_no, patient_id, record_date, record_type, notes)
            record_no, app_no, patient_id, record_date, record_type, notes = data
            cursor.execute(query, (app_no, patient_id, record_date, record_type, notes, record_no))
            conn.commit()
            messagebox.showinfo("Success", "Medical record updated successfully!")
            self.load_records()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update record:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def delete_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select", "Please select a record to delete.")
            return

        record_id = self.tree.item(selected[0])["values"][0]
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete Record {record_id}?"):
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # delete by primary column detected in current schema
            primary_col = self.records_columns[0] if hasattr(self, 'records_columns') and self.records_columns else 'Record_No'
            cursor.execute(f"DELETE FROM Records WHERE {primary_col} = %s", (record_id,))
            conn.commit()
            messagebox.showinfo("Success", "Medical record deleted successfully!")
            self.load_records()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete record:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def view_details(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select", "Please select a record to view details.")
            return

        record_id = self.tree.item(selected[0])["values"][0]

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        record = None
        try:
            # Determine actual column names for patient FK and appointment id in Records
            record_pk = (self.records_columns[0] if hasattr(self, 'records_columns') and self.records_columns else 'Record_No')
            # Try to find patient column in known variants
            possible_patient_cols = ['P_ID', 'PID', 'Patient_ID', 'PatientId', 'patient_id']
            patient_col = None
            app_col = None
            if hasattr(self, 'records_columns') and self.records_columns:
                lower_map = {c.upper(): c for c in self.records_columns}
                for pc in possible_patient_cols:
                    if pc.upper() in lower_map:
                        patient_col = lower_map[pc.upper()]
                        break
                # appointment column variants
                for ac in ['App_No', 'AppNo', 'Appointment_ID', 'AppointmentId']:
                    if ac.upper() in lower_map:
                        app_col = lower_map[ac.upper()]
                        break

            # If not discovered yet, inspect DB columns directly
            if not patient_col or not app_col:
                try:
                    cursor.execute("SHOW COLUMNS FROM Records")
                    cols = [r[0] for r in cursor.fetchall()]
                    for pc in possible_patient_cols:
                        for c in cols:
                            if c.lower() == pc.lower():
                                patient_col = c
                                break
                        if patient_col:
                            break
                    for ac in ['App_No', 'AppNo', 'Appointment_ID', 'AppointmentId']:
                        for c in cols:
                            if c.lower() == ac.lower():
                                app_col = c
                                break
                        if app_col:
                            break
                except Exception:
                    # If we cannot inspect columns, continue with defaults
                    pass

            # Build enriched join using the discovered column names (fall back to P_ID/App_No if missing)
            patient_col_q = patient_col or 'P_ID'
            app_col_q = app_col or 'App_No'

            # Use backticks on identifiers to be safe
            query = f"""
            SELECT
                mr.`{record_pk}`, mr.`{app_col_q}` as App_No, mr.`{patient_col_q}` as P_ID, p.Name as Patient_Name,
                mr.Record_Date, mr.Record_Type, mr.Notes,
                c.Consult_ID, c.E_ID AS Doctor_E_ID, de.Name AS Doctor_Name, c.Consult_Date, c.Consult_Time, c.Diagnosis,
                g.Nurse_ID AS Nurse_E_ID, ne.Name AS Nurse_Name, g.Shift_Start, g.Shift_End
            FROM Records mr
            LEFT JOIN Patient p ON mr.`{patient_col_q}` = p.P_ID
            LEFT JOIN Consults c ON mr.`{app_col_q}` = c.Consult_ID
            LEFT JOIN Doctor d ON c.E_ID = d.E_ID
            LEFT JOIN Employee de ON d.E_ID = de.E_ID
            LEFT JOIN Governs g ON g.Doctor_ID = d.E_ID AND g.Shift_Date = c.Consult_Date
            LEFT JOIN Employee ne ON g.Nurse_ID = ne.E_ID
            WHERE mr.`{record_pk}` = %s
            """

            cursor.execute(query, (record_id,))
            record = cursor.fetchone()

            if not record:
                # Fallback: try simpler patient-only join using discovered patient column
                q2 = f"SELECT mr.`{record_pk}`, mr.`{app_col_q}` as App_No, mr.`{patient_col_q}` as P_ID, p.Name as Patient_Name, mr.Record_Date, mr.Record_Type, mr.Notes FROM Records mr LEFT JOIN Patient p ON mr.`{patient_col_q}` = p.P_ID WHERE mr.`{record_pk}` = %s"
                cursor.execute(q2, (record_id,))
                record = cursor.fetchone()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load record details:\n{e}")
            DatabaseConnection.close_connection(conn)
            return

        if not record:
            messagebox.showerror("Error", "Record not found!")
            DatabaseConnection.close_connection(conn)
            return

        # Create details window
        details = ctk.CTkToplevel()
        details.title("Medical Record Details")
        details.geometry("900x700")

        # Content frame
        content = ctk.CTkScrollableFrame(details)
        content.pack(fill="both", expand=True, padx=24, pady=16)

        # Header
        ctk.CTkLabel(content, text="CITY HOSPITAL", font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(16,4))
        ctk.CTkLabel(content, text="MEDICAL RECORD", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(0,12))

        # Build a clear info layout with the enriched fields
        # record tuple ordering (if enriched query succeeded):
        # 0 Record_No,1 App_No,2 P_ID,3 Patient_Name,4 Record_Date,5 Record_Type,6 Notes,
        # 7 Consult_ID,8 Doctor_E_ID,9 Doctor_Name,10 Consult_Date,11 Consult_Time,12 Diagnosis,
        # 13 Nurse_E_ID,14 Nurse_Name,15 Shift_Start,16 Shift_End

        def add_kv_row(parent, key, val, wide_text=False):
            row = ctk.CTkFrame(parent)
            row.pack(fill="x", pady=6, padx=6)
            ctk.CTkLabel(row, text=f"{key}:", font=ctk.CTkFont(size=13, weight="bold"), width=140).pack(side="left", padx=8)
            if wide_text:
                txt = ctk.CTkTextbox(row, width=560, height=100)
                txt.pack(side="left", padx=8)
                txt.insert("1.0", val if val else "")
                txt.configure(state="disabled")
            else:
                ctk.CTkLabel(row, text=str(val) if val else "N/A", font=ctk.CTkFont(size=13)).pack(side="left", padx=8)

        # Basic info
        add_kv_row(content, "Record No", record[0])
        add_kv_row(content, "Appointment No", record[1])
        add_kv_row(content, "Patient ID", record[2])
        add_kv_row(content, "Patient Name", record[3] if len(record) > 3 else None)
        add_kv_row(content, "Record Date", record[4] if len(record) > 4 else None)
        add_kv_row(content, "Record Type", record[5] if len(record) > 5 else None)

        # Doctor / Consult info
        doctor_name = record[9] if len(record) > 9 else None
        consult_date = record[10] if len(record) > 10 else None
        consult_time = record[11] if len(record) > 11 else None
        diagnosis = record[12] if len(record) > 12 else None

        add_kv_row(content, "Doctor (attended)", doctor_name)
        add_kv_row(content, "Consult Date", consult_date)
        add_kv_row(content, "Consult Time", consult_time)
        add_kv_row(content, "Reason / Diagnosis", diagnosis, wide_text=True)

        # Nurse and timings from Governs (if available)
        nurse_name = record[14] if len(record) > 14 else None
        shift_start = record[15] if len(record) > 15 else None
        shift_end = record[16] if len(record) > 16 else None

        add_kv_row(content, "Nurse (on shift)", nurse_name)
        add_kv_row(content, "Shift Start", shift_start)
        add_kv_row(content, "Shift End", shift_end)

        # Notes (record notes)
        notes = record[6] if len(record) > 6 else None
        add_kv_row(content, "Notes", notes, wide_text=True)

        # Print / Close button
        ctk.CTkButton(content, text="Close", command=details.destroy, width=120, fg_color="#0277BD", font=ctk.CTkFont(size=14)).pack(pady=20)

        DatabaseConnection.close_connection(conn)

    def get_form_data(self):
        try:
            record_no = self.entries["Record No"].get().strip()
            app_no = self.entries["App No"].get().strip()
            patient_id = self.entries["Patient ID"].get().strip()
            record_date = self.entries["Record Date"].get().strip()
            record_type = self.entries["Record Type"].get().strip()
            notes = self.entries["Notes"].get("1.0", "end-1c").strip()

            if not all([record_no, patient_id, record_date, record_type]):
                messagebox.showwarning("Input Error", "Please fill in all required fields (Record No, Patient ID, Record Date, Record Type).")
                return None

            return (record_no, app_no, patient_id, record_date, record_type, notes)
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return None

    def clear_form(self):
        """Clear all form fields"""
        for key, entry in self.entries.items():
            if isinstance(entry, ctk.CTkTextbox):
                entry.delete("1.0", "end")
            else:
                entry.delete(0, "end")
                if key == "Record Date":
                    entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

    def on_row_select(self, event):
        """Load selected row data into form"""
        selected = self.tree.selection()
        if not selected:
            return

        record_id = self.tree.item(selected[0])["values"][0]

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Determine columns similar to view_details (respect actual schema)
            record_pk = (self.records_columns[0] if hasattr(self, 'records_columns') and self.records_columns else 'Record_No')
            possible_patient_cols = ['P_ID', 'PID', 'Patient_ID', 'PatientId', 'patient_id']
            patient_col = None
            app_col = None
            if hasattr(self, 'records_columns') and self.records_columns:
                upper_map = {c.upper(): c for c in self.records_columns}
                for pc in possible_patient_cols:
                    if pc.upper() in upper_map:
                        patient_col = upper_map[pc.upper()]
                        break
                for ac in ['App_No', 'AppNo', 'Appointment_ID', 'AppointmentId']:
                    if ac.upper() in upper_map:
                        app_col = upper_map[ac.upper()]
                        break

            if not patient_col or not app_col:
                try:
                    cursor.execute("SHOW COLUMNS FROM Records")
                    cols = [r[0] for r in cursor.fetchall()]
                    for pc in possible_patient_cols:
                        for c in cols:
                            if c.lower() == pc.lower():
                                patient_col = c
                                break
                        if patient_col:
                            break
                    for ac in ['App_No', 'AppNo', 'Appointment_ID', 'AppointmentId']:
                        for c in cols:
                            if c.lower() == ac.lower():
                                app_col = c
                                break
                        if app_col:
                            break
                except Exception:
                    pass

            patient_col_q = patient_col or 'P_ID'
            app_col_q = app_col or 'App_No'

            select_cols = [f"`{record_pk}`", f"`{app_col_q}`", f"`{patient_col_q}`", "Record_Date", "Record_Type", "Notes"]
            q = f"SELECT {', '.join(select_cols)} FROM Records WHERE `{record_pk}` = %s"
            cursor.execute(q, (record_id,))
            record = cursor.fetchone()

            if record:
                # map columns returned -> indices
                cols = [d[0] for d in cursor.description]
                # Clear form first
                self.clear_form()

                # Mapping of form field to possible DB column names
                field_to_cols = {
                    'Record No': record_pk,
                    'App No': app_col_q,
                    'Patient ID': patient_col_q,
                    'Record Date': 'Record_Date',
                    'Record Type': 'Record_Type',
                    'Notes': 'Notes'
                }

                for field, colname in field_to_cols.items():
                    try:
                        if colname in cols:
                            idx = cols.index(colname)
                            val = record[idx]
                            if isinstance(self.entries[field], ctk.CTkTextbox):
                                if val:
                                    self.entries[field].insert('1.0', val)
                            else:
                                if val is not None:
                                    self.entries[field].insert(0, val)
                    except Exception:
                        # ignore individual field failures
                        pass

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load record details:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)
