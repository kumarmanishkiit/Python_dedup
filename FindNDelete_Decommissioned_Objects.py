#!/usr/bin/env python3
"""
Interactively choose CSV and XML files, then remove <objectPermissions>
from Salesforce metadata XML based on CSV field names.
"""

import csv
import xml.etree.ElementTree as ET
from xml.dom import minidom
import tkinter as tk
import re
from tkinter import filedialog

def strip_namespace(tree):
    """
    Remove namespaces from parsed XML to simplify tag matching.
    """
    for elem in tree.iter():
        m = re.match(r'\{.*\}(.*)', elem.tag)
        if m:
            elem.tag = m.group(1)
    return tree

def load_names(csv_path):
    """Load field names from CSV (column Name)."""
    names = set()
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        if 'Metadata Name' not in reader.fieldnames:
            raise ValueError("CSV must have a column named 'Metadata Name'")
        for row in reader:
            if row['Metadata Name']:
                names.add(row['Metadata Name'].strip().lower())
    print('Names loaded: {}'.format(len(names)))
    return names

def remove_field_permissions(csv_path, xml_in_path, xml_out_path):
    names_to_remove = load_names(csv_path)
    print('Names to remove: {}'.format(names_to_remove))

    remove_count = 0

    # Parse XML with namespaces
    tree = ET.parse(xml_in_path)
    tree = strip_namespace(tree)
    root = tree.getroot()

    # Register the namespace with an empty prefix
    ET.register_namespace("", "http://soap.sforce.com/2006/04/metadata")

    # Walk all elements to find <fieldPermissions>
    for parent in root.iter():
        for child in list(parent):
            if child.tag == tagname:
                field_node = child.find(f'{{*}}{childtag}')

                if field_node is not None and field_node.text.lower() in names_to_remove:
                    parent.remove(child)
                    print('Removed object permissions from {}'.format(field_node.text))
                    remove_count += 1

    print('Removed {} object permissions'.format(remove_count))

    # Directly write out the modified tree
    ET.indent(tree, space="    ")
    tree.write(xml_out_path, encoding='utf-8', xml_declaration=True)

    print(f"Removed matching objectPermissions. New file saved as {xml_out_path}")

if __name__ == '__main__':
    # Hide root Tk window
    root = tk.Tk()
    root.withdraw()

    #print("Select the CSV file with 'Name' column:")
    #csv_file = filedialog.askopenfilename(title="Select CSV file", filetypes=[("CSV files", "*.csv")])
    #if not csv_file:
    #    print("No CSV file selected. Exiting.")
    #    exit()

    #print("Select the Salesforce XML file to clean:")
    #xml_in = filedialog.askopenfilename(title="Select XML file", filetypes=[("XML files", "*.xml")])
    #if not xml_in:
    #    print("No XML input file selected. Exiting.")
    #    exit()

    #print("Select where to save the cleaned XML file:")
    #xml_out = filedialog.asksaveasfilename(title="Save cleaned XML as", defaultextension=".xml", filetypes=[("XML files", "*.xml")])
    #if not xml_out:
    #    print("No output file chosen. Exiting.")
    #    exit()

    base_path = "/Users/manish.kumar/Documents/GitHub/crmtech-salesforce-platform/force-app/main/default/"

    metadata_type = "permissionsets"
    filenames = ["MDB_Base_Commissions"]
    extension = ".permissionset-meta.xml"
    csv_path = "/Users/manish.kumar/Downloads/Challanges Faced - Deleted Objects.csv"
    tagname = "objectPermissions"
    childtag = "object"

    for file_name in filenames:
        print(f"\nProcessing: {file_name}")
        output_file = xml_path = base_path + metadata_type + "/" + file_name + extension

        remove_field_permissions(csv_path, xml_path, output_file)

        print(f"Updated XML written to {output_file}")

    print(f"\nProcessing finished successfully!")