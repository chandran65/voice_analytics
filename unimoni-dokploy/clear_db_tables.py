import os

from dotenv import load_dotenv
from sqlmodel import Session, SQLModel, create_engine

load_dotenv()

print(f"clearing: {os.environ['DATABASE_URI']}")
engine = create_engine(os.environ["DATABASE_URI"])

with Session(engine) as session:
    tables = SQLModel.metadata.tables.keys()
    print(tables)
