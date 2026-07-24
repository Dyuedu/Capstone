import json

file_path = r"d:\FPT\Summer 2026\SEP_490\su26-sep490_g70\Report5_Unit_Test.xlsx"

try:
    import openpyxl
    wb = openpyxl.load_workbook(file_path, data_only=True)
    sheet = wb["Function 1"]
    
    data = []
    for r in range(1, 40):
        row_data = {}
        for c in range(1, 25):
            val = sheet.cell(row=r, column=c).value
            if val is not None:
                # column letter
                col_letter = openpyxl.utils.get_column_letter(c)
                row_data[f"{col_letter}{r}"] = str(val)
        if row_data:
            data.append(row_data)
            
    print(json.dumps(data, indent=2))
except Exception as e:
    print(f"Error: {e}")
