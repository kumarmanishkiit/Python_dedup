import xml.etree.ElementTree as ET
import subprocess
import re

# Define input and output file paths
base_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/"
metadata_type = "applications"
input_file = base_path + metadata_type + "/MongoDB_Sales_Lightning.app-meta.xml"
output_file = base_path + metadata_type + "/Modified_MongoDB_Sales_Lightning.app-meta.xml"

def strip_namespace(tree):
    """
    Remove namespaces from parsed XML to simplify tag matching.
    """
    for elem in tree.iter():
        # elem.tag might look like '{namespace}profileActionOverrides'
        m = re.match(r'\{.*\}(.*)', elem.tag)
        if m:
            elem.tag = m.group(1)
    return tree

# Load and strip namespaces
tree = ET.parse(input_file)
tree = strip_namespace(tree)
root = tree.getroot()

# Duplicate logic
for parent in root.iter():
    children = list(parent)
    i = 0
    while i < len(children):
        child = children[i]
        if child.tag == 'profileActionOverrides':
            profile = child.find('profile')
            if profile is not None and profile.text == 'System Admin Read only':
                # Clone the element
                new_child = ET.fromstring(ET.tostring(child))
                # Change the profile text in the clone
                new_profile = new_child.find('profile')
                if new_profile is not None:
                    new_profile.text = 'MDB System Admin Read only'
                # Insert immediately after original
                parent.insert(i + 1, new_child)
                children.insert(i + 1, new_child)  # keep our index list in sync
                i += 1  # skip over newly inserted
        i += 1

# Write the modified XML with indentation
ET.indent(tree, space="    ")  # Python 3.9+ pretty print
tree.write(output_file, encoding='utf-8', xml_declaration=True)

subprocess.run(["python", "dedup1.py", output_file])

print(f"Updated XML written to {output_file}")
