from datetime import date
from typing import Optional

from app.domain_model.lawstatus import LawStatus
from app.domain_model.lawtype import LawType
from sqlmodel import SQLModel, Field


class ScrapedDraftLaw(SQLModel, table=True):
    __tablename__ = "scraped_draft_law"

    id: Optional[int] = Field(default=None, primary_key=True)
    law_number: str
    law_type: LawType
    law_deposit_date: Optional[date]
    law_evacuation_date: Optional[date]
    law_status: LawStatus
    law_title: str
    law_content: Optional[str] = Field(default=None)
    law_authors: Optional[str] = Field(default=None)

    # Metadata about the scrape
    scrape_date: Optional[date] = Field(default=None)
    source_url: Optional[str] = Field(default=None)
