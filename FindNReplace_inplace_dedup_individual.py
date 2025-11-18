import xml.etree.ElementTree as ET
import re
import sys

# Define input and output file paths
base_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/"
metadata_type = "applications"
#file_name = "Customer_Success"
#file_name = "DSI_Custom"
#file_name = "MongoDB_CRM"
#file_name = "MongoDB_Professional_Services"
#file_name = "MongoDB_Sales_Lightning"
#file_name = "PS_Case_Console_LEX"
#file_name = "Sales_tabbed_version"
#file_name = "Sales"
file_name = "UI_Pilot"
#file_name = sys.argv[1]
extension = ".app-meta.xml"

input_file = base_path + metadata_type + "/" + file_name + extension

#output_file = base_path + metadata_type + "/" + file_name + extension
output_file = base_path + metadata_type + "/" + file_name + extension

profile_text_to_find = "System Admin Read only"
new_profile_text_to_replace = "MDB Tech Ops"

child_tag_name = "profileActionOverrides"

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

def findnreplace_inlince():
    # Load and strip namespaces
    tree = ET.parse(input_file)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    # === 1. Duplicate logic ===
    for parent in root.iter():
        children = list(parent)
        i = 0
        while i < len(children):
            child = children[i]
            if child.tag == child_tag_name:
                profile = child.find('profile')
                if profile is not None and profile.text == profile_text_to_find:
                    # Clone the element
                    new_child = ET.fromstring(ET.tostring(child))
                    # Change the profile text in the clone
                    new_profile = new_child.find('profile')
                    if new_profile is not None:
                        new_profile.text = new_profile_text_to_replace
                    # Insert immediately after original
                    parent.insert(i + 1, new_child)
                    children.insert(i + 1, new_child)
                    i += 1
            i += 1


    # Write the modified XML with indentation
    ET.indent(tree, space="    ")
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

    dedup()

def dedup():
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

    # Write the modified XML with indentation
    ET.indent(tree, space="    ")
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

findnreplace_inlince()
print(f"Updated XML written to {output_file}")