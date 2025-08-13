from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.orm import Session
from database import SessionLocal
import models
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

# Email configuration
EMAIL_ADDRESS = os.getenv('EMAIL_ADDRESS')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD')
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def send_email(to_email: str, subject: str, body: str):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send email: {str(e)}")
        return False

def check_upcoming_events(test_mode=False):
    db: Session = SessionLocal()
    try:
        # Get current time
        now = datetime.now()
        # Check for events happening in the next 24 hours
        tomorrow = now + timedelta(days=1)
        # Check for events happening in the next hour
        next_hour = now + timedelta(hours=1)
        
        # For testing, also include events happening today
        if test_mode:
            print("Running in test mode - checking today's events as well")
            
        # Check for events happening in exactly 1 hour
        one_hour_events = db.query(models.Event).join(models.User).filter(
            models.Event.date == next_hour.date(),
            models.Event.time.between(
                (next_hour - timedelta(minutes=5)).time(),
                (next_hour + timedelta(minutes=5)).time()
            ),
            models.Event.notified == False
        ).all()
        
        for event in one_hour_events:
            subject = f"Reminder: {event.event_name} starts in 1 hour!"
            body = f"Hello {event.user.name},\n\nThis is a reminder that your event '{event.event_name}' starts in 1 hour at {event.time.strftime('%I:%M %p')}.\n\nBest regards,\nYour Event Planner"
            
            if send_email(event.user.email, subject, body):
                # Handle auto-deletion for one-time events
                if event.repeat == "once" and event.delete_on_trigger:
                    db.delete(event)
                else:
                    event.notified = True
                db.commit()
        
        # Query for events
        if test_mode:
            # In test mode, check both today's and tomorrow's events
            upcoming_events = db.query(models.Event).join(models.User).filter(
                models.Event.notified == False
            ).all()
        else:
            upcoming_events = db.query(models.Event).join(models.User).filter(
                models.Event.date == tomorrow.date(),
                models.Event.notified == False
            ).all()

        for event in upcoming_events:
            # Send email notification
            subject = f"Reminder: {event.event_name} tomorrow"
            body = f"""
            Hi {event.user.name},

            This is a reminder that your event "{event.event_name}" is scheduled for tomorrow at {event.time}.

            Best regards,
            Your Event Planner
            """
            
            if send_email(event.user.email, subject, body):
                # Update the notified status
                event.notified = True
                db.commit()

    except Exception as e:
        print(f"Error checking upcoming events: {str(e)}")
    finally:
        db.close()

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        check_upcoming_events,
        trigger=IntervalTrigger(hours=1),  # Check every hour
        id='check_events',
        name='Check for upcoming events and send notifications',
        replace_existing=True
    )
    scheduler.start()
    return scheduler
