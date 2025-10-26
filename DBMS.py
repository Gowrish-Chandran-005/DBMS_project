"""
Hospital Management System - Main Application
GUI built using CustomTkinter
Author: Hospital Management Team (Improved by ChatGPT)
Date: October 2025
"""

import customtkinter as ctk
from tkinter import messagebox
import mysql.connector
from mysql.connector import Error
from datetime import datetime
import os
import sys

# Ensure current directory is in Python's module search path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# Global app configuration
ctk.set_appearance_mode("dark")   # Options: "dark", "light", "system"
ctk.set_default_color_theme("blue")


from db import DatabaseConnection

# ========================================================
# 🏥 MAIN APPLICATION CLASS
# ========================================================
class HospitalManagementSystem(ctk.CTk):
    """Main Hospital Management System Application"""

    def __init__(self):
        super().__init__()
        self.title("🏥 Hospital Management System")
        self.geometry("1400x800")
        self.resizable(True, True)

        # Track active section for navigation highlighting
        self.active_section = "home"
        self.nav_buttons = {}  # Store button references

        # Configure layout
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Sidebar + Main content area
        self.create_navigation_frame()
        self.create_main_frame()

        # Show default home page
        self.show_home()

    # ========================================================
    # 🔹 FRAME CREATION METHODS
    # ========================================================
    def create_navigation_frame(self):
        """Create and style the navigation sidebar"""
        self.nav_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.nav_frame.grid(row=0, column=0, sticky="nsew")
        self.nav_frame.grid_rowconfigure(10, weight=1)

        # Logo Section
        logo_label = ctk.CTkLabel(
            self.nav_frame,
            text="🏥 Hospital MS",
            font=ctk.CTkFont(size=26, weight="bold")
        )
        logo_label.grid(row=0, column=0, padx=20, pady=25)

        # Navigation button configurations
        nav_config = [
            ("🏠 Home", self.show_home, "home"),
            ("👤 Patients", self.show_patients, "patients"),
            ("🩺 Doctors", self.show_doctors, "doctors"),
            ("🧑‍⚕️ Nurses", self.show_nurses, "nurses"),
            ("🧑‍⚕️ Receptionist", self.show_receptionist, "receptionist"),
            ("🛏️ Rooms", self.show_rooms, "rooms"),
            ("💳 Bills", self.show_bills, "bills"),
            ("🧪 Tests", self.show_tests, "tests"),
            ("📁 Records", self.show_records, "records"),
            ("🔎 Search", self.show_search, "search"),
        ]

        # Create navigation buttons with selection state
        for i, (text, command, section) in enumerate(nav_config, start=1):
            btn = ctk.CTkButton(
                self.nav_frame,
                text=text,
                command=lambda cmd=command, sec=section: self.handle_nav_click(cmd, sec),
                width=180,
                height=38,
                corner_radius=10,
                font=ctk.CTkFont(size=14),
                fg_color="#1f538d" if section == self.active_section else "#1f1f1f"
            )
            btn.grid(row=i, column=0, padx=15, pady=6)
            self.nav_buttons[section] = btn

        # Exit Button
        ctk.CTkButton(
            self.nav_frame,
            text="❌ Exit",
            command=self.quit_confirmation,
            fg_color="#D32F2F",
            hover_color="#B71C1C",
            width=180,
            height=38,
            corner_radius=10
        ).grid(row=11, column=0, padx=15, pady=20)

    def create_main_frame(self):
        """Create the main content frame"""
        self.main_frame = ctk.CTkFrame(self, corner_radius=10)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

    # ========================================================
    # ⚙️ CORE FUNCTIONALITIES
    # ========================================================
    def clear_main_frame(self):
        """Clear all widgets from the main content area"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def handle_nav_click(self, command, section):
        """Handle navigation button clicks and update selection state"""
        # Update button colors
        if self.active_section in self.nav_buttons:
            self.nav_buttons[self.active_section].configure(fg_color="#1f1f1f")
        
        self.active_section = section
        if section in self.nav_buttons:
            self.nav_buttons[section].configure(fg_color="#1f538d")
        
        # Execute the navigation command
        command()

    def quit_confirmation(self):
        """Ask before exiting the application"""
        if messagebox.askyesno("Exit Confirmation", "Are you sure you want to exit?"):
            self.quit()

    # ========================================================
    # 🏡 DASHBOARD (HOME PAGE)
    # ========================================================
    def show_home(self):
        """Display the main dashboard"""
        self.clear_main_frame()
        
        # Update navigation state
        if hasattr(self, 'nav_buttons') and self.active_section in self.nav_buttons:
            self.nav_buttons[self.active_section].configure(fg_color="#1f1f1f")
        self.active_section = "home"
        if hasattr(self, 'nav_buttons') and "home" in self.nav_buttons:
            self.nav_buttons["home"].configure(fg_color="#1f538d")

        # Title
        ctk.CTkLabel(
            self.main_frame,
            text="📊 Hospital Management Dashboard",
            font=ctk.CTkFont(size=32, weight="bold")
        ).pack(pady=25)

    # ========================================================
    # 👇 NAVIGATION METHODS (MODULE LOADING)
    # ========================================================
    def show_patients(self):
        self.load_module("patient_module", "PatientModule")

    def show_doctors(self):
        self.load_module("doctor_module", "DoctorModule")

    def show_nurses(self):
        self.load_module("nurse_module", "NurseModule")

    def show_rooms(self):
        self.load_module("room_module", "RoomModule")

    def show_bills(self):
        self.load_module("bill_module", "BillModule")

    def show_tests(self):
        self.load_module("test_module", "TestModule")

    def show_records(self):
        self.load_module("record_module", "RecordModule")

    def show_search(self):
        self.load_module("search_module", "SearchModule")
    def show_receptionist(self):
        self.load_module("receptionist_module", "ReceptionistModule")

    # ========================================================
    # 🧩 HELPER FOR MODULE LOADING
    # ========================================================
    def load_module(self, module_name, class_name):
        """Generic dynamic import for each module using importlib"""
        import importlib
        
        self.clear_main_frame()
        try:
            print(f"🔄 Loading {class_name} from {module_name}...")
            module = importlib.import_module(module_name)
            cls = getattr(module, class_name)
            cls(self.main_frame)
            print(f"✅ {class_name} loaded successfully!")
        except ModuleNotFoundError:
            messagebox.showerror("Module Error", f"Module '{module_name}' not found.")
        except Exception as e:
            messagebox.showerror("Error", f"Error loading {class_name}:\n{e}")


# ========================================================
# 🚀 APP ENTRY POINT
# ========================================================
if __name__ == "__main__":
    app = HospitalManagementSystem()
    app.mainloop()
