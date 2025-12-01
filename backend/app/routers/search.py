"""Search API routes."""

from typing import Optional

from fastapi import APIRouter, Query

from ..services.search import search_service

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/transactions")
async def search_transactions(
    q: str = Query(..., min_length=1, description="Search query"),
    type: Optional[str] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    flagged: Optional[bool] = None,
    top: int = Query(20, ge=1, le=100),
    skip: int = Query(0, ge=0),
):
    """Search transactions using full-text search."""
    filters = {}
    if type:
        filters["type"] = type
    if min_amount is not None:
        filters["amount"] = filters.get("amount", {})
        filters["amount"]["gte"] = min_amount
    if max_amount is not None:
        filters["amount"] = filters.get("amount", {})
        filters["amount"]["lte"] = max_amount
    if flagged is not None:
        filters["is_flagged"] = flagged
    
    return await search_service.search_transactions(q, filters, top, skip)


@router.get("/alerts")
async def search_alerts(
    q: str = Query(..., min_length=1, description="Search query"),
    risk_level: Optional[str] = None,
    status: Optional[str] = None,
    top: int = Query(20, ge=1, le=100),
):
    """Search fraud alerts."""
    return await search_service.search_alerts(q, risk_level, status, top)


@router.get("/suggest")
async def get_suggestions(
    q: str = Query(..., min_length=1, description="Query for suggestions"),
    field: str = Query("description", description="Field to get suggestions from"),
):
    """Get search suggestions for autocomplete."""
    suggestions = await search_service.suggest(q, field)
    return {"suggestions": suggestions}


@router.get("/semantic")
async def semantic_search(
    q: str = Query(..., min_length=1, description="Natural language query"),
    top: int = Query(10, ge=1, le=50),
):
    """Perform semantic search using natural language."""
    # In production, you'd generate embeddings here
    return await search_service.semantic_search(q, top=top)

