"""
EchoBrief — Search Routes
Semantic search across all meeting transcripts.
"""
from fastapi import APIRouter, Depends
from app.schemas.schemas import SearchQuery, SearchResponse
from app.services.search_service import search_service
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter(prefix="/search", tags=["Search"])


@router.post("", response_model=SearchResponse)
async def semantic_search(
    query: SearchQuery,
    current_user: User = Depends(get_current_user),
):
    """
    Semantic search across all indexed meeting transcripts.
    Uses FAISS + sentence-transformers for embedding-based similarity search.
    Target latency: < 300ms.
    """
    results, search_time_ms = search_service.search(
        query=query.query,
        limit=query.limit,
    )

    return SearchResponse(
        query=query.query,
        results=results,
        total_results=len(results),
        search_time_ms=round(search_time_ms, 2),
    )


@router.get("/stats")
async def search_stats(current_user: User = Depends(get_current_user)):
    """Get search index statistics."""
    return search_service.get_index_stats()
