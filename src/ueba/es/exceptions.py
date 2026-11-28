"""Custom exceptions for Elasticsearch operations."""

from __future__ import annotations


class EsError(RuntimeError):
    """Base exception for Elasticsearch client errors."""


class EsConnectionError(EsError):
    """Raised when Elasticsearch is unreachable or times out."""


class EsQueryError(EsError):
    """Raised when an Elasticsearch query or API request fails."""


class IndexNotFoundError(EsError):
    """Raised when a target index or index pattern does not exist."""
