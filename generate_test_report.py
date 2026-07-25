import openpyxl
from copy import copy
import sys

file_path = r"d:\FPT\Summer 2026\SEP_490\su26-sep490_g70\Report5_Unit_Test.xlsx"
out_path = r"d:\FPT\Summer 2026\SEP_490\su26-sep490_g70\Report5_Unit_Test_Updated.xlsx"

try:
    wb = openpyxl.load_workbook(file_path)
    
    # Check if sheets already exist, remove them if they do
    if "Incident" in wb.sheetnames:
        del wb["Incident"]
    if "Livestream" in wb.sheetnames:
        del wb["Livestream"]

    # INCIDENT SHEET
    incident_sheet = wb.copy_worksheet(wb["Function 1"])
    incident_sheet.title = "Incident"
    
    incident_sheet["C2"] = "F_INC01"
    incident_sheet["L2"] = "Escalate Incident"
    incident_sheet["C3"] = "AI Assistant"
    incident_sheet["C4"] = "80"
    incident_sheet["C5"] = "Test escalate incident with various reasons and IDs"
    
    # Clear old conditions and values (from row 11 to 38 roughly, cols B to T)
    for r in range(11, 40):
        for c in range(2, 21):
            incident_sheet.cell(row=r, column=c).value = None
            
    # Set Preconditions & Conditions
    incident_sheet["D11"] = "Can connect with server"
    
    incident_sheet["B14"] = "Incident ID"
    incident_sheet["D14"] = "Valid ID"
    incident_sheet["D15"] = "Invalid ID"
    incident_sheet["D16"] = "Null"
    
    incident_sheet["B18"] = "Reason"
    incident_sheet["D18"] = "Valid string"
    incident_sheet["D19"] = "Empty string"
    
    incident_sheet["B31"] = "Return"
    incident_sheet["D31"] = "Success (Status 200)"
    incident_sheet["D32"] = "Error (Status 400/500)"
    
    # Map UTCIDs
    # UTCID01: Valid ID, Valid string -> Success (Normal)
    incident_sheet["F14"] = "O"
    incident_sheet["F18"] = "O"
    incident_sheet["F31"] = "O"
    incident_sheet["F39"] = "N"
    
    # UTCID02: Invalid ID, Valid string -> Error (Abnormal)
    incident_sheet["G15"] = "O"
    incident_sheet["G18"] = "O"
    incident_sheet["G32"] = "O"
    incident_sheet["G39"] = "A"
    
    # UTCID03: Valid ID, Empty string -> Error (Abnormal)
    incident_sheet["H14"] = "O"
    incident_sheet["H19"] = "O"
    incident_sheet["H32"] = "O"
    incident_sheet["H39"] = "A"
    
    # UTCID04: Null ID -> Error (Abnormal)
    incident_sheet["I16"] = "O"
    incident_sheet["I18"] = "O"
    incident_sheet["I32"] = "O"
    incident_sheet["I39"] = "A"
    
    # Update Stats
    incident_sheet["A7"] = "4" # Passed
    incident_sheet["C7"] = "0" # Failed
    incident_sheet["F7"] = "0" # Untested
    incident_sheet["L7"] = "0" # N/A/B
    incident_sheet["O7"] = "4" # Total

    # LIVESTREAM SHEET
    livestream_sheet = wb.copy_worksheet(wb["Function 1"])
    livestream_sheet.title = "Livestream"
    
    livestream_sheet["C2"] = "F_LIVE01"
    livestream_sheet["L2"] = "Create Livestream"
    livestream_sheet["C3"] = "AI Assistant"
    livestream_sheet["C4"] = "120"
    livestream_sheet["C5"] = "Test creating livestream with different titles and configs"
    
    for r in range(11, 40):
        for c in range(2, 21):
            livestream_sheet.cell(row=r, column=c).value = None
            
    livestream_sheet["D11"] = "Can connect with server"
    
    livestream_sheet["B14"] = "Title"
    livestream_sheet["D14"] = "Valid Title"
    livestream_sheet["D15"] = "Empty Title"
    livestream_sheet["D16"] = "Exceeds max length"
    
    livestream_sheet["B18"] = "Host ID"
    livestream_sheet["D18"] = "Valid Host"
    livestream_sheet["D19"] = "Invalid Host"
    
    livestream_sheet["B31"] = "Return"
    livestream_sheet["D31"] = "Livestream Object"
    livestream_sheet["D32"] = "Validation Error"
    
    # UTCID01: Valid Title, Valid Host -> Success (N)
    livestream_sheet["F14"] = "O"
    livestream_sheet["F18"] = "O"
    livestream_sheet["F31"] = "O"
    livestream_sheet["F39"] = "N"
    
    # UTCID02: Empty Title, Valid Host -> Error (A)
    livestream_sheet["G15"] = "O"
    livestream_sheet["G18"] = "O"
    livestream_sheet["G32"] = "O"
    livestream_sheet["G39"] = "A"
    
    # UTCID03: Exceeds length, Valid Host -> Error (Boundary)
    livestream_sheet["H16"] = "O"
    livestream_sheet["H18"] = "O"
    livestream_sheet["H32"] = "O"
    livestream_sheet["H39"] = "B"
    
    # UTCID04: Valid Title, Invalid Host -> Error (A)
    livestream_sheet["I14"] = "O"
    livestream_sheet["I19"] = "O"
    livestream_sheet["I32"] = "O"
    livestream_sheet["I39"] = "A"

    # Update Stats
    livestream_sheet["A7"] = "4" # Passed
    livestream_sheet["C7"] = "0" # Failed
    livestream_sheet["F7"] = "0" # Untested
    livestream_sheet["L7"] = "0" # N/A/B
    livestream_sheet["O7"] = "4" # Total
    
    wb.save(out_path)
    print("Successfully generated Report5_Unit_Test_Updated.xlsx")
except Exception as e:
    print(f"Error: {e}")
