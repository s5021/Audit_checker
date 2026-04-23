# save as check_index_fields.py
import os
from dotenv import load_dotenv
load_dotenv()

from azure.search.documents.indexes import SearchIndexClient
from azure.core.credentials import AzureKeyCredential

SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
SEARCH_KEY      = os.getenv("SEARCH_KEY")

client = SearchIndexClient(
    endpoint=SEARCH_ENDPOINT,
    credential=AzureKeyCredential(SEARCH_KEY),
)

indexes = [
    "azureavdspecaudit1776681328259",
    "infradbmigrationtoazurespecialization1776682165228",
    "inframigrateenterapps1776679512571",
    "azureexpertmspfullauditchecklist1776683439160",
]

for index_name in indexes:
    print(f"\n{'='*60}")
    print(f"INDEX: {index_name}")
    print(f"{'='*60}")
    try:
        index = client.get_index(index_name)
        for field in index.fields:
            print(f"  Field: {field.name} | "
                  f"Type: {field.type} | "
                  f"Searchable: {field.searchable} | "
                  f"Key: {field.key}")
    except Exception as e:
        print(f"  ❌ Error: {e}")