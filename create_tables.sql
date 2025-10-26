-- Drop tables if they exist (in reverse order of dependencies)
DROP TABLE IF EXISTS Maintains;
DROP TABLE IF EXISTS Governs;
DROP TABLE IF EXISTS Consults;
DROP TABLE IF EXISTS Records;
DROP TABLE IF EXISTS Test_Report;
DROP TABLE IF EXISTS Bills;
DROP TABLE IF EXISTS Room_Assignment;
DROP TABLE IF EXISTS Rooms;
DROP TABLE IF EXISTS Receptionist;
DROP TABLE IF EXISTS Nurse;
DROP TABLE IF EXISTS Doctor;
DROP TABLE IF EXISTS Employee;
DROP TABLE IF EXISTS Patient;
DROP TABLE IF EXISTS Address;

-- Create tables in order of dependencies

-- Address table (referenced by Patient and Employee)
CREATE TABLE Address (
    Address_ID INT PRIMARY KEY,
    Address VARCHAR(100),
    City VARCHAR(50),
    State VARCHAR(50),
    Pin_no VARCHAR(10)
);

-- Patient table
CREATE TABLE Patient (
    P_ID VARCHAR(10) PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Gender ENUM('Male', 'Female', 'Other'),
    DOB DATE,
    Mob_No VARCHAR(15),
    Address_ID INT,
    FOREIGN KEY (Address_ID) REFERENCES Address(Address_ID)
);

-- Employee base table
CREATE TABLE Employee (
    E_ID VARCHAR(10) PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Mob_No VARCHAR(15),
    Salary DECIMAL(10,2),
    Sex ENUM('Male', 'Female', 'Other'),
    Address_ID INT,
    FOREIGN KEY (Address_ID) REFERENCES Address(Address_ID)
);

-- Doctor specialization
CREATE TABLE Doctor (
    E_ID VARCHAR(10) PRIMARY KEY,
    Dept VARCHAR(50),
    Qualification VARCHAR(100),
    FOREIGN KEY (E_ID) REFERENCES Employee(E_ID)
);

-- Nurse specialization
CREATE TABLE Nurse (
    E_ID VARCHAR(10) PRIMARY KEY,
    FOREIGN KEY (E_ID) REFERENCES Employee(E_ID)
);

-- Receptionist specialization
CREATE TABLE Receptionist (
    E_ID VARCHAR(10) PRIMARY KEY,
    FOREIGN KEY (E_ID) REFERENCES Employee(E_ID)
);

-- Rooms table
CREATE TABLE Rooms (
    R_ID VARCHAR(10) PRIMARY KEY,
    Type VARCHAR(50),
    Capacity INT,
    Availability BOOLEAN
);

-- Room Assignment with history
CREATE TABLE Room_Assignment (
    Assignment_ID VARCHAR(10) PRIMARY KEY,
    P_ID VARCHAR(10),
    R_ID VARCHAR(10),
    Admit_Date DATE,
    Discharge_Date DATE,
    Is_Current BOOLEAN,
    FOREIGN KEY (P_ID) REFERENCES Patient(P_ID),
    FOREIGN KEY (R_ID) REFERENCES Rooms(R_ID)
);

-- Bills
CREATE TABLE Bills (
    B_ID VARCHAR(10) PRIMARY KEY,
    Amount DECIMAL(10,2),
    Payment_Status ENUM('Pending', 'Paid', 'Partially Paid'),
    Payment_Date DATE,
    P_ID VARCHAR(10),
    FOREIGN KEY (P_ID) REFERENCES Patient(P_ID)
);

-- Test Reports
CREATE TABLE Test_Report (
    Test_ID VARCHAR(10) PRIMARY KEY,
    Test_Type VARCHAR(50),
    Result TEXT,
    Test_Date DATE,
    P_ID VARCHAR(10),
    R_ID VARCHAR(10),
    FOREIGN KEY (P_ID) REFERENCES Patient(P_ID),
    FOREIGN KEY (R_ID) REFERENCES Rooms(R_ID)
);

-- Medical Records
CREATE TABLE Records (
    Record_No VARCHAR(10) PRIMARY KEY,
    App_No VARCHAR(10),
    P_ID VARCHAR(10),
    Record_Date DATE,
    Record_Type VARCHAR(50),
    Notes TEXT,
    FOREIGN KEY (P_ID) REFERENCES Patient(P_ID)
);

-- Doctor-Patient Consultations
CREATE TABLE Consults (
    Consult_ID VARCHAR(10) PRIMARY KEY,
    P_ID VARCHAR(10),
    E_ID VARCHAR(10),
    Consult_Date DATE,
    Consult_Time TIME,
    Diagnosis TEXT,
    Notes TEXT,
    FOREIGN KEY (P_ID) REFERENCES Patient(P_ID),
    FOREIGN KEY (E_ID) REFERENCES Doctor(E_ID)
);

-- Room Governance (Doctor-Nurse assignments to rooms)
CREATE TABLE Governs (
    Assignment_ID VARCHAR(10) PRIMARY KEY,
    Doctor_ID VARCHAR(10),
    Nurse_ID VARCHAR(10),
    R_ID VARCHAR(10),
    Shift_Date DATE,
    Shift_Start TIME,
    Shift_End TIME,
    FOREIGN KEY (Doctor_ID) REFERENCES Doctor(E_ID),
    FOREIGN KEY (Nurse_ID) REFERENCES Nurse(E_ID),
    FOREIGN KEY (R_ID) REFERENCES Rooms(R_ID)
);

-- Record Maintenance tracking
CREATE TABLE Maintains (
    E_ID VARCHAR(10),
    Record_No VARCHAR(10),
    Maintained_Date DATE,
    PRIMARY KEY (E_ID, Record_No),
    FOREIGN KEY (E_ID) REFERENCES Receptionist(E_ID),
    FOREIGN KEY (Record_No) REFERENCES Records(Record_No)
);