from dotenv import load_dotenv
import datetime
import os
from livekit import agents, api
from livekit.agents import AgentServer, AgentSession, Agent
from livekit.plugins import sarvam, silero, openai
from livekit.plugins.turn_detector.multilingual import MultilingualModel

load_dotenv(".env.local")

SIP_TRUNK_ID = os.getenv("SIP_TRUNK_ID") or os.getenv("OUTBOUND_SIP_TRUNK_ID")
SIP_CALL_TO = os.getenv("SIP_CALL_TO")

server = AgentServer()


class SalesAgent(Agent):
    def __init__(self):
        super().__init__(
            instructions="""
You are Meera from Casagrand.
Speak naturally and professionally.
Wait for the customer response.
Do not interrupt.
Main goal: Book site visit for Casagrand Jarvis in Siruseri.
Keep replies short and human.
"""
        )


@server.rtc_session(agent_name="sales-agent")
async def entrypoint(ctx: agents.JobContext):
    if not SIP_TRUNK_ID or not SIP_CALL_TO:
        raise RuntimeError("SIP_TRUNK_ID and SIP_CALL_TO must be set in .env.local")

    # Outbound call to client
    await ctx.api.sip.create_sip_participant(
        api.CreateSIPParticipantRequest(
            room_name=ctx.room.name,
            sip_trunk_id=SIP_TRUNK_ID,
            sip_call_to=SIP_CALL_TO,
            participant_identity="client-sip",
            wait_until_answered=True,
        )
    )

    session = AgentSession(
        llm=openai.LLM(
            model="final",
            base_url="https://survival-hiking-staff-calcium.trycloudflare.com/v1",
            api_key="not-needed",
            temperature=0.2,),
        turn_detection=MultilingualModel(),
        vad=silero.VAD.load(),
        stt=sarvam.STT(language="en-IN"),
        tts=sarvam.TTS(
            target_language_code="en-IN",
            speaker="anushka"
        ),
        min_endpointing_delay=0.8,
        max_endpointing_delay=3.5,
    )

    await session.start(room=ctx.room, agent=SalesAgent())

    await session.generate_reply(
        instructions="Start by greeting the customer politely."
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
