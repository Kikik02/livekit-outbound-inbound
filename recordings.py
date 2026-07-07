from twilio.rest import Client
import os
import requests
from dotenv import load_dotenv
from datetime import datetime
from pathlib import Path
import pytz


load_dotenv(".env.local")

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")

client = Client(account_sid, auth_token)


utc = pytz.utc
ist = pytz.timezone("Asia/Kolkata")

RECORDINGS_DIR = "recordings"

Path(RECORDINGS_DIR).mkdir(exist_ok=True)


def fetch_recordings():

    today = datetime.utcnow().date()

    print(f"Fetching recordings for: {today}")
    print("--------------------------------------------------")

    recordings = client.recordings.list(date_created_after=today)

    saved_files = []

    if not recordings:
        print("No recordings found for today.")
        return []

    for recording in recordings:

        print("Recording SID:", recording.sid)
        print("Call SID:", recording.call_sid)
        print("Duration:", recording.duration, "seconds")

        call_time_utc = recording.date_created.replace(tzinfo=utc)
        call_time_ist = call_time_utc.astimezone(ist)

        formatted_time = call_time_ist.strftime("%Y-%m-%d_%H-%M-%S")

        audio_url = f"https://api.twilio.com{recording.uri.replace('.json', '.mp3')}"

        response = requests.get(
            audio_url,
            auth=(account_sid, auth_token)
        )

        if response.status_code == 200:

            file_name = f"{formatted_time}_{recording.duration}s_{recording.call_sid}.mp3"
            file_path = os.path.join(RECORDINGS_DIR, file_name)

            with open(file_path, "wb") as f:
                f.write(response.content)

            print(f"Saved: {file_path}")

            saved_files.append(file_name)

        else:
            print("Failed to download recording:", recording.sid)

        print("--------------------------------------------------")

    print("Done.")

    return saved_files


# CLI mode
if __name__ == "__main__":
    fetch_recordings()