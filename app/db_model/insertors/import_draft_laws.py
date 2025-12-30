import pandas as pd
import datetime
from app.constants import DATA_DIR
from app.domain_model.lawstatus_mapping import INPUT_LAW_STATUS_MAPPING
from sqlmodel import Session
from ecodev_core import engine #creating link to postgres database url 

# Importing necessary models
from app.db_model.tables.draft_law import DraftLaw, LawStatus

## Import excel file 
def import_draft_laws():

    with Session(engine) as session:
        df = pd.read_excel(DATA_DIR / '112-texte-loi.xlsx')
        #create SQLModel instances for each row and add to session
        for index, row in df.iterrows():
            draft_law = DraftLaw(
                law_number=row['law_number'],
                law_type=row['law_type'],
                law_deposit_date=convertdate(str(row['law_deposit_date'])),
                law_evacuation_date=convertdate(str(row['law_evacuation_date'])),
                law_status=INPUT_LAW_STATUS_MAPPING.get(row['law_status'], LawStatus.Vide),
                law_title=row['law_title'],
                law_content=row['law_content'],
                law_authors=row['law_authors']
            )
            session.add(draft_law)
            session.commit()
        print(f"✅ Imported {len(df)} rows successfully")

def convertdate(date_str: str) -> datetime.date:
    """Convert a date string in 'dd/mm/yyyy' format to a datetime.date object."""
    if date_str == "nan": 
        return None
    return datetime.datetime.strptime(date_str, "%d/%m/%Y").date()
