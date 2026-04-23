import os
from dotenv import load_dotenv

load_dotenv()

class KeyVaultService:
    def __init__(self):
        self._use_keyvault = False
        self._cache: dict[str, str] = {}

        vault_url = os.getenv("AZURE_KEYVAULT_URL")

        # Only try Key Vault if URL is set AND we're not in local dev mode
        if vault_url and os.getenv("USE_KEYVAULT", "false").lower() == "true":
            try:
                from azure.identity import DefaultAzureCredential
                from azure.keyvault.secrets import SecretClient
                credential = DefaultAzureCredential()
                self._client = SecretClient(vault_url=vault_url, credential=credential)
                self._use_keyvault = True
                print("✅ Key Vault connected")
            except Exception as e:
                print(f"⚠️  Key Vault unavailable, falling back to .env: {e}")
        else:
            print("ℹ️  Using .env for local development")

    def get_secret(self, name: str) -> str:
        if name in self._cache:
            return self._cache[name]

        if self._use_keyvault:
            secret = self._client.get_secret(name)
            self._cache[name] = secret.value
            return self._cache[name]

        # Local dev — read from .env
        # Convert Key Vault secret name format to env var format
        # e.g. "BLOB-CONNECTION-STRING" -> "BLOB_CONNECTION_STRING"
        env_key = name.replace("-", "_")
        value = os.getenv(env_key)
        if not value:
            raise ValueError(
                f"Secret '{name}' not found. "
                f"Add '{env_key}' to your .env file for local development."
            )
        self._cache[name] = value
        return value

kv = KeyVaultService()