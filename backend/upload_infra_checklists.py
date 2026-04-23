import os
import json
import fitz
from dotenv import load_dotenv
load_dotenv()

from azure.storage.blob import BlobServiceClient
from openai import AzureOpenAI

BLOB_CONN_STR   = os.getenv("BLOB_CONNECTION_STRING")
OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
OPENAI_KEY      = os.getenv("AZURE_OPENAI_KEY")
DEPLOYMENT      = os.getenv("AZURE_OPENAI_DEPLOYMENT")

blob_client   = BlobServiceClient.from_connection_string(BLOB_CONN_STR)
openai_client = AzureOpenAI(
    azure_endpoint=OPENAI_ENDPOINT,
    api_key=OPENAI_KEY,
    api_version="2024-08-01-preview",
)

CONTAINERS = {
    "infra-avd":  "azureavdspecaudit",
    "infra-db":   "azureinfradbmigrationtoazurespecialization",
    "infra-apps": "inframigrateenterapps",
    "msp":        "azureexpertmspfullauditchecklist",
}

def get_pdf_bytes(container_name: str) -> tuple[bytes, str]:
    container = blob_client.get_container_client(container_name)
    blobs     = list(container.list_blobs())
    pdf_blobs = [b for b in blobs if b.name.lower().endswith('.pdf')]
    if not pdf_blobs:
        raise FileNotFoundError(f"No PDF in {container_name}")
    print(f"   📂 PDF: {pdf_blobs[0].name}")
    data = container.get_blob_client(
        pdf_blobs[0].name
    ).download_blob().readall()
    return data, pdf_blobs[0].name

def extract_checklist(pdf_bytes: bytes, domain: str, label: str) -> list[dict]:
    doc       = fitz.open(stream=pdf_bytes, filetype="pdf")
    full_text = "".join(p.get_text() for p in doc)
    print(f"   📄 {len(doc)} pages, {len(full_text):,} chars")

    # Process in 3 chunks to capture all pages
    chunk_size = len(full_text) // 3
    chunks     = [
        full_text[:chunk_size],
        full_text[chunk_size:chunk_size*2],
        full_text[chunk_size*2:],
    ]

    all_items = []
    for i, chunk in enumerate(chunks, 1):
        if not chunk.strip():
            continue
        print(f"   🔄 Processing chunk {i}/3...", end=" ")
        try:
            resp = openai_client.chat.completions.create(
                model=DEPLOYMENT,
                messages=[
                    {
                        "role": "system",
                        "content": "Extract Microsoft audit checklist requirements. Return only JSON.",
                    },
                    {
                        "role": "user",
                        "content": f"""Extract ALL real audit requirements from this chunk of '{label}'.

INCLUDE: Controls, numbered requirements, items starting with
'Partner must', 'Demonstrate', 'Provide evidence'

EXCLUDE: URLs, page numbers, headers, FAQ, dates,
general descriptions, incomplete sentences

TEXT:
{chunk[:6000]}

Return JSON:
{{
  "items": [
    "Control 1.1: Partner must...",
    "Provide evidence of..."
  ]
}}""",
                    },
                ],
                temperature=0.0,
                max_tokens=3000,
                response_format={"type": "json_object"},
            )
            parsed     = json.loads(resp.choices[0].message.content)
            chunk_items = parsed.get("items") or parsed.get("checklist_items") or []
            print(f"{len(chunk_items)} items")
            all_items.extend(chunk_items)
        except Exception as e:
            print(f"error: {e}")

    # Deduplicate
    skip_kw = ["http", "www.", "safelinks", "page ", "copyright"]
    seen, unique = set(), []
    for item in all_items:
        item = str(item).strip()
        if len(item) < 15 or len(item) > 500:
            continue
        if any(kw in item.lower() for kw in skip_kw):
            continue
        key = item[:80].lower()
        if key not in seen:
            seen.add(key)
            unique.append(item)

    checklist = [
        {
            "id":       f"{domain.upper()}-{str(i).zfill(3)}",
            "item":     item,
            "category": "General",
        }
        for i, item in enumerate(unique, 1)
    ]

    print(f"   ✅ {len(checklist)} unique items extracted")
    return checklist

def upload_checklist_json(container_name: str, checklist: list[dict]):
    container = blob_client.get_container_client(container_name)
    container.get_blob_client("checklist.json").upload_blob(
        json.dumps(checklist, indent=2),
        overwrite=True,
    )
    print(f"   💾 Uploaded checklist.json → {container_name}")

# ── MAIN ─────────────────────────────────────────────
print("=" * 55)
print("UPLOADING CHECKLIST.JSON TO ALL INFRA + MSP CONTAINERS")
print("=" * 55)

for domain, container_name in CONTAINERS.items():
    print(f"\n🔧 {domain.upper()} → {container_name}")
    try:
        pdf_bytes, _ = get_pdf_bytes(container_name)
        checklist    = extract_checklist(pdf_bytes, domain, domain.upper())
        upload_checklist_json(container_name, checklist)
    except Exception as e:
        print(f"   ❌ Failed: {e}")

print(f"\n{'='*55}")
print("✅ ALL DONE!")
print(f"{'='*55}")