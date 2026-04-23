import json
import os
from openai import AzureOpenAI
from services.keyvault_service import kv


class OpenAIService:
    def __init__(self):
        self._client = AzureOpenAI(
            azure_endpoint=kv.get_secret("AZURE-OPENAI-ENDPOINT"),
            api_key=kv.get_secret("AZURE-OPENAI-KEY"),
            api_version="2024-08-01-preview",
        )
        self._deployment = kv.get_secret("AZURE-OPENAI-DEPLOYMENT")

    def analyze_compliance(
        self,
        checklist: list[dict],
        questionnaire_text: str,
        requirements_text: str,
        solution_text: str,
        domain: str,
    ) -> list[dict]:

        combined_docs = f"""=== DOCUMENT 1: QUESTIONNAIRE ===
{questionnaire_text[:4000]}

=== DOCUMENT 2: REQUIREMENT GATHERING ===
{requirements_text[:4000]}

=== DOCUMENT 3: SOLUTION DOCUMENT ===
{solution_text[:4000]}"""

        print(f"📊 Total checklist items: {len(checklist)}")

        batch_size = 8
        batches = [
            checklist[i:i + batch_size]
            for i in range(0, len(checklist), batch_size)
        ]
        print(f"📦 Split into {len(batches)} batches")

        all_results = []
        for batch_num, batch in enumerate(batches, 1):
            print(f"🔄 Processing batch {batch_num}/{len(batches)}...")
            results = self._analyze_batch(
                batch, combined_docs, domain, batch_num
            )
            all_results.extend(results)
            print(f"   ✅ Batch {batch_num} done — {len(results)} results")

        print(f"✅ Total results: {len(all_results)} / {len(checklist)}")
        return all_results

    def _analyze_batch(
        self,
        batch: list[dict],
        combined_docs: str,
        domain: str,
        batch_num: int,
    ) -> list[dict]:

        checklist_formatted = "\n".join(
            f"- [{item['id']}] {item['item']}"
            for item in batch
        )

        system_prompt = """You are a senior Microsoft partner audit compliance analyst.

Analyze project documents against audit checklist items.

ASSESSMENT RULES:
- "compliant" = requirement is clearly and fully addressed
- "partial" = requirement is partially addressed or implied
- "non_compliant" = requirement is completely absent

DOCUMENT MAPPING RULES:
- Always identify WHICH document contains the evidence
- Use exact document names: "Questionnaire", "Requirement Gathering", or "Solution Document"
- If evidence spans multiple documents, list all of them

IMPORTANT:
- Be fair and generous — look for equivalent meaning
- Only mark non_compliant if truly absent from ALL documents
- You MUST return a result for EVERY checklist item"""

        user_prompt = f"""AUDIT DOMAIN: {domain.upper()}
BATCH: {batch_num}

CHECKLIST ITEMS (check ALL {len(batch)} items):
{checklist_formatted}

PROJECT DOCUMENTS:
{combined_docs}

For each checklist item return:
- which document(s) contain the evidence
- what specific section or content was found
- compliance status

Return JSON:
{{
  "results": [
    {{
      "item_id": "MOD-A-1.1",
      "item": "exact checklist item text",
      "status": "compliant",
      "source_documents": ["Solution Document", "Questionnaire"],
      "evidence": "specific text or section from documents",
      "suggestion": null,
      "confidence": 0.90,
      "coverage": "full"
    }}
  ]
}}

coverage must be: "full", "partial", or "none"
source_documents: list which documents contain evidence (empty list if none)
CRITICAL: Return exactly {len(batch)} results."""

        try:
            response = self._client.chat.completions.create(
                model=self._deployment,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.1,
                max_tokens=4000,
                response_format={"type": "json_object"},
            )

            content = response.choices[0].message.content
            parsed  = json.loads(content)

            if isinstance(parsed, dict) and "results" in parsed:
                results = parsed["results"]
            elif isinstance(parsed, list):
                results = parsed
            else:
                results = list(parsed.values())[0] if parsed else []

            # Fill missing items
            returned_ids = {r.get("item_id") for r in results}
            for item in batch:
                if item["id"] not in returned_ids:
                    results.append({
                        "item_id":          item["id"],
                        "item":             item["item"],
                        "status":           "non_compliant",
                        "source_documents": [],
                        "evidence":         None,
                        "suggestion":       "Could not be evaluated — review manually",
                        "confidence":       0.5,
                        "coverage":         "none",
                    })
            return results

        except Exception as e:
            print(f"   ❌ Batch {batch_num} failed: {e}")
            return [
                {
                    "item_id":          item["id"],
                    "item":             item["item"],
                    "status":           "non_compliant",
                    "source_documents": [],
                    "evidence":         None,
                    "suggestion":       f"Evaluation failed: {str(e)}",
                    "confidence":       0.0,
                    "coverage":         "none",
                }
                for item in batch
            ]

    def compare_infra_checklists(
        self,
        checklists: dict[str, list[dict]],
    ) -> dict:
        """
        Compares all infra checklists and identifies:
        - Common items across all checklists
        - Items unique to each checklist
        - Differences between checklists
        """
        checklist_text = ""
        for name, items in checklists.items():
            checklist_text += f"\n\n=== {name.upper()} CHECKLIST ===\n"
            checklist_text += "\n".join(
                f"- [{item['id']}] {item['item']}"
                for item in items
            )

        response = self._client.chat.completions.create(
            model=self._deployment,
            messages=[
                {
                    "role": "system",
                    "content": "You are a Microsoft audit expert. Compare audit checklists and identify similarities and differences. Return only JSON.",
                },
                {
                    "role": "user",
                    "content": f"""Compare these Microsoft Azure infrastructure audit checklists and analyze:

{checklist_text}

Identify:
1. Items that appear in ALL checklists (common requirements)
2. Items unique to each specific checklist
3. Key differences between the checklists
4. Recommendations for checklist improvement

Return JSON:
{{
  "summary": "brief overview of the comparison",
  "total_items": {{
    "infra-avd": 0,
    "infra-db": 0,
    "infra-apps": 0
  }},
  "common_requirements": [
    "requirement that appears in all checklists"
  ],
  "unique_to": {{
    "infra-avd": ["items only in AVD checklist"],
    "infra-db": ["items only in DB migration checklist"],
    "infra-apps": ["items only in enterprise apps checklist"]
  }},
  "key_differences": [
    "difference 1",
    "difference 2"
  ],
  "recommendations": [
    "recommendation 1",
    "recommendation 2"
  ]
}}""",
                },
            ],
            temperature=0.1,
            max_tokens=4000,
            response_format={"type": "json_object"},
        )

        return json.loads(response.choices[0].message.content)


openai_service = OpenAIService()