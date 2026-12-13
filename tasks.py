import time
from celery_app import celery_app

@celery_app.task(name="send_welcome_email")
def send_welcome_email(email: str, username: str):

    time.sleep(5) 
  
    return {"status": "success", "email": email}