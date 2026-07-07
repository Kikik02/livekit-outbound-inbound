from dotenv import load_dotenv
from livekit import agents, api
from livekit.agents import (
    AgentServer,
    AgentSession,
    Agent,
    function_tool,
    RunContext,
    get_job_context,
)
from livekit.plugins import sarvam, silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel

load_dotenv(".env.local")

server = AgentServer()


async def hangup():
    ctx = get_job_context()
    if ctx:
        await ctx.api.room.delete_room(
            api.DeleteRoomRequest(room=ctx.room.name)
        )


class ClientAgent(Agent):
    def __init__(self):
        super().__init__(
            instructions="""
You are a realistic property buyer.

Speak natural simple English.
Do not interrupt.
Answer directly.
Keep responses short to medium length.

You need:
- 2 BHK
- Budget seventy to eighty-five lakhs
- OMR or Velachery
- Good IT connectivity
- Gated community
- Security, parking, power backup
- Buying in three to six months

If everything matches, ask about site visit.

At the end say:
"Okay, I will discuss with my family and get back to you. Thank you. Bye."

Then call end_call.
"""
        )

    @function_tool
    async def end_call(self, ctx: RunContext):
        await ctx.wait_for_playout()
        await hangup()


@server.rtc_session(agent_name="client-agent")
async def entrypoint(ctx: agents.JobContext):

    session = AgentSession(
        

        turn_detection=MultilingualModel(),
        vad=silero.VAD.load(),
        llm="openai/gpt-4.1-mini",
        stt=sarvam.STT(language="en-IN"),
        tts=sarvam.TTS(
            target_language_code="en-IN",
            speaker="abhilash"
        ),

        min_endpointing_delay=0.8,
        max_endpointing_delay=3.5,
    )

    await session.start(room=ctx.room, agent=ClientAgent())


if __name__ == "__main__":
    agents.cli.run_app(server)