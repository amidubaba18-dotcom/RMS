"""Filing module service boundaries.

Phase 1 exposes only static, non-data landing metadata. Future phases will add
workspace-aware services after B1-B3 schema and authorization specs are approved
and implemented under separate authorization.
"""

from app.services.filing.access import FilingLandingContext, get_filing_landing_context

__all__ = ["FilingLandingContext", "get_filing_landing_context"]
