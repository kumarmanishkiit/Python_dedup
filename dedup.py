from xml.etree import ElementTree as ET  
  
# Load the XML file  
tree = ET.parse("/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/applications/MongoDB_CRM.app-meta.xml")
root = tree.getroot()  
  
# Create a set to identify unique overrides  
unique_overrides = set()  
duplicates = []  
  
# Iterate through profileActionOverrides  
for override in root.findall("{http://soap.sforce.com/2006/04/metadata}profileActionOverrides"):  
    # Create a unique key based on child text  
    unique_override = tuple(  
        child.tag + (child.text.strip() if child.text else "")  
        for child in override  
    )  
    if unique_override in unique_overrides:  
        duplicates.append(override)  
    else:  
        unique_overrides.add(unique_override)  
  
# Remove duplicates from the root  
for duplicate in duplicates:  
    root.remove(duplicate)  
  
# Write cleaned XML to a new file  
tree.write("UI_Pilot_Cleaned.app-meta.xml", encoding="UTF-8", xml_declaration=True)
print(f"Removed {len(duplicates)} duplicate profileActionOverrides.")  
