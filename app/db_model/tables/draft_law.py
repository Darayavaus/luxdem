from datetime import datetime, date
from typing import TYPE_CHECKING, Any, Dict, Optional

from app.domain_model.lawstatus import LawStatus
from app.domain_model.lawtype import LawType
from sqlmodel import SQLModel, Field, Relationship

from app.db_model.tables.law_commitment_link import DraftLawCommitmentLink

if TYPE_CHECKING:
    from app.db_model.tables.commitment import Commitment

# ---------------------------------------------------------------------
# Declare SQLModel Class DraftLaw
# ---------------------------------------------------------------------

class DraftLaw(SQLModel, table=True):
    __tablename__ = "draft_law"

    id: Optional[int] = Field(default=None, primary_key=True)
    law_number: str  # Some law numbers end with 'a' or 'b'
    law_type: LawType
    law_deposit_date: Optional[date]
    law_evacuation_date: Optional[date]
    law_status: LawStatus
    law_title: str
    law_content: Optional[str] = Field(default=None) # allow empty content
    law_authors: Optional[str] = Field(default=None) # allow empty content

    # Relationship (adjust back_populates according to your Commitment model)
    # commitments: list["Commitment"] = Relationship(back_populates="draft_laws", link_model=DraftLawCommitmentLink)
    commitments: list["Commitment"] = Relationship(back_populates="draft_laws", link_model=DraftLawCommitmentLink)
