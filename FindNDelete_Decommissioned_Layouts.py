import csv
import xml.etree.ElementTree as ET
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

def remove_permissions(csv_file_path, xml_file_path, output_xml_path):
    remove_count = 0
    # Read all layout names from CSV
    layout_names = set()
    with open(csv_file_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            name_value = row['Metadata Name'].strip()  # column Name
            if name_value:
                layout_names.add(name_value)
    print('Names loaded: {}'.format(len(layout_names)))

    # Parse the XML
    tree = ET.parse(xml_file_path)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Namespace handling if needed
    ET.register_namespace("", 'http://soap.sforce.com/2006/04/metadata')

    # Walk all elements to find <layoutAssignments>
    for parent in root.iter():
        for child in list(parent):
            if child.tag == tagname:
                layout_node = child.find(f'{{*}}{childtag}')
                if layout_node is not None and layout_node.text in layout_names:
                    parent.remove(child)
                    print('Removed layout permissions from {}'.format(layout_node.text))
                    remove_count += 1

    print('Removed {} layouts permissions'.format(remove_count))

    # Write updated XML to file
    ET.indent(tree, space="    ")
    tree.write(output_xml_path, encoding="utf-8", xml_declaration=True)
    print(f"Updated XML written to {output_xml_path}")

if __name__ == '__main__':
    base_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/"
    metadata_type = "profiles"
    filenames = ["MDB Commissions"]
    extension = ".profile-meta.xml"
    csv_path = "/Users/manish.kumar/Downloads/Challanges Faced - Deleted Layouts.csv"
    tagname = "layoutAssignments"
    childtag = "layout"

    for file_name in filenames:
        print(f"\nProcessing: {file_name}")
        output_file = xml_path = base_path + metadata_type + "/" + file_name + extension

        remove_permissions(csv_path, xml_path, output_file)

    print(f"\nProcessing finished successfully!")