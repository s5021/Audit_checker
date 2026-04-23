import time
from fastapi import APIRouter, HTTPException
from services.blob_service import blob_service
from services.openai_service import openai_service
from models import InfraComparisonResponse

router = APIRouter(prefix="/api", tags=["compare"])

INFRA_DOMAINS = {
    "infra-avd":   "Azure AVD Specialization",
    "infra-db":    "DB Migration to Azure",
    "infra-apps":  "Migrate Enterprise Apps",
}

@router.get("/compare/infra", response_model=InfraComparisonResponse)
async def compare_infra_checklists():
    """
    Fetches all 3 infra checklists and compares them using AI.
    Returns common items, unique items, differences, and recommendations.
    """
    print("🔍 Starting infra checklist comparison...")
    start = time.time()

    # Fetch all 3 infra checklists
    checklists = {}
    for domain, label in INFRA_DOMAINS.items():
        try:
            items = blob_service.get_checklist(domain)
            checklists[label] = items
            print(f"   ✅ {label}: {len(items)} items")
        except Exception as e:
            raise HTTPException(
                status_code=404,
                detail=f"Could not load checklist for {label}: {e}"
            )

    # Compare using AI
    try:
        result = openai_service.compare_infra_checklists(checklists)
        print(f"✅ Comparison done in {round(time.time()-start, 2)}s")
        return InfraComparisonResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"AI comparison failed: {e}"
        )