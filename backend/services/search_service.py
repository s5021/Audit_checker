import os
import json
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from services.keyvault_service import kv

SEARCH_INDEX_MAP = {
    "data": {
        "indexes":       ["internal-audit-checker-modal"],
        "content_field": "content_text",
    },
    "infra-avd": {
        "indexes":       ["azureavdspecaudit1776681328259"],
        "content_field": "content_text",
    },
    "infra-db": {
        "indexes":       ["infradbmigrationtoazurespecialization1776682165228"],
        "content_field": "content_text",
    },
    "infra-apps": {
        "indexes":       ["inframigrateenterapps1776679512571"],
        "content_field": "content_text",
    },
    "msp": {
        "indexes":       ["azureexpertmspfullauditchecklist1776683439160"],
        "content_field": "content_text",
    },
}


class SearchService:
    def __init__(self):
        self._endpoint   = kv.get_secret("SEARCH-ENDPOINT")
        self._key        = kv.get_secret("SEARCH-KEY")
        self._credential = AzureKeyCredential(self._key)

    def get_checklist_from_index(
        self, domain: str
    ) -> list[dict]:
        config = SEARCH_INDEX_MAP.get(domain.lower())
        if not config:
            raise ValueError(f"No index for: {domain}")

        content_field = config["content_field"]
        all_chunks    = []

        for index_name in config["indexes"]:
            try:
                client = SearchClient(
                    endpoint=self._endpoint,
                    index_name=index_name,
                    credential=self._credential,
                )

                raw_results = list(client.search(
                    search_text="*",
                    select=[content_field, "document_title"],
                    top=500,
                ))

                chunks = []
                for r in raw_results:
                    content = r.get(content_field)
                    if not content:
                        continue
                    content = str(content).strip()
                    if len(content) > 20:
                        chunks.append(content)

                print(f"   🔍 [{index_name}]: "
                      f"{len(chunks)} chunks")
                all_chunks.extend(chunks)

            except Exception as e:
                print(f"   ⚠️  [{index_name}]: {e}")

        if not all_chunks:
            return []

        print(f"   📦 Total chunks: {len(all_chunks)}")
        return self._extract_clean_items(all_chunks, domain)

    def _extract_clean_items(
        self,
        chunks: list[str],
        domain: str,
    ) -> list[dict]:
        from openai import AzureOpenAI

        openai_client = AzureOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_KEY"),
            api_version="2024-08-01-preview",
        )
        deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

        combined  = "\n\n".join(chunks)
        max_text  = 48000
        batch_size = 8000

        print(f"   📝 Combined: {len(combined):,} chars")

        batches = [
            combined[i:i + batch_size]
            for i in range(
                0,
                min(len(combined), max_text),
                batch_size,
            )
        ]

        print(f"   🔄 {len(batches)} batches...")
        all_raw_items = []

        for i, batch in enumerate(batches, 1):
            try:
                response = openai_client.chat.completions.create(
                    model=deployment,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You extract Microsoft audit "
                                "checklist requirements. "
                                "Be strict. Return only JSON."
                            ),
                        },
                        {
                            "role": "user",
                            "content": f"""Extract ONLY real 
audit requirements from this text.
Domain: {domain.upper()}

INCLUDE: Controls, numbered requirements, items starting with
'Partner must', 'Demonstrate', 'Provide evidence of'

EXCLUDE: URLs, page numbers, headers, FAQ content,
general descriptions, incomplete sentences, raw text

TEXT {i}/{len(batches)}:
{batch}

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
                    max_tokens=2000,
                    response_format={"type": "json_object"},
                )

                parsed     = json.loads(
                    response.choices[0].message.content
                )
                batch_items = (
                    parsed.get("items") or
                    parsed.get("checklist_items") or
                    []
                )
                print(f"      Batch {i}: "
                      f"{len(batch_items)} items")
                all_raw_items.extend(batch_items)

            except Exception as e:
                print(f"      Batch {i} error: {e}")

        # Strict deduplication
        skip_keywords = [
            "http", "www.", "page ", "table of",
            "version", "copyright", "microsoft corp",
            "click here", "see below", "note:",
            "example:", "figure", "appendix",
            "safelinks", "nam06",
        ]

        seen, unique = set(), []
        for item in all_raw_items:
            item = str(item).strip()
            if len(item) < 15:
                continue
            if len(item) > 500:
                continue
            if any(kw in item.lower() for kw in skip_keywords):
                continue
            key = item[:60].lower().strip()
            if key not in seen:
                seen.add(key)
                unique.append(item)

        print(f"   ✅ Final: {len(unique)} unique items "
              f"for {domain}")

        return [
            {
                "id":       f"{domain.upper()}-"
                            f"{str(i).zfill(3)}",
                "item":     item,
                "category": "General",
            }
            for i, item in enumerate(unique, 1)
        ]


search_service = SearchService()