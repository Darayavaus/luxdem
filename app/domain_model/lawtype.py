from typing import TYPE_CHECKING, Any, Dict, Optional
from enum import Enum

class LawType(str, Enum):
    ProjetDeLoi = "Projet de loi"
    PropositionDeLoi = "Proposition de loi"
    ProjetDeReglementGrandDucal: str = "Projet de Reglement Grand-Ducal"