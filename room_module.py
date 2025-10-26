import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
from db import DatabaseConnection

class RoomModule:
    def __init__(self, parent):
        # Main Frame
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title frame (title left, add button right)
        title_frame = ctk.CTkFrame(self.frame, corner_radius=0)
        title_frame.pack(fill="x", padx=10, pady=(10, 0))

        ctk.CTkLabel(
            title_frame,
            text="🏥 Room Management",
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
        self.load_rooms()

    def create_form(self):
        """Create input fields for room details (match `Rooms` table)
        DB schema: Rooms(R_ID, Type, Capacity, Availability)
        """
        labels = ["Room ID", "Type", "Capacity", "Availability"]
        self.entries = {}

        for i, label_text in enumerate(labels):
            lbl = ctk.CTkLabel(self.form_frame, text=label_text, font=ctk.CTkFont(size=14))
            lbl.grid(row=i, column=0, padx=10, pady=6, sticky="e")

            if label_text == "Type":
                self.type_var = ctk.StringVar(value="Select")
                entry = ctk.CTkOptionMenu(
                    self.form_frame,
                    variable=self.type_var,
                    values=["General", "Semi-Private", "Private", "ICU", "NICU"]
                )
            elif label_text == "Availability":
                self.availability_var = ctk.StringVar(value="Select")
                entry = ctk.CTkOptionMenu(
                    self.form_frame,
                    variable=self.availability_var,
                    values=["True", "False"]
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
            ("✏️ Update", self.update_room, "#F9A825"),
            ("🗑️ Delete", self.delete_room, "#D32F2F"),
            ("🔄 Refresh", self.load_rooms, "#388E3C"),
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
        """Create Treeview to show room list"""
        table_frame = ctk.CTkFrame(self.frame, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("R_ID", "Type", "Capacity", "Availability")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")

        # Add vertical scrollbar
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

    def load_rooms(self):
        """Load all room data from database"""
        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Use the existing `Rooms` table defined in create_tables.sql
            cursor.execute("SELECT R_ID, Type, Capacity, Availability FROM Rooms")
            records = cursor.fetchall()

            for item in self.tree.get_children():
                self.tree.delete(item)

            for row in records:
                self.tree.insert("", "end", values=row)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load rooms:\n{e}")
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
        """Save the room data"""
        self.add_room()
        self.show_form = True
        self.toggle_add_form()

    def add_room(self):
        data = self.get_form_data()
        if not data:
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            query = """
                INSERT INTO Rooms (R_ID, Type, Capacity, Availability)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, data)
            conn.commit()
            messagebox.showinfo("Success", "Room added successfully!")
            self.load_rooms()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add room:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def update_room(self):
        data = self.get_form_data()
        if not data:
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            query = """
                UPDATE Rooms
                SET Type=%s, Capacity=%s, Availability=%s
                WHERE R_ID=%s
            """
            cursor.execute(query, data[1:] + (data[0],))
            conn.commit()
            messagebox.showinfo("Success", "Room updated successfully!")
            self.load_rooms()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update room:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def delete_room(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select", "Please select a room to delete.")
            return

        room_no = self.tree.item(selected[0])["values"][0]
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete Room {room_no}?"):
            return

        conn = DatabaseConnection.create_connection()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM Rooms WHERE R_ID = %s", (room_no,))
            conn.commit()
            messagebox.showinfo("Success", "Room deleted successfully!")
            self.load_rooms()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete room:\n{e}")
        finally:
            DatabaseConnection.close_connection(conn)

    def get_form_data(self):
        try:
            r_id = self.entries["Room ID"].get().strip()
            room_type = self.type_var.get()
            capacity = self.entries["Capacity"].get().strip()
            availability = self.availability_var.get()

            if not all([r_id, room_type, capacity]) or room_type == "Select" or availability == "Select":
                messagebox.showwarning("Input Error", "Please fill in all fields.")
                return None

            # Availability stored as BOOLEAN in DB; convert 'True'/'False' to 1/0
            avail_val = 1 if availability in ("True", "1", "Yes") else 0
            return (r_id, room_type, capacity, avail_val)
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return None

    def clear_form(self):
        """Clear all form fields"""
        for entry in self.entries.values():
            if isinstance(entry, ctk.CTkEntry):
                entry.delete(0, "end")
        self.type_var.set("Select")
        if hasattr(self, 'availability_var'):
            self.availability_var.set("Select")

    def on_row_select(self, event):
        """Load selected row data into form"""
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0])["values"]
        fields = ["Room ID", "Type", "Capacity", "Availability"]

        for i, key in enumerate(fields):
            if key == "Type":
                self.type_var.set(values[i])
            elif key == "Availability":
                if hasattr(self, 'availability_var'):
                    # convert 1/0 db value to string
                    val = values[i]
                    self.availability_var.set("True" if val in (1, '1', True) else "False")
            else:
                self.entries[key].delete(0, "end")
                self.entries[key].insert(0, values[i])