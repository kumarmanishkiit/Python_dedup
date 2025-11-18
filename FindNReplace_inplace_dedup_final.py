import xml.etree.ElementTree as ET
from lxml import etree
from collections import defaultdict
import re

# Define input and output file paths
list_of_profile = ["10gen Commissions (INSIDER)"]
#profile_text_to_find = "10gen Services Specialist (INSIDER)"
new_profile_text_to_replace = "MDB Commissions"

child_tag_name = "profileActionOverrides"

base_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/"
#base_path = "/Users/manish.kumar/Documents/python/dedup/"
metadata_type = "applications"
filenames = ["Customer_Success","MongoDB_CRM","MongoDB_Professional_Services","MongoDB_Sales_Lightning","PS_Case_Console_LEX","Sales_tabbed_version","Sales","UI_Pilot"]
#file_name = sys.argv[1]
extension = ".app-meta.xml"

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

def find_replace_inline(file_name, profile_text_to_find):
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

    dedup(input_file)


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

    # Write the modified XML with indentation
    ET.indent(tree, space="    ")
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

    print(f"Trying again to find duplicates again in second attempt...")

    find_duplicate_profile_action_overrides(input_file)


def find_duplicate_profile_action_overrides_remove(xml_file):
    tree = ET.parse(xml_file)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    # List of attributes to check for uniqueness
    unique_keys = ["profile", "recordType", "pageOrSobjectType", "formFactor", "actionName"]

    for parent in root.iter():
        seen = defaultdict(list)
        duplicates = []
        to_remove = []
        # Traverse XML and collect <profileActionOverrides>
        for child in parent.findall(child_tag_name):

            # Build key tuple based on attribute values (missing values as empty string)
            key = tuple(
                (child.find(attr).text if child.find(attr) is not None else "")
                for attr in unique_keys
            )

            if key in seen:
                duplicates.append((key, child))
                to_remove.append(child)
                print(f"Duplicate <profileActionOverrides> found:  Attributes: {dict(zip(unique_keys, key))}")
            seen[key].append(child)

        for elem in to_remove:
            parent.remove(elem)

    # Write the modified XML with indentation
    ET.indent(tree, space="    ")
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

    return duplicates


def find_duplicate_profile_action_overrides(xml_file):
    tree = ET.parse(xml_file)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    # List of attributes to check for uniqueness
    unique_keys = ["profile", "recordType", "pageOrSobjectType", "formFactor", "actionName"]

    seen = defaultdict(list)
    duplicates = []

    # Traverse XML and collect <profileActionOverrides>
    for elem in root.findall(".//profileActionOverrides"):

        # Build key tuple based on attribute values (missing values as empty string)
        key = tuple(
            (elem.find(attr).text if elem.find(attr) is not None else "")
            for attr in unique_keys
        )

        if key in seen:
            duplicates.append((key, elem))
        seen[key].append(elem)

    # Print duplicates
    #print("Duplicate <profileActionOverrides> found:")
    for key, elem in duplicates:
        print(f"Duplicate <profileActionOverrides> found:  Attributes: {dict(zip(unique_keys, key))}")

    # Write the modified XML with indentation
    ET.indent(tree, space="    ")
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

    return duplicates


if __name__ == "__main__":

    for profile_text_to_find in list_of_profile:
        print(f"\nProcessing profile: {profile_text_to_find}")
        for file_name in filenames:
            print(f"\nProcessing file: {file_name}")
            output_file = input_file = base_path + metadata_type + "/" + file_name + extension
            #output_file = base_path + metadata_type + "/" + file_name + "_New.xml"

            find_replace_inline(file_name, profile_text_to_find)

            print(f"Updated XML written to {output_file}")

    print(f"\nProcessing finished successfully!")