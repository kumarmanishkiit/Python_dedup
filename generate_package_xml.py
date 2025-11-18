import csv
import os
import xml.etree.ElementTree as ET
from collections import defaultdict

# --- Mappings between folder names and Salesforce metadata types ---
FOLDER_TYPE_MAP = {
    "applications": "CustomApplication",
    "classes": "ApexClass",
    "connectedApps": "ConnectedApp",
    "customPermissions": "CustomPermission",
    "delegateGroups": "DelegateGroup",
    "duplicateRules": "DuplicateRule",
    "flexipages": "FlexiPage",
    "flows": "Flow",
    "labels": "CustomLabels",
    "lwc": "LightningComponentBundle",
    "networks": "Network",
    "objects": {
        "fields": "CustomField",
        "validationRules": "ValidationRule"
    },
    "permissionsets": "PermissionSet",
    "permissionsetgroups": "PermissionSetGroup",
    "profiles": "Profile",
    "useraccesspolicies": "UserAccessPolicy",
    "workflows": "Workflow"
}

API_VERSION = "65.0"

def parse_member(path: str):
    """
    Convert a file path like:
    force-app/main/default/objects/Task/validationRules/NNM_no_backdating.validationRule-meta.xml
    → (ValidationRule, Task.NNM_no_backdating)
    """
    parts = path.strip().split("/")
    if len(parts) < 5:
        return None, None

    folder = parts[3]  # e.g., 'applications', 'objects', etc.

    # --- Handle object-scoped metadata (e.g. fields, validation rules) ---
    if folder == "objects":
        object_name = parts[4]
        subfolder = parts[5] if len(parts) > 5 else None
        filename = os.path.basename(path)
        name_without_ext = filename.split(".")[0]

        if subfolder in FOLDER_TYPE_MAP["objects"]:
            meta_type = FOLDER_TYPE_MAP["objects"][subfolder]
            member_name = f"{object_name}.{name_without_ext}"
            return meta_type, member_name
        else:
            return None, None

    # --- Handle LWC ---
    if folder == "lwc":
        # The folder name under lwc is the member name
        lwc_name = parts[4]
        return FOLDER_TYPE_MAP["lwc"], lwc_name

    # --- Handle labels ---
    if folder == "labels":
        return FOLDER_TYPE_MAP["labels"], "CustomLabels"

    # --- Handle standard folders ---
    if folder in FOLDER_TYPE_MAP and isinstance(FOLDER_TYPE_MAP[folder], str):
        meta_type = FOLDER_TYPE_MAP[folder]
        filename = os.path.basename(path)
        name_without_ext = filename.split(".")[0]
        return meta_type, name_without_ext

    return None, None


def generate_package_xml(csv_file, output_file="package.xml"):
    type_to_members = defaultdict(set)

    # Read CSV file
    with open(csv_file, mode='r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        for row in reader:
            if not row:
                continue
            path = row[0]
            meta_type, member_name = parse_member(path)
            if meta_type and member_name:
                type_to_members[meta_type].add(member_name)

    # Build XML structure
    package = ET.Element('Package', xmlns="http://soap.sforce.com/2006/04/metadata")

    for meta_type, members in sorted(type_to_members.items()):
        type_element = ET.SubElement(package, 'types')
        for member in sorted(members):
            member_element = ET.SubElement(type_element, 'members')
            member_element.text = member
        name_element = ET.SubElement(type_element, 'name')
        name_element.text = meta_type

    version_element = ET.SubElement(package, 'version')
    version_element.text = API_VERSION

    # Pretty print
    def indent(elem, level=0):
        i = "\n" + level * "    "
        if len(elem):
            if not elem.text or not elem.text.strip():
                elem.text = i + "    "
            if not elem.tail or not elem.tail.strip():
                elem.tail = i
            for child in elem:
                indent(child, level + 1)
            if not elem.tail or not elem.tail.strip():
                elem.tail = i
        else:
            if level and (not elem.tail or not elem.tail.strip()):
                elem.tail = i

    indent(package)

    # Write XML to file
    tree = ET.ElementTree(package)
    tree.write(output_file, encoding="UTF-8", xml_declaration=True)

    print(f"✅ package.xml generated successfully at: {output_file}")


if __name__ == "__main__":
    # Example: python generate_package_xml.py
    # Ensure you have a CSV file with file paths in the same directory
    csv_file = "/Users/manish.kumar/Downloads/Challanges Faced - Sheet18.csv"
    #csv_file = "/Users/manish.kumar/Downloads/Objects_access_Permset.csv"

    generate_package_xml(csv_file)
