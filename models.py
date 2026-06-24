from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String

from database import Base


class RequestHistory(Base):
    __tablename__ = "requests"

    id = Column(Integer, primary_key=True, index=True)

    filename = Column(String)

    ships_count = Column(Integer)

    process_time = Column(String)
