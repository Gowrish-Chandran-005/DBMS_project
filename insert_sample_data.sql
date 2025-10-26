-- Insert sample addresses
INSERT INTO Address (Address_ID, Address, City, State, Pin_no) VALUES
(1, '123 Main St', 'Chennai', 'Tamil Nadu', '600001'),
(2, '456 Park Road', 'Chennai', 'Tamil Nadu', '600002'),
(3, '789 Lake View', 'Coimbatore', 'Tamil Nadu', '641001'),
(4, '321 Hill Road', 'Madurai', 'Tamil Nadu', '625001'),
(5, '654 Beach Road', 'Chennai', 'Tamil Nadu', '600003');

-- Insert sample patients
INSERT INTO Patient (P_ID, Name, Gender, DOB, Mob_No, Address_ID, R_ID) VALUES
('P001', 'Raj Kumar', 'Male', '1990-05-15', '9876543210', 1, 'R001'),
('P002', 'Priya Singh', 'Female', '1985-08-22', '9876543211', 2, 'R002'),
('P003', 'Arun Kumar', 'Male', '1995-03-10', '9876543212', 3, 'R001'),
('P004', 'Lakshmi R', 'Female', '1982-11-30', '9876543213', 4, 'R003'),
('P005', 'Karthik S', 'Male', '1988-07-25', '9876543214', 5, 'R002');

-- Insert sample employees (base table)
INSERT INTO Employee (E_ID, Name, Mob_No, Salary, Sex, Address_ID) VALUES
('E001', 'Dr. Ramesh', '9898989801', 150000.00, 'Male', 1),
('E002', 'Dr. Sunita', '9898989802', 150000.00, 'Female', 2),
('E003', 'Nurse Maya', '9898989803', 50000.00, 'Female', 3),
('E004', 'Nurse Ravi', '9898989804', 50000.00, 'Male', 4),
('E005', 'Receptionist Kumar', '9898989805', 35000.00, 'Male', 5);

-- Insert doctors
INSERT INTO Doctor (E_ID, Dept, Qualification) VALUES
('E001', 'Cardiology', 'MD Cardiology'),
('E002', 'Pediatrics', 'MD Pediatrics');

-- Insert nurses
INSERT INTO Nurse (E_ID) VALUES
('E003'),
('E004');

-- Insert receptionist
INSERT INTO Receptionist (E_ID) VALUES
('E005');

-- Insert rooms
INSERT INTO Rooms (R_ID, Type, Capacity, Availability) VALUES
('R001', 'General', 4, true),
('R002', 'Private', 1, true),
('R003', 'ICU', 1, true),
('R004', 'General', 4, true),
('R005', 'Private', 1, true);

-- Insert room assignments
INSERT INTO Room_Assignment (Assignment_ID, P_ID, R_ID, Admit_Date, Discharge_Date, Is_Current) VALUES
('RA001', 'P001', 'R001', '2025-10-01', '2025-10-05', false),
('RA002', 'P002', 'R002', '2025-10-02', NULL, true),
('RA003', 'P003', 'R001', '2025-10-03', NULL, true),
('RA004', 'P004', 'R003', '2025-10-04', NULL, true),
('RA005', 'P005', 'R002', '2025-10-05', '2025-10-10', false);

-- Insert bills
INSERT INTO Bills (B_ID, Amount, Payment_Status, Payment_Date, P_ID) VALUES
('B001', 15000.00, 'Paid', '2025-10-05', 'P001'),
('B002', 25000.00, 'Pending', NULL, 'P002'),
('B003', 18000.00, 'Partially Paid', '2025-10-10', 'P003'),
('B004', 35000.00, 'Pending', NULL, 'P004'),
('B005', 22000.00, 'Paid', '2025-10-10', 'P005');

-- Insert test reports
INSERT INTO Test_Report (Test_ID, Test_Type, Result, Test_Date, P_ID, R_ID) VALUES
('T001', 'Blood Test', 'Normal', '2025-10-02', 'P001', 'R001'),
('T002', 'X-Ray', 'Clear', '2025-10-03', 'P002', 'R002'),
('T003', 'ECG', 'Normal Sinus Rhythm', '2025-10-04', 'P003', 'R001'),
('T004', 'MRI', 'No abnormalities', '2025-10-05', 'P004', 'R003'),
('T005', 'Blood Sugar', 'Slightly elevated', '2025-10-06', 'P005', 'R002');

-- Insert medical records
INSERT INTO Records (Record_No, App_No, P_ID, Record_Date, Record_Type, Notes) VALUES
('REC001', 'APP001', 'P001', '2025-10-02', 'Consultation', 'Regular checkup'),
('REC002', 'APP002', 'P002', '2025-10-03', 'Emergency', 'Severe pain'),
('REC003', 'APP003', 'P003', '2025-10-04', 'Follow-up', 'Improving'),
('REC004', 'APP004', 'P004', '2025-10-05', 'Admission', 'Critical care needed'),
('REC005', 'APP005', 'P005', '2025-10-06', 'Discharge', 'Complete recovery');

-- Insert consultations
INSERT INTO Consults (Consult_ID, P_ID, E_ID, Consult_Date, Consult_Time, Diagnosis, Notes) VALUES
('C001', 'P001', 'E001', '2025-10-02', '10:00:00', 'Hypertension', 'Prescribed BP medication'),
('C002', 'P002', 'E002', '2025-10-03', '11:30:00', 'Viral Fever', 'Rest and medication'),
('C003', 'P003', 'E001', '2025-10-04', '14:00:00', 'Cardiac Assessment', 'ECG recommended'),
('C004', 'P004', 'E002', '2025-10-05', '16:30:00', 'Pneumonia', 'Admitted for observation'),
('C005', 'P005', 'E001', '2025-10-06', '09:00:00', 'Follow-up', 'Recovery satisfactory');

-- Insert room governance (doctor-nurse assignments)
INSERT INTO Governs (Assignment_ID, Doctor_ID, Nurse_ID, R_ID, Shift_Date, Shift_Start, Shift_End) VALUES
('GA001', 'E001', 'E003', 'R001', '2025-10-02', '08:00:00', '20:00:00'),
('GA002', 'E002', 'E004', 'R002', '2025-10-02', '20:00:00', '08:00:00'),
('GA003', 'E001', 'E004', 'R003', '2025-10-03', '08:00:00', '20:00:00'),
('GA004', 'E002', 'E003', 'R004', '2025-10-03', '20:00:00', '08:00:00'),
('GA005', 'E001', 'E003', 'R005', '2025-10-04', '08:00:00', '20:00:00');

-- Insert record maintenance tracking
INSERT INTO Maintains (E_ID, Record_No, Maintained_Date) VALUES
('E005', 'REC001', '2025-10-02'),
('E005', 'REC002', '2025-10-03'),
('E005', 'REC003', '2025-10-04'),
('E005', 'REC004', '2025-10-05'),
('E005', 'REC005', '2025-10-06');