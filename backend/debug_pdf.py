import fitz
import sys

pdf_path = "debug_checklist.pdf"

# Download from blob and save locally for debugging
import os
from dotenv import load_dotenv
load_dotenv()

from azure.storage.blob import BlobServiceClient

conn_str = os.getenv("BLOB_CONNECTION_STRING")
client = BlobServiceClient.from_connection_string(conn_str)
container = client.get_container_client("checklist-data")
blobs = list(container.list_blobs())
pdf_blob = [b for b in blobs if b.name.lower().endswith('.pdf')][0]
pdf_bytes = container.get_blob_client(pdf_blob.name).download_blob().readall()

# Save locally
with open(pdf_path, "wb") as f:
    f.write(pdf_bytes)

# Now read and print ALL lines with line numbers
doc = fitz.open(pdf_path)
print(f"Total pages: {len(doc)}")
print("=" * 60)

for page_num, page in enumerate(doc):
    print(f"\n{'='*60}")
    print(f"PAGE {page_num + 1}")
    print(f"{'='*60}")
    text = page.get_text()
    for i, line in enumerate(text.split('\n')):
        line = line.strip()
        if line:
            print(f"  [{i:03d}] {line}")