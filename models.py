from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True)
    position = Column(String)
    company = Column(String)
    email = Column(String)
    description = Column(String)
    send_time = Column(String)
    followup_days = Column(Integer)
    status = Column(String, default="pending")