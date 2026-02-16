from typing import Optional
from sqlmodel import SQLModel, Field


class Permit(SQLModel, table=True):
    """
    Stores annual building authorisations and a benchmark target for units to build.
    One row per year.
    """
    year: int = Field(primary_key=True, index=True)

    # Number of "autorisations de bâtir" (permits/authorisations) recorded that year
    building_permits: float = Field(default=None, ge=0)

    # Benchmark number of housing units to be built that year (target)
    benchmark: int = Field(default=None, ge=0)