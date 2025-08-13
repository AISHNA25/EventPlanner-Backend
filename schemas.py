from pydantic import BaseModel
from datetime import date, time

class UserLogin(BaseModel):
    email: str
    password: str

class UserBase(BaseModel):
    name: str
    email: str
    phone: str

class UserCreate(UserBase):
    password: str

class UserUpdate(UserBase):
    pass  # Only includes name, email, phone from UserBase

class User(UserBase):
    id: int

    class Config:
        orm_mode = True

class EventCreate(BaseModel):
    event_name: str
    date: date
    time: time
    day: str
    repeat: str = "once"  # Default value is "once"
    delete_on_trigger: bool = False  # Default value is False

class Event(EventCreate):
    id: int
    notified: bool
    user_id: int

    class Config:
        orm_mode = True
