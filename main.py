from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import models, schemas
from database import engine, get_db
from scheduler import start_scheduler, check_upcoming_events

# Create the database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Start the background scheduler
scheduler = start_scheduler()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React app's address
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user or db_user.password != user.password:  # In production, use proper password hashing
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"id": db_user.id, "email": db_user.email, "name": db_user.name}

@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check if email already exists
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    db_user = models.User(
        name=user.name,
        email=user.email,
        phone=user.phone,
        password=user.password  # Note: In a real application, you should hash the password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/{user_id}", response_model=schemas.User)
def get_user(user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@app.put("/users/{user_id}", response_model=schemas.User)
def update_user(user_id: int, user: schemas.UserUpdate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if new email already exists for another user
    if user.email != db_user.email:
        existing_user = db.query(models.User).filter(models.User.email == user.email).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
    
    # Update user details
    db_user.name = user.name
    db_user.email = user.email
    db_user.phone = user.phone
    
    db.commit()
    db.refresh(db_user)
    return db_user

@app.delete("/users/{user_id}", response_model=schemas.User)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(db_user)
    db.commit()
    return db_user

@app.get("/users/{user_id}/events")
def get_user_events(user_id: int, db: Session = Depends(get_db)):
    # Check if user exists
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get all events for the user
    events = db.query(models.Event).filter(models.Event.user_id == user_id).all()
    return events

@app.post("/users/{user_id}/events/", response_model=schemas.Event)
def create_event(user_id: int, event: schemas.EventCreate, db: Session = Depends(get_db)):
    # Check if user exists
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create new event
    db_event = models.Event(
        event_name=event.event_name,
        date=event.date,
        time=event.time,
        day=event.day,
        repeat=event.repeat,
        notified=False,
        user_id=user_id
    )
    
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

@app.get("/users/{user_id}/events/", response_model=list[schemas.Event])
def get_user_events(user_id: int, db: Session = Depends(get_db)):
    # Check if user exists
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get all events for the user
    events = db.query(models.Event).filter(models.Event.user_id == user_id).all()
    return events

@app.get("/events/", response_model=list[schemas.Event])
def get_all_events(db: Session = Depends(get_db)):
    events = db.query(models.Event).all()
    return events

@app.delete("/events/{event_id}", response_model=schemas.Event)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    # Check if event exists
    db_event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    
    db.delete(db_event)
    db.commit()
    return db_event

@app.post("/test-notifications")
def test_notifications():
    """Test endpoint to trigger notification checks immediately"""
    check_upcoming_events(test_mode=True)
    return {"message": "Notification check triggered"}


