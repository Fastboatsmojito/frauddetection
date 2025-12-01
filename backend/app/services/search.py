"""Azure AI Search service for full-text search capabilities."""

from typing import List, Dict, Optional
from datetime import datetime

from azure.search.documents.aio import SearchClient
from azure.search.documents.models import VectorizedQuery
from azure.core.credentials import AzureKeyCredential

from ..config import get_settings

settings = get_settings()


class SearchService:
    """Service for searching transactions and fraud alerts using Azure AI Search."""
    
    def __init__(self):
        self.client: Optional[SearchClient] = None
        self._connected = False
        
        if settings.AZURE_SEARCH_ENDPOINT and settings.AZURE_SEARCH_API_KEY:
            try:
                self.client = SearchClient(
                    endpoint=settings.AZURE_SEARCH_ENDPOINT,
                    index_name=settings.AZURE_SEARCH_INDEX,
                    credential=AzureKeyCredential(settings.AZURE_SEARCH_API_KEY),
                )
                self._connected = True
            except Exception as e:
                print(f"Azure Search connection failed: {e}")
    
    @property
    def is_connected(self) -> bool:
        return self._connected
    
    async def search_transactions(
        self,
        query: str,
        filters: Optional[Dict] = None,
        top: int = 20,
        skip: int = 0,
    ) -> Dict:
        """Search transactions using full-text search."""
        if not self._connected:
            return self._mock_search(query, top, skip)
        
        try:
            # Build filter string
            filter_str = self._build_filter(filters) if filters else None
            
            results = await self.client.search(
                search_text=query,
                filter=filter_str,
                top=top,
                skip=skip,
                include_total_count=True,
            )
            
            items = []
            async for result in results:
                items.append(dict(result))
            
            return {
                "items": items,
                "total": results.get_count() or len(items),
                "query": query,
            }
        except Exception as e:
            return {"error": str(e), "items": [], "total": 0}
    
    async def search_alerts(
        self,
        query: str,
        risk_level: Optional[str] = None,
        status: Optional[str] = None,
        top: int = 20,
    ) -> Dict:
        """Search fraud alerts."""
        filters = {}
        if risk_level:
            filters["risk_level"] = risk_level
        if status:
            filters["status"] = status
        
        return await self.search_transactions(query, filters, top)
    
    async def semantic_search(
        self,
        query: str,
        vector: Optional[List[float]] = None,
        top: int = 10,
    ) -> Dict:
        """Perform semantic search using vector embeddings."""
        if not self._connected or not vector:
            return self._mock_semantic_search(query, top)
        
        try:
            vector_query = VectorizedQuery(
                vector=vector,
                k_nearest_neighbors=top,
                fields="embedding",
            )
            
            results = await self.client.search(
                search_text=query,
                vector_queries=[vector_query],
                top=top,
            )
            
            items = []
            async for result in results:
                items.append({
                    **dict(result),
                    "score": result.get("@search.score", 0),
                })
            
            return {
                "items": items,
                "total": len(items),
                "query": query,
                "search_type": "semantic",
            }
        except Exception as e:
            return {"error": str(e), "items": [], "total": 0}
    
    async def suggest(
        self,
        query: str,
        field: str = "description",
        top: int = 5,
    ) -> List[str]:
        """Get search suggestions for autocomplete."""
        if not self._connected:
            return self._mock_suggestions(query)
        
        try:
            results = await self.client.suggest(
                search_text=query,
                suggester_name="sg",
                top=top,
            )
            
            return [r["text"] for r in results]
        except Exception:
            return []
    
    def _build_filter(self, filters: Dict) -> str:
        """Build OData filter string from dictionary."""
        conditions = []
        
        for key, value in filters.items():
            if isinstance(value, str):
                conditions.append(f"{key} eq '{value}'")
            elif isinstance(value, (int, float)):
                conditions.append(f"{key} eq {value}")
            elif isinstance(value, bool):
                conditions.append(f"{key} eq {str(value).lower()}")
            elif isinstance(value, dict):
                if "gte" in value:
                    conditions.append(f"{key} ge {value['gte']}")
                if "lte" in value:
                    conditions.append(f"{key} le {value['lte']}")
        
        return " and ".join(conditions) if conditions else None
    
    def _mock_search(self, query: str, top: int, skip: int) -> Dict:
        """Return mock search results for testing."""
        return {
            "items": [
                {
                    "id": "TX-001",
                    "type": "payment",
                    "amount": 5000.00,
                    "description": f"Sample transaction matching '{query}'",
                    "risk_score": 0.65,
                    "date": datetime.utcnow().isoformat(),
                },
                {
                    "id": "TX-002", 
                    "type": "wire_transfer",
                    "amount": 15000.00,
                    "description": f"Wire transfer related to '{query}'",
                    "risk_score": 0.82,
                    "date": datetime.utcnow().isoformat(),
                },
            ][:top],
            "total": 2,
            "query": query,
            "note": "Mock results - Connect Azure AI Search for full functionality",
        }
    
    def _mock_semantic_search(self, query: str, top: int) -> Dict:
        """Return mock semantic search results."""
        return {
            "items": [
                {
                    "id": "TX-003",
                    "description": f"Semantically similar to '{query}'",
                    "score": 0.95,
                },
            ][:top],
            "total": 1,
            "query": query,
            "search_type": "semantic",
            "note": "Mock results - Connect Azure AI Search for full functionality",
        }
    
    def _mock_suggestions(self, query: str) -> List[str]:
        """Return mock suggestions."""
        base_suggestions = [
            "international wire transfer",
            "card payment online",
            "suspicious activity",
            "high-value transaction",
            "repeated attempts",
        ]
        return [s for s in base_suggestions if query.lower() in s.lower()][:5]


# Global search service instance
search_service = SearchService()

