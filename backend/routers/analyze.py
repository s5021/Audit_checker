import time
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from services.blob_service import blob_service
from services.document_parser import parser
from services.openai_service import openai_service
from models import AnalysisResponse, ComplianceResult

router = APIRouter(prefix="/api", tags=["analyze"])

VALID_DOMAINS = {
    "data", "ai", "infra", "msp",
    "infra-avd", "infra-db", "infra-apps"
}
ALLOWED_EXTENSIONS = {"pdf", "docx", "doc", "xlsx", "xls"}

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_documents(
    domain: str = Form(...),
    questionnaire: UploadFile = File(...),
    requirements: UploadFile = File(...),
    solution: UploadFile = File(...),
):
    start_time = time.time()

    if domain.lower() not in VALID_DOMAINS:
        raise HTTPException(status_code=400, detail="Invalid domain selected.")

    # Validate all three files
    for f in [questionnaire, requirements, solution]:
        ext = f.filename.rsplit(".", 1)[-1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"'{f.filename}' — unsupported format. Allowed: PDF, DOCX, XLSX"
            )

    # Parse all three documents (auto-detects PDF/Word/Excel)
    try:
        questionnaire_text = await parser.parse_file(questionnaire)
        requirements_text  = await parser.parse_file(requirements)
        solution_text      = await parser.parse_file(solution)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Document parsing failed: {e}")
    
    # After parsing documents, add these debug prints
    print(f"📄 Questionnaire text length: {len(questionnaire_text)} chars")
    print(f"📄 Requirements text length: {len(requirements_text)} chars")
    print(f"📄 Solution text length: {len(solution_text)} chars")
    print(f"📄 Questionnaire preview: {questionnaire_text[:200]}")

    # Fetch checklist from Blob Storage (reads PDF automatically)
    try:
        checklist = blob_service.get_checklist(domain)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    # Call Azure OpenAI
    try:
        raw_results = openai_service.analyze_compliance(
            checklist=checklist,
            questionnaire_text=questionnaire_text,
            requirements_text=requirements_text,
            solution_text=solution_text,
            domain=domain,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI analysis failed: {e}")

    results = [ComplianceResult(**r) for r in raw_results]
    compliant     = sum(1 for r in results if r.status == "compliant")
    non_compliant = sum(1 for r in results if r.status == "non_compliant")
    partial       = sum(1 for r in results if r.status == "partial")
    total         = len(results)

    return AnalysisResponse(
        domain=domain,
        total_items=total,
        compliant=compliant,
        non_compliant=non_compliant,
        partial=partial,
        compliance_percentage=round((compliant / total * 100) if total > 0 else 0, 1),
        results=results,
        processing_time_seconds=round(time.time() - start_time, 2),
    )