import pandas as pd
import xml.etree.ElementTree as ET

# --- CONFIG ---
input_file = "/Users/manish.kumar/Downloads/Objects_access_Permset_new.csv"   # or .csv
sheet_type = "csv"            # "excel" or "csv"

# --- READ SHEET ---
if sheet_type == "excel":
    df = pd.read_excel(input_file)
else:
    df = pd.read_csv(input_file)

# Assume first column is 'object', second column is 'permissions'
object_col = df.columns[0]
perm_col = df.columns[1]

# --- BUILD XML ---
root = ET.Element("Permissions")

for _, row in df.iterrows():
    obj_name = str(row[object_col])
    perms = str(row[perm_col]).split(',')

    # normalize whitespace and case
    perms = [p.strip().lower() for p in perms]

    # defaults
    allow_create = "true" if "create" in perms else "false"
    allow_delete = "true" if "delete" in perms else "false"
    allow_edit = "true" if "edit" in perms else "false"
    allow_read = "true" if "read" in perms else "false"
    view_all_records = "true" if "view all records" in perms else "false"
    modify_all_records = "true" if "modify all records" in perms else "false"

    obj_perm = ET.SubElement(root, "objectPermissions")
    ET.SubElement(obj_perm, "allowCreate").text = allow_create
    ET.SubElement(obj_perm, "allowDelete").text = allow_delete
    ET.SubElement(obj_perm, "allowEdit").text = allow_edit
    ET.SubElement(obj_perm, "allowRead").text = allow_read
    ET.SubElement(obj_perm, "modifyAllRecords").text = modify_all_records
    ET.SubElement(obj_perm, "object").text = obj_name
    ET.SubElement(obj_perm, "viewAllFields").text = "false"  # stays false in your example
    ET.SubElement(obj_perm, "viewAllRecords").text = view_all_records

# --- WRITE OUT XML ---
tree = ET.ElementTree(root)
ET.indent(tree, space="    ")
tree.write("output.xml", encoding="utf-8", xml_declaration=True)
