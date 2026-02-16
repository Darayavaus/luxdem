import pandas as pd
from app.constants import DATA_DIR
from sqlmodel import Session
from ecodev_core import engine #creating link to postgres database url 

from app.db_model.tables.permits import Permit

## Import excel file 
def import_permits():

    with Session(engine) as session:
        df = pd.read_excel(DATA_DIR/'Autorisations de bâtir.xlsx',sheet_name = 'Benchmark')
        #create SQLModel instances for each row and add to session
        for index, row in df.iterrows():
            record = Permit(
                year=int(row['Année']),
                building_permits=float(row['Autorisations de construire']),
                benchmark=int(row['Benchmark']),
            )
            session.add(record)
        session.commit()
        print(f"✅ Imported {len(df)} rows successfully")