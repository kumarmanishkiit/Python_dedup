import xml.etree.ElementTree as ET
from lxml import etree
from collections import defaultdict
import re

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

def find_duplicate_profile_action_overrides(xml_file):
    #tree = ET.parse(xml_file)
    #tree = strip_namespace(tree)
    #root = tree.getroot()

    parser = etree.XMLParser(remove_blank_text=True)
    tree = etree.parse(xml_file, parser)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Register the namespace with an empty prefix
    #ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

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
    if duplicates:
        print("Duplicate <profileActionOverrides> found:")
        for key, elem in duplicates:
            #print(f"  Attributes: {dict(zip(unique_keys, key))}")
            line_number = elem.sourceline
            print(f"  Line {line_number}: {dict(zip(unique_keys, key))}")
    else:
        print("No duplicates found.")

    return duplicates


if __name__ == "__main__":
    xml_file = "applications/Customer_Success.app-meta.xml"  # replace with your xml file path
    find_duplicate_profile_action_overrides(xml_file)
