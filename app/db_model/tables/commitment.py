from datetime import date
from typing import TYPE_CHECKING, Optional
from sqlmodel import SQLModel, Field, Relationship

from app.db_model.tables.law_commitment_link import DraftLawCommitmentLink
from app.domain_model.ministry import Ministry

if TYPE_CHECKING:
    from app.db_model.tables.context import Context
    from app.db_model.tables.draft_law import DraftLaw
    from app.db_model.tables.kpi import KPI
    from app.db_model.tables.milestone import Milestone

class Commitment(SQLModel, table=True):
    """
    TODO: Add description
    """
    __tablename__ = "commitment"
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    ministry: Ministry
    summary: str | None = None
    body: str | None = None
    start_date: date | None = Field(default=None)
    end_date: date | None = Field(default=None)
    budget: int | None = None

    # milestones: list['Milestone'] = Relationship(back_populates="commitment")
    # kpis: list['KPI'] = Relationship(back_populates="commitment")
    # context: list['Context'] = Relationship(back_populates="commitment")
    draft_laws: list["DraftLaw"] = Relationship(back_populates="commitments", link_model=DraftLawCommitmentLink)