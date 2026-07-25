import openpyxl
import sys

file_path = r"d:\FPT\Summer 2026\SEP_490\su26-sep490_g70\Report5_Unit_Test.xlsx"
out_path = r"d:\FPT\Summer 2026\SEP_490\su26-sep490_g70\Report5_Unit_Test_Detailed.xlsx"

def generate_sheet(wb, new_sheet_name, func_code, func_name, test_req, parameters, test_cases, results_def):
    if new_sheet_name in wb.sheetnames:
        del wb[new_sheet_name]
        
    sheet = wb.copy_worksheet(wb["Function 1"])
    sheet.title = new_sheet_name
    
    sheet["C2"] = func_code
    sheet["L2"] = func_name
    sheet["C3"] = "AI Assistant"
    sheet["C4"] = "200"
    sheet["C5"] = test_req
    
    for r in range(11, 60):
        for c in range(1, 30):
            sheet.cell(row=r, column=c).value = None
            
    sheet["A10"] = "Condition"
    sheet["B10"] = "Precondition"
    sheet["D11"] = "System is up and connected"
    
    current_row = 14
    param_row_map = {}
    for param, values in parameters.items():
        sheet.cell(row=current_row, column=2).value = param
        for val in values:
            sheet.cell(row=current_row, column=4).value = val
            param_row_map[(param, val)] = current_row
            current_row += 1
        current_row += 1 
        
    result_start_row = current_row
    sheet.cell(row=result_start_row, column=2).value = "Return / Exception"
    result_row_map = {}
    current_row += 1
    for res in results_def:
        sheet.cell(row=current_row, column=4).value = res
        result_row_map[res] = current_row
        current_row += 1
        
    current_row += 1
    type_row = current_row
    sheet.cell(row=type_row, column=1).value = "Result"
    sheet.cell(row=type_row, column=2).value = "Type(N : Normal, A : Abnormal, B : Boundary)"
    
    start_col = 6
    total_tc = len(test_cases)
    
    sheet["A7"] = str(total_tc)
    sheet["C7"] = "0"
    sheet["F7"] = "0"
    sheet["L7"] = "0"
    sheet["O7"] = str(total_tc)
    
    for i, tc in enumerate(test_cases):
        col = start_col + i
        utc_id = f"UTCID{i+1:02d}"
        sheet.cell(row=9, column=col).value = utc_id
        
        for param, values in parameters.items():
            if param in tc:
                val = tc[param]
                r = param_row_map.get((param, val))
                if r:
                    sheet.cell(row=r, column=col).value = "O"
                    
        res_val = tc.get("Result")
        if res_val:
            r = result_row_map.get(res_val)
            if r:
                sheet.cell(row=r, column=col).value = "O"
                
        type_val = tc.get("Type", "N")
        sheet.cell(row=type_row, column=col).value = type_val

