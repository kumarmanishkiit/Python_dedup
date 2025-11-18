import xml.etree.ElementTree as ET
import sys
import re
from collections import defaultdict

base_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/"

def strip_namespace(tree):
    """
    Remove namespaces from parsed XML to simplify tag matching.
    """
    for elem in tree.iter():
        m = re.match(r'\{.*\}(.*)', elem.tag)
        if m:
            elem.tag = m.group(1)
    return tree


def merge_permissionset(file1, file2, output_file):
    """
    Merge two Salesforce Permission Set XML files (file1 and file2)
    into a single merged file (output_file).
    """

    # Parse XML files
    tree1 = ET.parse(file1)
    tree1 = strip_namespace(tree1)
    root1 = tree1.getroot()

    tree2 = ET.parse(file2)
    tree2 = strip_namespace(tree2)
    root2 = tree2.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    # Ensure both are PermissionSet
    if root1.tag != 'PermissionSet' or root2.tag != 'PermissionSet':
        print("❌ Both XMLs must be PermissionSet metadata files.")
        sys.exit(1)

    # Collect tags that typically appear multiple times and should be merged
    merge_tags = {
        'applicationVisibilities': 'application',
        'customMetadataTypeAccesses': 'name',
        'customPermissions': 'name',
        'customSettingAccesses': 'name',
        'classAccesses': 'apexClass',
        'pageAccesses': 'apexPage',
        'fieldPermissions': 'field',
        'objectPermissions': 'object',
        'tabSettings': 'tab',
        'recordTypeVisibilities': 'recordType',
        'userPermissions': 'name',
    }

    # Helper: build a dictionary for repeated tags
    def build_dict(root):
        tag_dict = defaultdict(dict)
        for tag, key_name in merge_tags.items():
            for elem in root.findall(tag):
                key = elem.find(key_name)
                if key is not None:
                    tag_dict[tag][key.text] = elem
        return tag_dict

    dict1 = build_dict(root1)
    dict2 = build_dict(root2)

    # Merge logic
    merged_dict = defaultdict(dict)
    for tag in merge_tags.keys():
        merged_dict[tag] = dict1[tag].copy()
        for key, elem in dict2[tag].items():
            if key not in merged_dict[tag]:
                merged_dict[tag][key] = elem

    # Create a new clean PermissionSet root
    new_root = ET.Element("PermissionSet")
    new_root.attrib.update(root1.attrib)

    # Add non-repeated (single instance) tags first
    processed_tags = set(merge_tags.keys())
    for elem in root1:
        if elem.tag not in processed_tags:
            new_root.append(elem)

    # Add from file2 if missing in file1
    for elem in root2:
        if elem.tag not in processed_tags and new_root.find(elem.tag) is None:
            new_root.append(elem)

    # Add grouped repeated tags (sorted by key for neatness)
    for tag, key_name in merge_tags.items():
        for key in sorted(merged_dict[tag].keys(), key=lambda x: (x or "").lower()):
            new_root.append(merged_dict[tag][key])

    # Beautify output
    new_tree = ET.ElementTree(new_root)
    ET.indent(new_tree, space="    ", level=0)
    new_tree.write(output_file, encoding="UTF-8", xml_declaration=True)
    print(f"✅ Merged PermissionSet (grouped) saved to: {output_file}")


if __name__ == "__main__":
    #if len(sys.argv) != 4:
    #    print("Usage: python merge_permissionsets.py <file1> <file2> <output>")
    #    sys.exit(1)

    metadata_type = "permissionsets"
    file_name1 = "MDB_Base_Data_Stewardship"
    file_name2 = "MDB_Base_Sales_Ops"
    extension = ".permissionset-meta.xml"

    input_file1 = base_path + metadata_type + "/" + file_name1 + extension
    input_file2 = base_path + metadata_type + "/" + file_name2 + extension
    output_file = base_path + metadata_type + "/" + "merged_permset" + extension
    #merge_permissionset(sys.argv[1], sys.argv[2], sys.argv[3])
    merge_permissionset(input_file1, input_file2, output_file)
