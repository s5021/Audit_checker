import json
import os
import fitz
from azure.storage.blob import BlobServiceClient
from services.keyvault_service import kv


class BlobService:
    def __init__(self):
        conn_str = kv.get_secret("BLOB-CONNECTION-STRING")
        self._client = BlobServiceClient.from_connection_string(
            conn_str
        )
        self._cache: dict[str, list[dict]] = {}

    def get_checklist(self, domain: str) -> list[dict]:
        # Return from memory cache if available
        if domain in self._cache:
            print(f"📦 Session cache hit: {domain} "
                  f"({len(self._cache[domain])} items)")
            return self._cache[domain]

        print(f"🔍 Fetching checklist for: {domain}")

        # Map domain to blob container name
        container_map = {
            "data":       "checklist-data",
            "infra-avd":  "azureavdspecaudit",
            "infra-db":   "azureinfradbmigrationtoazurespecialization",
            "infra-apps": "inframigrateenterapps",
            "msp":        "azureexpertmspfullauditchecklist",
        }

        container_name = container_map.get(domain.lower())

        # Priority 1 — Try checklist.json from Blob Storage
        if container_name:
            try:
                container_client = (
                    self._client.get_container_client(
                        container_name
                    )
                )
                blob_client = container_client.get_blob_client(
                    "checklist.json"
                )
                data  = blob_client.download_blob().readall()
                items = json.loads(data)
                print(f"✅ Loaded {len(items)} items from "
                      f"checklist.json for: {domain}")
                self._cache[domain] = items
                return items
            except Exception as e:
                print(f"⚠️  No checklist.json for '{domain}': {e}")
                print(f"   Falling back to AI Search...")

        # Priority 2 — Try AI Search
        try:
            from services.search_service import search_service
            items = search_service.get_checklist_from_index(
                domain
            )
            if items:
                print(f"✅ AI Search: {len(items)} items "
                      f"for domain: {domain}")
                self._cache[domain] = items
                return items
        except Exception as e:
            print(f"⚠️  AI Search failed: {e}")

        # Priority 3 — Fall back to PDF in Blob
        if container_name:
            try:
                items = self._load_from_pdf(
                    container_name, domain
                )
                self._cache[domain] = items
                return items
            except Exception as e:
                print(f"⚠️  PDF fallback failed: {e}")

        raise ValueError(
            f"Could not load checklist for '{domain}'"
        )

    def _load_from_pdf(
        self, container_name: str, domain: str
    ) -> list[dict]:
        """Reads PDF from blob and extracts checklist items."""
        container_client = self._client.get_container_client(
            container_name
        )
        blobs     = list(container_client.list_blobs())
        pdf_blobs = [
            b for b in blobs
            if b.name.lower().endswith('.pdf')
        ]
        if not pdf_blobs:
            raise FileNotFoundError(
                f"No PDF in container: {container_name}"
            )

        print(f"📄 Reading PDF: {pdf_blobs[0].name}")
        pdf_bytes = container_client.get_blob_client(
            pdf_blobs[0].name
        ).download_blob().readall()

        return self._extract_from_pdf(pdf_bytes, domain)

    def _extract_from_pdf(
        self, pdf_bytes: bytes, domain: str
    ) -> list[dict]:
        """Extracts checklist items from PDF using OpenAI."""
        from openai import AzureOpenAI

        doc       = fitz.open(stream=pdf_bytes, filetype="pdf")
        full_text = "".join(p.get_text() for p in doc)
        print(f"📋 PDF: {len(doc)} pages, "
              f"{len(full_text):,} chars")

        client = AzureOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_KEY"),
            api_version="2024-08-01-preview",
        )

        response = client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
            messages=[{
                "role": "user",
                "content": f"""Extract real audit checklist 
items from this Microsoft PDF.
Return JSON only:
{{"checklist_items": ["item 1", "item 2"]}}

PDF: {full_text[:12000]}"""
            }],
            temperature=0.0,
            max_tokens=4000,
            response_format={"type": "json_object"},
        )

        parsed = json.loads(
            response.choices[0].message.content
        )
        raw = parsed.get("checklist_items", [])

        items = [
            {
                "id":       f"{domain.upper()}-"
                            f"{str(i).zfill(3)}",
                "item":     item.strip(),
                "category": "General",
            }
            for i, item in enumerate(raw, 1)
            if len(item.strip()) > 10
        ]

        print(f"✅ PDF extracted {len(items)} items")
        return items


# ✅ This line is critical — do not remove
blob_service = BlobService()