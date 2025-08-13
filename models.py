from sqlalchemy import Column, Integer, String, Boolean, Date, Time, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    password = Column(String)
    events = relationship("Event", back_populates="user")

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    event_name = Column(String, index=True)
    date = Column(Date)
    time = Column(Time)
    day = Column(String)
    repeat = Column(String, default="once")  # Options: once, daily, monday-friday
    notified = Column(Boolean, default=False)
    delete_on_trigger = Column(Boolean, default=False)  # New field for auto-deletion
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="events")
