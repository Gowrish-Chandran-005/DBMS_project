import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
from db import DatabaseConnection

class SearchModule:
    def __init__(self, parent):
        # Main Frame
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title frame
        title_frame = ctk.CTkFrame(self.frame, corner_radius=0)
        title_frame.pack(fill="x", padx=10, pady=(10, 0))

        ctk.CTkLabel(
            title_frame,
            text="🔍 Advanced Search",
            font=ctk.CTkFont(size=28, weight="bold")
        ).pack(side="left", pady=10)

        # Search Panel
        self.create_search_panel()

        # Results Table
        self.create_results_table()

        # Initial state
        self.category_var.set("Patient")
        self.update_search_fields()

    def create_search_panel(self):
        """Create the search interface"""
        # Search panel frame
        search_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        search_frame.pack(fill="x", padx=20, pady=10)

        # Category selection
        category_frame = ctk.CTkFrame(search_frame)
        category_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            category_frame,
            text="Search Category:",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=10)

        self.category_var = ctk.StringVar(value="Patient")
        categories = ["Patient", "Doctor", "Nurse", "Room", "Test", "Bill", "Medical Record"]
        
        for cat in categories:
            ctk.CTkRadioButton(
                category_frame,
                text=cat,
                variable=self.category_var,
                value=cat,
                command=self.update_search_fields
            ).pack(side="left", padx=10)

        # Dynamic search fields frame
        self.fields_frame = ctk.CTkFrame(search_frame)
        self.fields_frame.pack(fill="x", padx=20, pady=10)

        # Search button
        ctk.CTkButton(
            search_frame,
            text="🔍 Search",
            command=self.perform_search,
            width=120,
            fg_color="#1976D2",
            font=ctk.CTkFont(size=14)
        ).pack(pady=10)

    def update_search_fields(self):
        """Update search fields based on selected category"""
        # Clear existing fields
        for widget in self.fields_frame.winfo_children():
            widget.destroy()

        self.search_entries = {}
        category = self.category_var.get()

        # Define fields for each category
        fields = {
            "Patient": ["P_ID", "Name", "Age", "Gender", "Mobile", "Address"],
            # Match actual DB schema: use E_ID (Employee ID), Dept and Mob_No
            "Doctor": ["E_ID", "Name", "Dept", "Mob_No"],
            # Nurse table stores only E_ID (Employee) - search by Employee fields
            "Nurse": ["E_ID", "Name", "Mob_No"],
            # Rooms table uses R_ID, Type, Capacity, Availability
            "Room": ["R_ID", "Type", "Capacity", "Availability"],
            "Test": ["Test_ID", "Patient_ID", "Test_Name", "Department", "Status"],
            "Bill": ["Bill_No", "Patient_ID", "Bill_Date", "Status"],
            "Medical Record": ["Record_ID", "Patient_ID", "Doctor_ID", "Visit_Date"]
        }

        # Create search fields
        for i, field in enumerate(fields[category]):
            row_frame = ctk.CTkFrame(self.fields_frame)
            row_frame.pack(fill="x", pady=2)

            ctk.CTkLabel(
                row_frame,
                text=f"{field}:",
                width=120,
                font=ctk.CTkFont(size=14)
            ).pack(side="left", padx=10)

            entry = ctk.CTkEntry(row_frame, width=200)
            entry.pack(side="left", padx=10)
            self.search_entries[field] = entry

    def create_results_table(self):
        """Create table for search results"""
        results_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        results_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Results label
        self.results_label = ctk.CTkLabel(
            results_frame,
            text="Search Results",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.results_label.pack(pady=10)

        # Table frame
        table_frame = ctk.CTkFrame(results_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Treeview
        self.tree = ttk.Treeview(table_frame, show="headings")

        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        # Grid layout
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        # Configure grid weights
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Action buttons
        btn_frame = ctk.CTkFrame(results_frame)
        btn_frame.pack(pady=10)

        ctk.CTkButton(
            btn_frame,
            text="🔄 Clear Results",
            command=self.clear_results,
            width=120,
            fg_color="#9E9E9E",
            font=ctk.CTkFont(size=14)
        ).grid(row=0, column=0, padx=10)

        ctk.CTkButton(
            btn_frame,
            text="📋 Export Results",
            command=self.export_results,
            width=120,
            fg_color="#388E3C",
            font=ctk.CTkFont(size=14)
        ).grid(row=0, column=1, padx=10)

    def perform_search(self):
        """Execute search based on selected category and criteria"""
        category = self.category_var.get()
        search_criteria = {
            field: entry.get().strip()
            for field, entry in self.search_entries.items()
            if entry.get().strip()
        }

        if not search_criteria:
            messagebox.showwarning("Search", "Please enter at least one search criterion.")
            return

        # Clear existing results
        for col in self.tree["columns"]:
            self.tree.heading(col, text="")
        self.tree.delete(*self.tree.get_children())

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Build query based on category
            query = self.build_search_query(category, search_criteria)
            if not query:
                return

            cursor.execute(*query)
            results = cursor.fetchall()

            if not results:
                self.results_label.configure(text="No results found")
                return

            # Update table
            self.update_results_table(cursor.description, results)
            self.results_label.configure(text=f"Found {len(results)} result(s)")

        except Exception as e:
            messagebox.showerror("Error", f"Search failed:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def build_search_query(self, category, criteria):
        """Build SQL query based on search category and criteria"""
        table_map = {
            "Patient": "Patient",
            "Doctor": "Doctor",
            "Nurse": "Nurse",
            "Room": "Room",
            "Test": "Test",
            "Bill": "Bill",
            "Medical Record": "Medical_Record"
        }

        table = table_map[category]
        conditions = []
        values = []

        for field, value in criteria.items():
            if value:
                # Handle different field types
                if field in ["Age", "Floor", "Room_No"]:
                    try:
                        int(value)
                        conditions.append(f"{field} = %s")
                    except ValueError:
                        messagebox.showwarning("Invalid Input", 
                            f"{field} must be a number.")
                        return None
                else:
                    conditions.append(f"{field} LIKE %s")
                    value = f"%{value}%"
                values.append(value)

        query = f"SELECT * FROM {table}"
        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        return (query, tuple(values))

    def update_results_table(self, description, results):
        """Update the results table with search results"""
        # Configure columns
        columns = [desc[0] for desc in description]
        self.tree["columns"] = columns

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")

        # Add data
        for row in results:
            self.tree.insert("", "end", values=row)

    def clear_results(self):
        """Clear the search results"""
        self.tree.delete(*self.tree.get_children())
        self.results_label.configure(text="Search Results")
        
        # Clear search fields
        for entry in self.search_entries.values():
            entry.delete(0, "end")

    def export_results(self):
        """Export search results to a CSV file"""
        if not self.tree.get_children():
            messagebox.showwarning("Export", "No results to export.")
            return

        try:
            import csv
            from tkinter import filedialog
            
            # Get file path
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                title="Export Results"
            )

            if not file_path:
                return

            # Write to CSV
            with open(file_path, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write headers
                headers = [self.tree.heading(col)["text"] 
                          for col in self.tree["columns"]]
                writer.writerow(headers)

                # Write data
                for item in self.tree.get_children():
                    row = self.tree.item(item)["values"]
                    writer.writerow(row)

            messagebox.showinfo("Export", 
                "Results exported successfully!")

        except Exception as e:
            messagebox.showerror("Error", 
                f"Failed to export results:\n{e}")