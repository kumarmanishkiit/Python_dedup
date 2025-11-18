import xml.etree.ElementTree as ET

# Define input and output file paths
base_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/"
metadata_type = "applications"
input_file = base_path + metadata_type + "/MongoDB_Sales_Lightning.app-meta.xml"
output_file = base_path + metadata_type + "/Modified_MongoDB_Sales_Lightning.app-meta.xml"

tag_to_find = "System Admin Read only"
text_to_replace = "MDB System Admin Read only"

# Parse the XML file
tree = ET.parse(input_file)
root = tree.getroot()

# Add indentation and newlines for pretty-printing
ET.indent(tree, space="    ", level=0)

# Define the namespace (if needed)
namespace = {"": "http://soap.sforce.com/2006/04/metadata"}

# Register the namespace with an empty prefix
ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

# Find all <profileActionOverrides> tags
profile_action_overrides = root.findall(".//profileActionOverrides", namespace)

# Iterate over all <profileActionOverrides>, looking for <profile> value "System Admin Read only"
new_elements = []
for profile_action in profile_action_overrides:
    profile = profile_action.find("profile", namespace)
    if profile is not None and profile.text == tag_to_find:
        # Duplicate the <profileActionOverrides> element
        new_override = ET.Element(profile_action.tag, profile_action.attrib)
        for child in profile_action:
            new_child = ET.Element(child.tag, child.attrib)
            new_child.text = child.text
            if child.tag == "profile" and child.text == tag_to_find:
                new_child.text = text_to_replace
            new_override.append(new_child)
        new_elements.append(new_override)  # Hold it for adding later

# Append the new duplicated elements to the root
for element in new_elements:
    root.append(element)

# Add indentation and newlines for pretty-printing
ET.indent(root, space="    ", level=0)

# Save the modified XML to the output file
tree.write(output_file, encoding="utf-8", xml_declaration=True)

print(f"Modified file saved as: {output_file}")
