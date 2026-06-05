import dropbox #need to do pip install dropbox
import csv
import os
import re  # <-- Added for regular expression (number extraction)
from dropbox.exceptions import ApiError

# --- Configuration ---
# 1. Paste your generated access token here, it is a very specific, GIGANTIC code generated from your developer page in settings on dropbox
DROPBOX_ACCESS_TOKEN = 'YOUR ACCESS CODE GENERATED FROM DROPBOX'

# 2. The local path to your main Dropbox folder (e.g., C:\Users\Name\Dropbox)
LOCAL_DROPBOX_ROOT = r'C:\Users\YOUR_FILE_DIRECTORY'

# 3. The specific folder you want to grab links for (can be the same as root, mine was)
TARGET_FOLDER = r'C:\Users\YOUR_FILE_DIRECTORY'

# The name of the output file
CSV_FILENAME = 'Dropbox_Links.csv'


def get_dropbox_path(local_path, root_path):
    """Converts a local Windows/Mac file path to a Dropbox cloud path."""
    relative_path = os.path.relpath(local_path, root_path)
    return '/' + relative_path.replace(os.sep, '/')

def get_shared_link(dbx, dropbox_path):
    """Generates a new shared link or retrieves an existing one."""
    try:
        # Attempt to create a new shared link
        link = dbx.sharing_create_shared_link_with_settings(dropbox_path)
        return link.url
    except ApiError as e:
        # If the API throws an error, check if it's because the link already exists
        if e.error.is_shared_link_already_exists():
            # Use the get_metadata() function to extract the link payload
            return e.error.get_shared_link_already_exists().get_metadata().url
            
        # If it's a completely different error, print it out
        print(f"Error getting link for {dropbox_path}: {e}")
        return None

def main():
    print("Authenticating with Dropbox...")
    dbx = dropbox.Dropbox(DROPBOX_ACCESS_TOKEN)
    results = []

    print(f"Scanning folder: {TARGET_FOLDER}")
    
    # Walk through the local directory
    for root, _, files in os.walk(TARGET_FOLDER):
        for file in files:
            local_file_path = os.path.join(root, file)
            
			# Skip hidden files or system files
            if file.startswith('.') or file.startswith('~') or file.endswith('.ini'):
                continue

            dropbox_path = get_dropbox_path(local_file_path, LOCAL_DROPBOX_ROOT)
            print(f"Fetching link for: {file}...")
            
            link = get_shared_link(dbx, dropbox_path)

            if link:
                # --- NEW EXTRACTION LOGIC ---
                # Search the link for a pattern of exactly 10 digits (\d{10})
                match = re.search(r'\d{10}', link)
                
                # If a match is found, grab it. If not, write "Not Found"
                extracted_number = match.group(0) if match else "Not Found"
                
                # Add the extracted number to the row data
                results.append([file, local_file_path, link, extracted_number])

    # Export the results to a CSV file
    if results:
        print(f"\nWriting results to {CSV_FILENAME}...")
        with open(CSV_FILENAME, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            
            # --- NEW CSV HEADER ---
            writer.writerow(['File Name', 'Local Path', 'Dropbox Link', 'Parcel Number'])
            
            # Write the data
            writer.writerows(results)
        print(f"Success! Exported {len(results)} links to {CSV_FILENAME}.")
    else:
        print("\nNo links were found or generated.")

if __name__ == '__main__':
    main()