from twilio.rest import Client
import os

from dotenv import load_dotenv

load_dotenv(".env.local")

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
call_sid = os.getenv("TWILIO_CALL_SID")

if not account_sid or not auth_token or not call_sid:
    raise RuntimeError("TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_CALL_SID must be set")

client = Client(account_sid, auth_token)

client.calls(call_sid).update(
    status="completed"
)
