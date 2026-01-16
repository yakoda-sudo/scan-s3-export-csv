import boto3
import csv
import os

# --- Configuration ---
S3_ENDPOINT = "http://192.168.*.**"
ACCESS_KEY = "YOUR_ACCESS_KEY"
SECRET_KEY = "YOUR_SECRET_KEY"
BUCKET_NAME = "your_bucket_name"

# Split the file every 10 million rows
ROWS_PER_FILE = 10_000_000 
BASE_FILENAME = "objects_with_versions"

# --- Connect ---
s3 = boto3.client(
    "s3",
    endpoint_url=S3_ENDPOINT,
    aws_access_key_id=ACCESS_KEY,
    aws_secret_access_key=SECRET_KEY
)

def get_new_file_writer(file_counter):
    """Helper to create a new file and return the file object and writer"""
    filename = f"{BASE_FILENAME}_part{file_counter}.csv"
    f = open(filename, "w", newline="", encoding="utf-8")
    fieldnames = ["objectId", "versionId", "isLatest", "size", "lastModified"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    print(f"\n[INFO] Created new file: {filename}")
    return f, writer

def export_object_versions_split():
    paginator = s3.get_paginator("list_object_versions")
    
    total_count = 0
    current_file_rows = 0
    file_counter = 1
    
    # Open the first file
    current_file, writer = get_new_file_writer(file_counter)

    try:
        for page in paginator.paginate(Bucket=BUCKET_NAME):
            for obj in page.get("Versions", []):
                
                # Check if we hit the limit
                if current_file_rows >= ROWS_PER_FILE:
                    current_file.close() # Close old file
                    file_counter += 1    # Increment counter
                    current_file, writer = get_new_file_writer(file_counter) # Open new file
                    current_file_rows = 0 # Reset row count for new file

                writer.writerow({
                    "objectId": obj["Key"],
                    "versionId": obj.get("VersionId", "N/A"),
                    "isLatest": obj.get("IsLatest", False),
                    "size": obj["Size"],
                    "lastModified": obj["LastModified"].isoformat()
                })
                
                total_count += 1
                current_file_rows += 1
                
                if total_count % 50000 == 0:
                    print(f"Scanned {total_count} total objects...", end="\r")
                    
    finally:
        # Ensure the last file is closed properly if script stops or finishes
        current_file.close()
        print(f"\nCompleted. Total objects: {total_count}. Total files created: {file_counter}")

if __name__ == "__main__":
    export_object_versions_split()