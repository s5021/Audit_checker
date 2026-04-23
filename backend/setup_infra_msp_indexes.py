import os
import json
import uuid
from dotenv import load_dotenv
load_dotenv()

from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.core.credentials import AzureKeyCredential
from azure.storage.blob import BlobServiceClient
from openai import AzureOpenAI
import fitz

# ── Credentials ──────────────────────────────────────
SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
SEARCH_KEY      = os.getenv("SEARCH_KEY")
BLOB_CONN_STR   = os.getenv("BLOB_CONNECTION_STRING")
OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
OPENAI_KEY      = os.getenv("AZURE_OPENAI_KEY")
DEPLOYMENT      = os.getenv("AZURE_OPENAI_DEPLOYMENT")
# ─────────────────────────────────────────────────────

# ── Exact field mapping from check_index_fields.py ───
# Key field    : content_id
# Content field: content_text
# Title field  : document_title
# ─────────────────────────────────────────────────────

DOMAIN_CONFIG = {
    "infra": [
        {
            "blob_container": "azureavdspecaudit",
            "search_index":   "azureavdspecaudit1776681328259",
            "sub_domain":     "INFRA-AVD",
            "label":          "Azure AVD Specialization",
        },
        {
            "blob_container": "azureinfradbmigrationtoazurespecialization",
            "search_index":   "infradbmigrationtoazurespecialization1776682165228",
            "sub_domain":     "INFRA-DB",
            "label":          "Infra DB Migration to Azure",
        },
        {
            "blob_container": "inframigrateenterapps",
            "search_index":   "inframigrateenterapps1776679512571",
            "sub_domain":     "INFRA-APPS",
            "label":          "Infra Migrate Enterprise Apps",
        },
    ],
    "msp": [
        {
            "blob_container": "azureexpertmspfullauditchecklist",
            "search_index":   "azureexpertmspfullauditchecklist1776683439160",
            "sub_domain":     "MSP",
            "label":          "Azure Expert MSP Full Audit",
        },
    ],
}

credential    = AzureKeyCredential(SEARCH_KEY)
blob_client   = BlobServiceClient.from_connection_string(BLOB_CONN_STR)
openai_client = AzureOpenAI(
    azure_endpoint=OPENAI_ENDPOINT,
    api_key=OPENAI_KEY,
    api_version="2024-08-01-preview",
)


def get_pdf_from_blob(container_name: str) -> bytes:
    """Downloads first PDF found in blob container."""
    container = blob_client.get_container_client(container_name)
    blobs = list(container.list_blobs())
    pdf_blobs = [
        b for b in blobs
        if b.name.lower().endswith('.pdf')
    ]
    if not pdf_blobs:
        raise FileNotFoundError(
            f"No PDF in container: {container_name}"
        )
    print(f"   📂 PDF found: {pdf_blobs[0].name}")
    return container.get_blob_client(
        pdf_blobs[0].name
    ).download_blob().readall()


def extract_items_with_openai(
    pdf_bytes: bytes,
    label: str,
) -> list[str]:
    """Extracts real checklist items from PDF using OpenAI."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    full_text = "".join(page.get_text() for page in doc)
    print(f"   📄 PDF: {len(doc)} pages, "
          f"{len(full_text):,} chars")

    # Split into chunks to capture full document
    chunk1 = full_text[:8000]
    chunk2 = full_text[8000:16000] if len(full_text) > 8000 else ""
    chunk3 = full_text[16000:24000] if len(full_text) > 16000 else ""

    all_items = []

    for i, chunk in enumerate(
        [chunk1, chunk2, chunk3], 1
    ):
        if not chunk.strip():
            continue

        response = openai_client.chat.completions.create(
            model=DEPLOYMENT,
            messages=[{
                "role": "user",
                "content": f"""Analyze this Microsoft partner 
audit checklist PDF chunk ({i}/3): {label}

Extract ALL real compliance checklist items.

STRICT RULES:
- Only extract actual audit requirements
- Skip: changelog, headers, FAQ, dates, version info
- Each item must be verifiable YES or NO by an auditor
- Include items from ALL modules and sections

CHUNK {i}:
{chunk}

Return ONLY this JSON:
{{
  "checklist_items": [
    "Partner demonstrates...",
    "Solution includes..."
  ]
}}

Return empty array if no requirements in this chunk."""
            }],
            temperature=0.0,
            max_tokens=4000,
            response_format={"type": "json_object"},
        )

        parsed = json.loads(
            response.choices[0].message.content
        )
        chunk_items = parsed.get("checklist_items", [])
        print(f"   ✅ Chunk {i}: {len(chunk_items)} items")
        all_items.extend(chunk_items)

    # Remove duplicates
    seen = set()
    unique = []
    for item in all_items:
        key = item.strip()[:60].lower()
        if key not in seen and len(item.strip()) > 10:
            seen.add(key)
            unique.append(item.strip())

    print(f"   ✅ Total unique items: {len(unique)}")
    return unique


def upload_to_existing_index(
    search_index: str,
    items: list[str],
    sub_domain: str,
    label: str,
) -> int:
    """
    Uploads checklist items to existing Azure AI Search index.
    Uses exact field names from check_index_fields.py:
      - content_id   (key field)
      - content_text (main content)
      - document_title (title)
    """
    search_client = SearchClient(
        endpoint=SEARCH_ENDPOINT,
        index_name=search_index,
        credential=credential,
    )

    documents = []
    for i, item in enumerate(items, 1):
        documents.append({
            "content_id":     f"{sub_domain}-{str(i).zfill(3)}",
            "content_text":   item,
            "document_title": f"{sub_domain}-{str(i).zfill(3)}: {item[:80]}",
            "content_path":   f"checklist/{sub_domain}/{i}",
        })

    if not documents:
        print(f"   ⚠️  No documents to upload")
        return 0

    # Upload in batches of 50
    uploaded = 0
    for i in range(0, len(documents), 50):
        batch = documents[i:i + 50]
        result = search_client.upload_documents(
            documents=batch
        )
        uploaded += len(batch)

    print(f"   💾 Uploaded {uploaded} items → {search_index}")
    return uploaded


# ── MAIN ─────────────────────────────────────────────
print("=" * 60)
print("SETTING UP INFRA + MSP AI SEARCH INDEXES")
print("=" * 60)

total_indexed = 0

for domain, configs in DOMAIN_CONFIG.items():
    print(f"\n{'='*60}")
    print(f"DOMAIN: {domain.upper()}")
    print(f"{'='*60}")

    for config in configs:
        print(f"\n🔧 {config['label']}")
        print(f"   Blob: {config['blob_container']}")
        print(f"   Index: {config['search_index']}")

        # Get PDF from blob
        try:
            pdf_bytes = get_pdf_from_blob(
                config["blob_container"]
            )
        except Exception as e:
            print(f"   ❌ Blob error: {e}")
            continue

        # Extract checklist items
        try:
            items = extract_items_with_openai(
                pdf_bytes=pdf_bytes,
                label=config["label"],
            )
        except Exception as e:
            print(f"   ❌ Extraction error: {e}")
            continue

        if not items:
            print(f"   ⚠️  No items extracted — skipping")
            continue

        # Upload to AI Search
        try:
            count = upload_to_existing_index(
                search_index=config["search_index"],
                items=items,
                sub_domain=config["sub_domain"],
                label=config["label"],
            )
            total_indexed += count
        except Exception as e:
            print(f"   ❌ Upload error: {e}")
            continue

print(f"\n{'='*60}")
print(f"✅ SETUP COMPLETE — {total_indexed} total items indexed")
print(f"{'='*60}")