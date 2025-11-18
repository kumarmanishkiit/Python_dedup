import xml.etree.ElementTree as ET
import sys
import re

base_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/"
metadata_type = "permissionsets"
#filenames = ["MDB_Base_Data_Stewardship_Manager","MDB_Base_Data_Stewardship","MDB_Base_ISR","MDB_Base_ISR_Manager","MDB_Base_ISR_VP","MDB_Base_MRR_Sales_Manager","MDB_Base_MRR_Sales_Rep","MDB_Base_Sales_Dev_Manager","MDB_Base_Sales_Dev","MDB_Base_Sales_Manager","MDB_Base_Sales_Rep","MDB_Base_Sales_VP","MDB_Base_Sales_Ops","MDB_Base_Sales_Ops_Admin"]
filenames = ["MDB_Base_Legal"]
extension = ".permissionset-meta.xml"

allowed_suffixes = ("__c", "__kav", "__ka","__e","__b","__x")  # add other allowed suffixes here if needed

def strip_namespace(tree):
    """
    Remove namespaces from parsed XML to simplify tag matching.
    """
    for elem in tree.iter():
        m = re.match(r'\{.*\}(.*)', elem.tag)
        if m:
            elem.tag = m.group(1)
    return tree


def contains_invalid_double_underscore_old(text: str) -> bool:
    """
    Returns True if text contains any '__' pattern that is invalid.
    Allowed patterns:
      - '__c' at the end of the string
      - '__c.' followed by field name
    Everything else is considered invalid and should mark parent for removal.
    """
    i = 0
    while True:
        idx = text.find("__", i)
        if idx == -1:
            break
        substring = text[idx:]
        if substring.startswith("__c"):
            # valid if it's exactly "__c" or "__c." followed by field name
            if len(substring) == 3 or (len(substring) > 3 and substring[3] == '.'):
                i = idx + 3
                continue
            else:
                return True
        else:
            return True
    return False


def contains_invalid_double_underscore(text: str) -> bool:
    """
    Returns True if text contains any '__' pattern that is invalid.
    Allowed suffixes (adjustable): '__c', '__kav'  (you can add more)
    Allowed occurrences:
      - '<name>__c'  or '<name>__kav'  (exact end)
      - '<name>__c.<rest>'  or '<name>__kav.<rest>'  (dot after suffix)
    Everything else (e.g. '__ctrl', '__x', '__cSomething', '__kavSomething') is invalid.
    """

    # If there is no '__' at all, it's always valid
    if "__" not in text:
        print("Standard Object")
        return False

    i = 0
    while True:
        idx = text.find("__", i)
        if idx == -1:
            return False  # no more "__" -> no invalid patterns found

        substring = text[idx:]
        matched_allowed = False

        for suf in allowed_suffixes:
            if substring.startswith(suf):
                suf_len = len(suf)
                # allowed only if substring is exactly the suffix or the next char is a dot
                if len(substring) == suf_len or (len(substring) > suf_len and substring[suf_len] == '.'):
                    # allowed occurrence; continue scanning after this suffix
                    i = idx + suf_len
                    matched_allowed = True
                    break
                else:
                    # e.g., "__cSomething" or "__kavSomething" -> invalid
                    return True

        if not matched_allowed:
            # substring does not start with any allowed suffix -> invalid (e.g., "__ctrl", "__x")
            return True


def should_remove_parent(parent) -> bool:
    """
    Returns True if the parent element should be removed based on its children.
    Special handling for <fieldPermissions>.
    """
    tag_name = parent.tag

    # Special handling for <fieldPermissions>
    if tag_name == "fieldPermissions":
        field_elem = parent.find("field")
        if field_elem is not None and field_elem.text:
            field_text = field_elem.text.strip()
            if field_text:
                object_part = field_text.split(".", 1)[0]
                if contains_invalid_double_underscore(object_part):
                    print(f"❌ Removing fieldPermissions (object part): {object_part}")
                    return True
    else:
        # General handling for any child text
        for child in list(parent):
            if child.text:
                text = child.text.strip()
                if contains_invalid_double_underscore(text):
                    print(f"❌ Removing {parent.tag} -> invalid text: {text}")
                    return True
                else:
                    print(f"✅ Keeping {parent.tag} -> valid text: {text}")

    return False


def remove_custom_namespace_tags(xml_path, output_path):
    tree = ET.parse(xml_path)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    # Create a list of parent elements to remove to avoid modifying the tree during iteration
    parents_to_remove = []

    # Iterate through all elements that can contain children (parent tags)
    for parent in list(root):
        remove_parent = False

        # Check each child node's text value
        #for child in list(parent):
        #    if child.text:
        #        text = child.text.strip()
        #        if contains_invalid_double_underscore(text):
        #            remove_parent = True
        #            print(f"Foud and Removing" + " -> " + text)
        #            break  # no need to check other children
        #        else:
        #            print(f"Found but not removing" + " -> " + text)
        #            continue

        if should_remove_parent(parent):
            parents_to_remove.append(parent)

        #if remove_parent:
        #    parents_to_remove.append(parent)

    # Remove the marked parent nodes
    for p in parents_to_remove:
        root.remove(p)

    ET.indent(tree, space="    ")
    # Write the modified XML back to file with proper formatting
    tree.write(output_path, encoding="utf-8", xml_declaration=True)

if __name__ == "__main__":
    # Example usage:
    # python script.py input.xml output.xml
    #if len(sys.argv) != 3:
    #    print("Usage: python script.py <input_file> <output_file>")
    #    sys.exit(1)

    #input_file = sys.argv[1]
    #output_file = sys.argv[2]

    for file_name in filenames:
        print(f"\nProcessing file: {file_name}")
        output_file = input_file = base_path + metadata_type + "/" + file_name + extension
        # output_file = base_path + metadata_type + "/" + file_name + "_New.xml"

        remove_custom_namespace_tags(input_file, output_file)

        print(f"✅ Cleaned XML written to {output_file}")

    print(f"\n✅ Processing finished successfully!")
