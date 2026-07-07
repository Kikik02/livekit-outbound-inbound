import asyncio

from livekit import api
from livekit.protocol.sip import CreateSIPParticipantRequest, SIPParticipantInfo
import os
from dotenv import load_dotenv
load_dotenv(override=True)
url=os.getenv("LIVEKIT_URL")
api_key=os.getenv("LIVEKIT_API_KEY")
api_secret=os.getenv("LIVEKIT_API_SECRET")
sip_trunk_id=os.getenv("SIP_TRUNK_ID") or os.getenv("OUTBOUND_SIP_TRUNK_ID")
sip_call_to=os.getenv("SIP_CALL_TO")

async def main():
    livekit_api = api.LiveKitAPI(url=url, api_key=api_key, api_secret=api_secret)
    request = CreateSIPParticipantRequest(
        sip_trunk_id=sip_trunk_id,
        sip_call_to=sip_call_to,
        room_name="any",
        participant_identity="sip-test",
        participant_name="Test Caller",
    )

    participant = await livekit_api.sip.create_sip_participant(request)

    print(f"Successfully created {participant}")

    await livekit_api.aclose()


asyncio.run(main())
