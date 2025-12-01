"""API routers for fraud detection system."""

from .transactions import router as transactions_router
from .alerts import router as alerts_router
from .clients import router as clients_router
from .chat import router as chat_router
from .analytics import router as analytics_router
from .search import router as search_router

__all__ = [
    "transactions_router",
    "alerts_router",
    "clients_router",
    "chat_router",
    "analytics_router",
    "search_router",
]

