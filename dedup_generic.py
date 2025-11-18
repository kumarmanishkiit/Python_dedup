import xml.etree.ElementTree as ET
from lxml import etree
from collections import defaultdict
import re

# Define input and output file paths
base_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/"
#base_path = "/Users/manish.kumar/Documents/python/dedup/"
#file_name = sys.argv[1]

metadata_type = "permissionsets"
filenames = ["MDB_Base_Legal"]
extension = ".permissionset-meta.xml"
child_tag_name = "objectPermissions"

#metadata_type = "profiles"
#filenames = ["MDB Commissions"]
#extension = ".profile-meta.xml"
#child_tag_name = "layoutAssignments"
#child_tag_name = "userPermissions"

#metadata_type = "applications"
#filenames = ["Customer_Success","MongoDB_CRM","MongoDB_Professional_Services","MongoDB_Sales_Lightning","PS_Case_Console_LEX","Sales_tabbed_version","Sales"]
#extension = ".app-meta.xml"
#child_tag_name = "profileActionOverrides"

def strip_namespace(tree):
    """
    Remove namespaces from parsed XML to simplify tag matching.
    """
    for elem in tree.iter():
        m = re.match(r'\{.*\}(.*)', elem.tag)
        if m:
            elem.tag = m.group(1)
    return tree

def element_signature(elem):
    """
    Return a hashable signature of an element (tag + full inner XML text).
    Used to detect duplicates.
    """
    return ET.tostring(elem, encoding='utf-8')

def element_signature_attr(elem):
    """
    Return a hashable signature of an element (tag + full inner XML text).
    Used to detect duplicates.
    """
    return ET.tostring(elem, encoding='utf-8')

def dedup(input_file):
    # Load and strip namespaces
    tree = ET.parse(input_file)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    for parent in root.iter():
        seen = set()
        to_remove = []
        for child in parent.findall(child_tag_name):
            sig = element_signature(child)
            if sig in seen:
                print(f"Duplicate {child_tag_name} found: {sig}")
                to_remove.append(child)
            else:
                seen.add(sig)
        for child in to_remove:
            parent.remove(child)

    ET.indent(tree, space="    ")
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

def find_duplicate_profile_action_overrides(xml_file):
    #tree = ET.parse(xml_file)
    #tree = strip_namespace(tree)
    #root = tree.getroot()

    parser = etree.XMLParser(remove_blank_text=True)
    tree = etree.parse(xml_file, parser)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    # List of attributes to check for uniqueness
    #unique_keys = ["profile", "recordType", "pageOrSobjectType", "formFactor", "actionName"]
    unique_keys = ["recordType"]

    seen = defaultdict(list)
    duplicates = []
    to_remove = []

    # Traverse XML and collect
    #for elem in root.findall(".//profileActionOverrides"):
    for elem in root.findall(".//layoutAssignments"):

        # Build key tuple based on attribute values (missing values as empty string)
        key = tuple(
            (elem.find(attr).text if elem.find(attr) is not None else "")
            for attr in unique_keys
        )

        if key in seen:
            duplicates.append((key, elem))
            #to_remove.append(elem)
        seen[key].append(elem)

    # Print duplicates
    if duplicates:
        print("Duplicates found:")
        for key, elem in duplicates:
            #print(f"  Attributes: {dict(zip(unique_keys, key))}")
            line_number = elem.sourceline
            print(elem)
            print(f"  Line {line_number}: {dict(zip(unique_keys, key))}")
    else:
        print("No duplicates found.")

        # Save cleaned XML back to file
        #ET.indent(tree, space="    ")
        #tree.write(output_file, pretty_print=True, xml_declaration=True, encoding="UTF-8")

    return duplicates

def find_duplicate_layout_with_unique_attr(xml_file):
    tree = ET.parse(xml_file)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    # List of attributes to check for uniqueness
    unique_keys = ["recordType"]

    for parent in root.iter():
        seen = set()
        to_remove = []
        for child in parent.findall(".//layoutAssignments"):
            sig = element_signature(child)
            if child.find('recordType') is not None and child.find('recordType').text != '':
                recType = child.find('recordType').text
                if recType in seen:
                    print(f"Duplicate {child_tag_name} found: {sig}")
                    to_remove.append(child)
                else:
                    seen.add(recType)

        for child in to_remove:
            parent.remove(child)

    # Save cleaned XML back to file
    ET.indent(tree, space="    ")
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

def find_duplicate_ObjectAccess_with_unique_attr(xml_file):
    tree = ET.parse(xml_file)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    # List of attributes to check for uniqueness
    unique_keys = ["object"]

    for parent in root.iter():
        seen = set()
        to_remove = []
        for child in parent.findall(".//objectPermissions"):
            sig = element_signature(child)
            if child.find('object') is not None and child.find('object').text != '':
                recType = child.find('object').text
                if recType in seen:
                    print(f"Duplicate unique {child_tag_name} found: {sig}")
                    to_remove.append(child)
                else:
                    seen.add(recType)

        for child in to_remove:
            parent.remove(child)

    # Save cleaned XML back to file
    ET.indent(tree, space="    ")
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

for file_name in filenames:
    print(f"Processing XML: {file_name}")
    output_file = input_file = base_path + metadata_type + "/" + file_name + extension
    dedup(input_file)
    #find_duplicate_profile_action_overrides(input_file)
    #find_duplicate_layout_with_unique_attr(input_file)
    find_duplicate_ObjectAccess_with_unique_attr(input_file)
    print(f"Updated XML written to {output_file}")

print(f"\nProcessing finished successfully!")
