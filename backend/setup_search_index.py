import os
import json
from dotenv import load_dotenv
load_dotenv()

from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    SimpleField,
    SearchableField,
    SemanticConfiguration,
    SemanticField,
    SemanticPrioritizedFields,
    SemanticSearch,
)
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from azure.storage.blob import BlobServiceClient
import fitz

# ── Credentials ──────────────────────────────
SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
SEARCH_KEY      = os.getenv("SEARCH_KEY")
BLOB_CONN_STR   = os.getenv("BLOB_CONNECTION_STRING")
INDEX_NAME      = "internal_audit_search"
DOMAINS         = ["data", "ai", "infra", "msp"]
# ─────────────────────────────────────────────

credential = AzureKeyCredential(SEARCH_KEY)

# ── STEP 1: Create the index ──────────────────
print("=" * 60)
print("STEP 1 — Creating search index")
print("=" * 60)

index_client = SearchIndexClient(
    endpoint=SEARCH_ENDPOINT,
    credential=credential
)

fields = [
    SimpleField(
        name="id",
        type=SearchFieldDataType.String,
        key=True,
        filterable=True,
    ),
    SearchableField(
        name="content",
        type=SearchFieldDataType.String,
        searchable=True,
    ),
    SimpleField(
        name="domain",
        type=SearchFieldDataType.String,
        filterable=True,
        facetable=True,
    ),
    SimpleField(
        name="item_id",
        type=SearchFieldDataType.String,
        filterable=True,
    ),
    SimpleField(
        name="category",
        type=SearchFieldDataType.String,
        filterable=True,
    ),
]

semantic_config = SemanticConfiguration(
    name="audit-semantic-config",
    prioritized_fields=SemanticPrioritizedFields(
        content_fields=[SemanticField(field_name="content")]
    ),
)

semantic_search = SemanticSearch(
    configurations=[semantic_config]
)

index = SearchIndex(
    name=INDEX_NAME,
    fields=fields,
    semantic_search=semantic_search,
)

try:
    index_client.create_or_update_index(index)
    print(f"✅ Index '{INDEX_NAME}' created/updated successfully")
except Exception as e:
    print(f"❌ Failed to create index: {e}")
    exit(1)

# ── STEP 2: Extract checklist from Blob and index it ──
print("\n" + "=" * 60)
print("STEP 2 — Loading checklists from Blob Storage")
print("=" * 60)

from openai import AzureOpenAI
openai_client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version="2024-08-01-preview",
)
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

blob_client = BlobServiceClient.from_connection_string(BLOB_CONN_STR)
all_documents = []

for domain in DOMAINS:
    container_name = f"checklist-{domain}"
    print(f"\n🔍 Processing domain: {domain.upper()}")

    try:
        container = blob_client.get_container_client(container_name)
        blobs = list(container.list_blobs())

        # Try JSON first
        json_blobs = [b for b in blobs if b.name.endswith('.json')]
        pdf_blobs  = [b for b in blobs if b.name.endswith('.pdf')]

        checklist_items = []

        if json_blobs:
            print(f"   📄 Found checklist.json")
            data = container.get_blob_client(
                json_blobs[0].name
            ).download_blob().readall()
            checklist_items = json.loads(data)

        elif pdf_blobs:
            print(f"   📄 Found PDF: {pdf_blobs[0].name}")
            pdf_bytes = container.get_blob_client(
                pdf_blobs[0].name
            ).download_blob().readall()

            # Extract text from PDF
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            full_text = "".join(
                page.get_text() for page in doc
            )

            # Use OpenAI to extract checklist items
            response = openai_client.chat.completions.create(
                model=deployment,
                messages=[{
                    "role": "user",
                    "content": f"""Extract all real audit checklist items from this PDF.
Return JSON only:
{{
  "checklist_items": ["item 1", "item 2"]
}}

PDF:
{full_text[:12000]}"""
                }],
                temperature=0.0,
                max_tokens=3000,
                response_format={"type": "json_object"},
            )

            extracted = json.loads(
                response.choices[0].message.content
            )
            raw_items = extracted.get("checklist_items", [])

            checklist_items = [
                {
                    "id": f"{domain.upper()}-{str(i).zfill(3)}",
                    "item": item.strip(),
                    "category": "General",
                }
                for i, item in enumerate(raw_items, 1)
                if len(item.strip()) > 10
            ]

        else:
            print(f"   ⚠️  No checklist found for {domain}")
            continue

        # Prepare documents for indexing
        for item in checklist_items:
            all_documents.append({
                "id":       f"{domain}-{item['id']}",
                "content":  item["item"],
                "domain":   domain,
                "item_id":  item["id"],
                "category": item.get("category", "General"),
            })

        print(f"   ✅ {len(checklist_items)} items ready for {domain}")

    except Exception as e:
        print(f"   ❌ Error for {domain}: {e}")
        continue

# ── STEP 3: Upload documents to AI Search ──
print("\n" + "=" * 60)
print("STEP 3 — Uploading to AI Search Index")
print("=" * 60)

if all_documents:
    search_client = SearchClient(
        endpoint=SEARCH_ENDPOINT,
        index_name=INDEX_NAME,
        credential=credential,
    )

    # Upload in batches of 100
    batch_size = 100
    for i in range(0, len(all_documents), batch_size):
        batch = all_documents[i:i + batch_size]
        result = search_client.upload_documents(documents=batch)
        print(f"   ✅ Uploaded batch {i//batch_size + 1}: "
              f"{len(batch)} documents")

    print(f"\n✅ Total {len(all_documents)} items indexed successfully!")
else:
    print("❌ No documents to upload")

print("\n" + "=" * 60)
print("SETUP COMPLETE")
print("=" * 60)
print(f"Index name : {INDEX_NAME}")
print(f"Total docs : {len(all_documents)}")
print(f"Endpoint   : {SEARCH_ENDPOINT}")
print("\nYou can now use AI Search in your backend!")