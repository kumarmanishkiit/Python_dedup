import xml.etree.ElementTree as ET
import re
from copy import deepcopy


def strip_namespace(tree):
    """
    Remove namespaces from parsed XML to simplify tag matching.
    """
    for elem in tree.iter():
        m = re.match(r'\{.*\}(.*)', elem.tag)
        if m:
            elem.tag = m.group(1)
    return tree


def sync_object_permissions(master_file, child_file, output_file):
    # Parse both XML files
    master_tree = ET.parse(master_file)
    master_tree = strip_namespace(master_tree)
    master_root = master_tree.getroot()

    child_tree = ET.parse(child_file)
    child_tree = strip_namespace(child_tree)
    child_root = child_tree.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    # Collect all <objectPermissions> elements with their <object> text
    def get_object_permissions(root):
        object_map = {}
        for elem in root.findall(".//objectPermissions"):
            obj_tag = elem.find("object")
            if obj_tag is not None and obj_tag.text:
                object_map[obj_tag.text.strip()] = elem
        return object_map

    master_objects = get_object_permissions(master_root)
    child_objects = get_object_permissions(child_root)

    # Compare and find missing objects (exact match)
    missing_objects = [obj for obj in master_objects if obj not in child_objects]

    print(f"Found {len(missing_objects)} missing objectPermissions entries:")
    for obj in missing_objects:
        print(f"  - {obj}")

    # Append missing objectPermissions from master to child
    for obj_name in missing_objects:
        # Deepcopy is critical to avoid XML tree reference issues
        child_root.append(deepcopy(master_objects[obj_name]))

    # Optional: Pretty-print the XML for readability (Python 3.9+)
    try:
        ET.indent(child_tree, space="    ", level=0)
    except AttributeError:
        pass  # skip if using Python < 3.9

    # Write updated file
    child_tree.write(output_file, encoding="utf-8", xml_declaration=True)

    print(f"\n✅ Updated child XML saved to: {output_file}")

# Example usage
if __name__ == "__main__":
    base_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/"
    profilename = "10gen ISR.profile-meta.xml"
    permsetname = "MDB_Base_ISR.permissionset-meta.xml"

    profile_file = base_path + "profiles/" + profilename
    permset_file = base_path + "permissionsets/" + permsetname

    sync_object_permissions(profile_file, permset_file, "child_updated.xml")
