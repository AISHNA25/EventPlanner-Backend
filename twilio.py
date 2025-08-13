from twilio.rest import Client
import os
from typing import Dict, Optional

# It's better to use environment variables for sensitive credentials
TWILIO_ACCOUNT_SID = 'AC28faa0dcdd48200ddf745cd5b9557132'
TWILIO_AUTH_TOKEN = 'd52ee2ab6b2172e95a2d9bb62ccc3727'  # Replace with your actual auth token
TWILIO_WHATSAPP_FROM = 'whatsapp:+14155238886'

def send_whatsapp_notification(
    to_number: str,
    template_sid: Optional[str] = None,
    template_variables: Dict[str, str] = None,
    message_body: Optional[str] = None
) -> str:
    """
    Send a WhatsApp notification using Twilio.
    
    Args:
        to_number (str): The recipient's phone number (should include country code)
        template_sid (str, optional): The Twilio template SID if using a template
        template_variables (dict, optional): Variables for the template
        message_body (str, optional): Direct message text if not using a template
    
    Returns:
        str: The message SID if successful
    """
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        # Format the recipient number if needed
        if not to_number.startswith('whatsapp:'):
            to_number = f'whatsapp:{to_number}'
        
        message_params = {
            'from_': TWILIO_WHATSAPP_FROM,
            'to': to_number
        }
        
        # If using a template
        if template_sid:
            message_params['content_sid'] = template_sid
            if template_variables:
                message_params['content_variables'] = str(template_variables)
        # If sending direct message
        elif message_body:
            message_params['body'] = message_body
        else:
            raise ValueError("Either template_sid or message_body must be provided")
            
        message = client.messages.create(**message_params)
        return message.sid
        
    except Exception as e:
        print(f"Error sending WhatsApp notification: {str(e)}")
        raise

# Example usage:
if __name__ == "__main__":
    # Example with template
    template_vars = {"1": "12/1", "2": "3pm"}
    message_sid = send_whatsapp_notification(
        to_number="+917042504387",
        template_sid='HXb5b62575e6e4ff6129ad7c8efe1f983e',
        template_variables=template_vars
    )
    print(f"Message sent with SID: {message_sid}")
    
    # Example with direct message
    # message_sid = send_whatsapp_notification(
    #     to_number="+917042504387",
    #     message_body="Hello! This is a direct message."
    # )