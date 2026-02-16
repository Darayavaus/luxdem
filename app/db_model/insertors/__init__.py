"""
This is the recoupment of modules where to implement all db insertions.
"""

from app.db_model.insertors.import_draft_laws import import_draft_laws
from app.db_model.insertors.import_permits import import_permits

__all__ = ["import_draft_laws", "import_permits"]
