from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Replace root and YOUR_PASSWORD with your MySQL credentials
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:Pavithradyn_15@localhost/saas_app"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
