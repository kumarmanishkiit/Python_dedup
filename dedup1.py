import xml.etree.ElementTree as ET
import sys

file_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/applications/MongoDB_CRM.app-meta.xml"

def find_duplicates(file_path):
    # Parse the XML file
    tree = ET.parse(file_path)
    root = tree.getroot()

    # Namespace used in metadata XML
    namespace = "{http://soap.sforce.com/2006/04/metadata}"

    # Get all <profileActionOverrides> elements
    profile_overrides = root.findall(f"{namespace}profileActionOverrides")

    # Create a dictionary to track unique entries
    seen = {}
    duplicates = []

    for override in profile_overrides:
        # Generate a unique key based on all children content/values
        unique_key = tuple(
            (child.tag, child.text.strip() if child.text else "")
            for child in override
        )

        # Check if we've already seen this key
        if unique_key in seen:
            duplicates.append(override)
        else:
            seen[unique_key] = override

            # Print duplicate elements
    if duplicates:
        print(f"Found {len(duplicates)} duplicate `profileActionOverrides` tags:\n")
        for duplicate in duplicates:
            print(ET.tostring(duplicate, encoding="unicode").strip())
            print("-" * 80)
    else:
        print("No duplicate `profileActionOverrides` found.")
    return duplicates

#if len(sys.argv) > 1:
#    file_path = sys.argv[1]
#    print(f"Hello, dedup script called!")
#else:
#    print("No name provided.")

# Example usage
#file_path = "UI_Pilot.app-meta.xml"  # Replace with your file name
#file_path = "MongoDB_Sales_Lightning.app-meta.xml"
print(file_path)
find_duplicates(file_path)
