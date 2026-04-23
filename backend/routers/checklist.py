from fastapi import APIRouter, HTTPException
from services.blob_service import blob_service
from models import ChecklistResponse, ChecklistItem

router = APIRouter(prefix="/api/checklist", tags=["checklist"])

VALID_DOMAINS = {
    "data", "ai", "infra", "msp",
    "infra-avd", "infra-db", "infra-apps"
}

@router.get("/{domain}", response_model=ChecklistResponse)
async def get_checklist(domain: str):
    """
    Called by the frontend when user selects a domain.
    Returns the checklist from Azure Blob Storage.
    """
    if domain.lower() not in VALID_DOMAINS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid domain. Must be one of: {', '.join(VALID_DOMAINS)}"
        )
    try:
        raw_items = blob_service.get_checklist(domain)
        items = [ChecklistItem(**item) for item in raw_items]
        return ChecklistResponse(
            domain=domain,
            items=items,
            total=len(items)
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
@router.get("/cache/clear")
async def clear_cache():
    """Clears the in-memory checklist cache."""
    from services.blob_service import blob_service
    blob_service._cache.clear()
    print("🗑️  Cache cleared")
    return {"message": "✅ Cache cleared successfully"}