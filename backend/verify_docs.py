import os
import json
from dotenv import load_dotenv
load_dotenv()

from openai import AzureOpenAI
import openpyxl
import io
from docx import Document

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version="2024-08-01-preview",
)
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

# ── UPDATE THESE PATHS to your actual files ──
QUESTIONNAIRE = r"C:\Users\sonu\OneDrive - IFI TECHSOLUTIONS LTD\Desktop\Audit Documents\Assessment_Questionnaire_R-Pac_v1.0.xlsx"
REQUIREMENTS  = r"C:\Users\sonu\OneDrive - IFI TECHSOLUTIONS LTD\Desktop\Audit Documents\Assessment_Document_R-Pac_v1.0.docx"
SOLUTION      = r"C:\Users\sonu\OneDrive - IFI TECHSOLUTIONS LTD\Desktop\Audit Documents\Solution_Design_Document_R-Pac_v1.0.docx"
CHECKLIST_PDF = r"C:\Users\sonu\OneDrive - IFI TECHSOLUTIONS LTD\Desktop\Audit Documents\V2_8_Analytics_on_Azure_Spec_Audit_Checklist (2).pdf"
# ─────────────────────────────────────────────

def read_excel(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    text = []
    for sheet in wb.sheetnames:
        ws = wb[sheet]
        text.append(f"[Sheet: {sheet}]")
        for row in ws.iter_rows(values_only=True):
            row_text = " | ".join(str(c) for c in row if c is not None)
            if row_text.strip():
                text.append(row_text)
    return "\n".join(text)

def read_word(path):
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

print("=" * 60)
print("STEP 1 — Reading your documents")
print("=" * 60)
q_text = read_excel(QUESTIONNAIRE)
r_text = read_word(REQUIREMENTS)
s_text = read_word(SOLUTION)
print(f"✅ Questionnaire : {len(q_text):,} chars")
print(f"✅ Requirements  : {len(r_text):,} chars")
print(f"✅ Solution Doc  : {len(s_text):,} chars")

print("\n" + "=" * 60)
print("STEP 2 — Loading checklist from local PDF")
print("=" * 60)
import fitz

doc = fitz.open(CHECKLIST_PDF)
full_text = ""
for page in doc:
    full_text += page.get_text() + "\n"

print(f"✅ PDF loaded: {len(doc)} pages, {len(full_text):,} chars")

# Use OpenAI to extract real checklist items from PDF
extract_response = client.chat.completions.create(
    model=deployment,
    messages=[{
        "role": "user",
        "content": f"""Extract ALL real audit compliance checklist items from this Microsoft audit PDF.

RULES:
- Only extract actual requirements an auditor would verify
- Skip changelog entries, headers, FAQ, announcements
- Each item should be verifiable YES/NO

PDF CONTENT:
{full_text[:12000]}

Return JSON only:
{{
  "checklist_items": [
    "item 1",
    "item 2"
  ]
}}"""
    }],
    temperature=0.0,
    max_tokens=3000,
    response_format={"type": "json_object"},
)

extracted = json.loads(extract_response.choices[0].message.content)
raw_items = extracted.get("checklist_items", [])

checklist = [
    {
        "id": f"DATA-{str(i).zfill(3)}",
        "item": item.strip()
    }
    for i, item in enumerate(raw_items, 1)
    if len(item.strip()) > 10
]

print(f"✅ Extracted {len(checklist)} checklist items from PDF")
print("\nAll checklist items:")
for item in checklist:
    print(f"   {item['id']}: {item['item'][:80]}")
    
print("\n" + "=" * 60)
print("STEP 3 — Verifying document content quality")
print("=" * 60)
response = client.chat.completions.create(
    model=deployment,
    messages=[{
        "role": "user",
        "content": f"""You are a Microsoft audit expert. 
        
Review these project documents and give me a HONEST assessment:

1. Are these genuine Microsoft partner audit documents? YES/NO
2. What is the customer/project name?
3. Which checklist items have STRONG evidence (would be marked compliant)?
4. Which checklist items have WEAK/NO evidence (would be non-compliant)?
5. What is the realistic compliance score you would expect?

CHECKLIST ITEMS:
{json.dumps([item['item'] for item in checklist[:15]], indent=2)}

QUESTIONNAIRE (first 3000 chars):
{q_text[:3000]}

REQUIREMENTS (first 2000 chars):
{r_text[:2000]}

SOLUTION (first 2000 chars):
{s_text[:2000]}

Give honest, specific feedback."""
    }],
    temperature=0.1,
    max_tokens=2000,
)
print(response.choices[0].message.content)

print("\n" + "=" * 60)
print("STEP 4 — Document keyword check")
print("=" * 60)
keywords = [
    "Azure Data Factory", "Azure Synapse", "Azure Databricks",
    "Azure Data Lake", "Power BI", "Azure Monitor",
    "Microsoft Defender", "Well-Architected", "FinOps",
    "cost management", "DevOps", "CI/CD", "customer reference",
    "two customers", "second customer", "assessment",
    "governance", "security", "compliance"
]

all_text = (q_text + r_text + s_text).lower()
print("\nKeyword presence in your documents:")
found = []
missing = []
for kw in keywords:
    if kw.lower() in all_text:
        found.append(kw)
        print(f"   ✅ Found    : {kw}")
    else:
        missing.append(kw)
        print(f"   ❌ Missing  : {kw}")

print(f"\n📊 Found {len(found)}/{len(keywords)} key terms")
print(f"✅ Present : {', '.join(found)}")
print(f"❌ Missing : {', '.join(missing)}")