try:
    wb = openpyxl.load_workbook(file_path)
    
    # ---------------- INCIDENT ----------------
    inc_params = {
        "Incident ID": ["Valid ID", "Invalid ID (Not Found)", "Null/Empty"],
        "Escalate Reason": ["Valid string", "Empty string", "Exceeds max length", "Special characters"],
        "User Role": ["Admin", "Standard User", "Unauthenticated"],
        "Incident Status": ["Open", "Closed", "Already Escalated"]
    }
    
    inc_results = [
        "Success (Status 200)",
        "Validation Error (400)",
        "Not Found (404)",
        "Forbidden/Unauthorized (403/401)",
        "Conflict Error (409)"
    ]
    
    inc_cases = [
        # 1. Normal
        {"Incident ID": "Valid ID", "Escalate Reason": "Valid string", "User Role": "Admin", "Incident Status": "Open", "Result": "Success (Status 200)", "Type": "N"},
        # 2. Reason Empty
        {"Incident ID": "Valid ID", "Escalate Reason": "Empty string", "User Role": "Admin", "Incident Status": "Open", "Result": "Validation Error (400)", "Type": "A"},
        # 3. Reason too long
        {"Incident ID": "Valid ID", "Escalate Reason": "Exceeds max length", "User Role": "Admin", "Incident Status": "Open", "Result": "Validation Error (400)", "Type": "B"},
        # 4. Special chars
        {"Incident ID": "Valid ID", "Escalate Reason": "Special characters", "User Role": "Admin", "Incident Status": "Open", "Result": "Success (Status 200)", "Type": "N"},
        # 5. Invalid ID
        {"Incident ID": "Invalid ID (Not Found)", "Escalate Reason": "Valid string", "User Role": "Admin", "Incident Status": "Open", "Result": "Not Found (404)", "Type": "A"},
        # 6. Null ID
        {"Incident ID": "Null/Empty", "Escalate Reason": "Valid string", "User Role": "Admin", "Incident Status": "Open", "Result": "Validation Error (400)", "Type": "A"},
        # 7. Standard user
        {"Incident ID": "Valid ID", "Escalate Reason": "Valid string", "User Role": "Standard User", "Incident Status": "Open", "Result": "Forbidden/Unauthorized (403/401)", "Type": "A"},
        # 8. Unauthenticated
        {"Incident ID": "Valid ID", "Escalate Reason": "Valid string", "User Role": "Unauthenticated", "Incident Status": "Open", "Result": "Forbidden/Unauthorized (403/401)", "Type": "A"},
        # 9. Closed
        {"Incident ID": "Valid ID", "Escalate Reason": "Valid string", "User Role": "Admin", "Incident Status": "Closed", "Result": "Conflict Error (409)", "Type": "A"},
        # 10. Already Escalated
        {"Incident ID": "Valid ID", "Escalate Reason": "Valid string", "User Role": "Admin", "Incident Status": "Already Escalated", "Result": "Conflict Error (409)", "Type": "A"},
    ]
    
    generate_sheet(wb, "Incident", "F_INC01", "Escalate Incident", "Test escalate incident function with multiple conditions including roles, status, and inputs", inc_params, inc_cases, inc_results)

    # ---------------- LIVESTREAM ----------------
    live_params = {
        "Title": ["Valid string", "Empty string", "Exceeds max length", "Contains emojis", "Only spaces"],
        "Host ID": ["Valid Host ID", "Invalid Host ID", "Null/Empty"],
        "Start Time": ["Future Time", "Past Time", "Null (Immediate)"],
        "User Role": ["Streamer", "Viewer", "Unauthenticated"]
    }
    
    live_results = [
        "Success (Stream Created)",
        "Validation Error (400)",
        "Host Not Found (404)",
        "Forbidden/Unauthorized (403/401)"
    ]
    
    live_cases = [
        # 1
        {"Title": "Valid string", "Host ID": "Valid Host ID", "Start Time": "Future Time", "User Role": "Streamer", "Result": "Success (Stream Created)", "Type": "N"},
        # 2
        {"Title": "Empty string", "Host ID": "Valid Host ID", "Start Time": "Future Time", "User Role": "Streamer", "Result": "Validation Error (400)", "Type": "A"},
        # 3
        {"Title": "Exceeds max length", "Host ID": "Valid Host ID", "Start Time": "Future Time", "User Role": "Streamer", "Result": "Validation Error (400)", "Type": "B"},
        # 4
        {"Title": "Contains emojis", "Host ID": "Valid Host ID", "Start Time": "Future Time", "User Role": "Streamer", "Result": "Success (Stream Created)", "Type": "N"},
        # 5
        {"Title": "Only spaces", "Host ID": "Valid Host ID", "Start Time": "Future Time", "User Role": "Streamer", "Result": "Validation Error (400)", "Type": "A"},
        # 6
        {"Title": "Valid string", "Host ID": "Invalid Host ID", "Start Time": "Future Time", "User Role": "Streamer", "Result": "Host Not Found (404)", "Type": "A"},
        # 7
        {"Title": "Valid string", "Host ID": "Null/Empty", "Start Time": "Future Time", "User Role": "Streamer", "Result": "Validation Error (400)", "Type": "A"},
        # 8
        {"Title": "Valid string", "Host ID": "Valid Host ID", "Start Time": "Past Time", "User Role": "Streamer", "Result": "Validation Error (400)", "Type": "A"},
        # 9
        {"Title": "Valid string", "Host ID": "Valid Host ID", "Start Time": "Null (Immediate)", "User Role": "Streamer", "Result": "Success (Stream Created)", "Type": "N"},
        # 10
        {"Title": "Valid string", "Host ID": "Valid Host ID", "Start Time": "Future Time", "User Role": "Viewer", "Result": "Forbidden/Unauthorized (403/401)", "Type": "A"},
        # 11
        {"Title": "Valid string", "Host ID": "Valid Host ID", "Start Time": "Future Time", "User Role": "Unauthenticated", "Result": "Forbidden/Unauthorized (403/401)", "Type": "A"}
    ]
    
    generate_sheet(wb, "Livestream", "F_LIVE01", "Create Livestream", "Test create livestream function considering title constraints, host validity and roles", live_params, live_cases, live_results)
    
    wb.save(out_path)
    print("Successfully generated detailed Report5_Unit_Test_Updated.xlsx")
except Exception as e:
    print(f"Error: {e}")
