# save as check_all_indexes.py
import os
from dotenv import load_dotenv
load_dotenv()

from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential

SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
SEARCH_KEY      = os.getenv("SEARCH_KEY")
credential      = AzureKeyCredential(SEARCH_KEY)

indexes = [
    "internal-audit-checker-modal",
    "azureavdspecaudit1776681328259",
    "infradbmigrationtoazurespecialization1776682165228",
    "inframigrateenterapps1776679512571",
    "azureexpertmspfullauditchecklist1776683439160",
]

for index_name in indexes:
    print(f"\n{'='*55}")
    print(f"INDEX: {index_name}")
    print(f"{'='*55}")
    try:
        client = SearchClient(
            endpoint=SEARCH_ENDPOINT,
            index_name=index_name,
            credential=credential,
        )
        results = list(client.search(
            search_text="*",
            top=3,
        ))
        print(f"Total docs: {len(results)}")
        for i, r in enumerate(results, 1):
            for key, val in r.items():
                if not key.startswith("@") and val:
                    print(f"  {key}: {str(val)[:80]}")
            print()
    except Exception as e:
        print(f"❌ Error: {e}")