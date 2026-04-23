import os
from dotenv import load_dotenv
load_dotenv()

from openai import AzureOpenAI

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version="2024-08-01-preview",
)
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

# Read your actual documents
import sys
sys.path.insert(0, '.')

# Manually read the files - update these paths to your actual files
import openpyxl
import io
from docx import Document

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

# ── UPDATE THESE PATHS ──────────────────────────────────
QUESTIONNAIRE = r"C:\Users\sonu\OneDrive - IFI TECHSOLUTIONS LTD\Desktop\Audit Documents\Assessment_Questionnaire_R-Pac_v1.0.xlsx"
REQUIREMENTS  = r"C:\Users\sonu\OneDrive - IFI TECHSOLUTIONS LTD\Desktop\Audit Documents\Assessment_Document_R-Pac_v1.0.docx"
SOLUTION      = r"C:\Users\sonu\OneDrive - IFI TECHSOLUTIONS LTD\Desktop\Audit Documents\Solution_Design_Document_R-Pac_v1.0.docx"
# ────────────────────────────────────────────────────────

print("Reading documents...")
q_text = read_excel(QUESTIONNAIRE)
r_text = read_word(REQUIREMENTS)
s_text = read_word(SOLUTION)

print(f"Questionnaire: {len(q_text)} chars")
print(f"Requirements:  {len(r_text)} chars")
print(f"Solution:      {len(s_text)} chars")

# Ask GPT to summarize what evidence exists
response = client.chat.completions.create(
    model=deployment,
    messages=[{
        "role": "user",
        "content": f"""Analyze these project documents and tell me:
1. How many unique customers are mentioned? List their names.
2. What Azure services are mentioned?
3. What assessments or evaluations are documented?
4. What data/analytics solutions are described?
5. Are FinOps or cost management outcomes mentioned?

QUESTIONNAIRE:
{q_text[:3000]}

REQUIREMENTS:
{r_text[:3000]}

SOLUTION:
{s_text[:3000]}

Give a clear summary of what evidence exists in these documents."""
    }],
    temperature=0.1,
    max_tokens=2000,
)

print("\n" + "="*60)
print("DOCUMENT ANALYSIS:")
print("="*60)
print(response.choices[0].message.content)