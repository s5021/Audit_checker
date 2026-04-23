import fitz   # pymupdf
import json
import re

def extract_checklist_from_pdf(pdf_path: str, domain: str) -> list[dict]:
    doc = fitz.open(pdf_path)
    items = []
    item_id = 1

    for page in doc:
        text = page.get_text()
        lines = text.split('\n')

        for line in lines:
            line = line.strip()

            # Skip empty lines, page numbers, headers
            if not line or len(line) < 5:
                continue
            if re.match(r'^\d+$', line):   # pure page number
                continue

            # Detect checklist-style lines
            # Adjust these patterns based on how your PDF looks
            is_checklist_item = (
                line.startswith('☐') or
                line.startswith('□') or
                line.startswith('•') or
                line.startswith('-') or
                line.startswith('✓') or
                re.match(r'^\d+[\.\)]\s', line) or  # numbered like "1. " or "1) "
                re.match(r'^[A-Z]{2,}\d{3}', line)  # coded like "SEC001"
            )

            if is_checklist_item:
                # Clean up the line
                clean = re.sub(r'^[☐□•\-✓]\s*', '', line)
                clean = re.sub(r'^\d+[\.\)]\s*', '', clean)
                clean = clean.strip()

                if len(clean) > 8:
                    items.append({
                        "id": f"{domain.upper()}-{str(item_id).zfill(3)}",
                        "item": clean,
                        "category": "General"   # You can refine this
                    })
                    item_id += 1

    return items


if __name__ == "__main__":
    # ---- CHANGE THESE VALUES ----
    PDF_PATH = "checklist-data.pdf"   # path to your downloaded PDF
    DOMAIN   = "data"                 # data | ai | infra | mcp
    OUTPUT   = "checklist.json"       # output file name
    # ------------------------------

    items = extract_checklist_from_pdf(PDF_PATH, DOMAIN)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)

    print(f"✅ Extracted {len(items)} items → saved to {OUTPUT}")
    print("\nPreview (first 5 items):")
    for item in items[:5]:
        print(f"  {item['id']}: {item['item']}")