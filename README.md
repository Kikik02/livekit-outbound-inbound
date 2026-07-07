# LiveKit Outbound Inbound Voice Agents

This repository contains example scripts for running LiveKit voice agents and managing SIP calls.

---

# Setup

Create a virtual environment and install required packages.

```bash
python -m venv .venv
```

Activate environment
Windows

```
.venv\Scripts\activate
```

Install dependencies

```
pip install livekit-agents livekit-plugins-silero livekit-plugins-deepgram livekit-plugins-cartesia python-dotenv
```

Create a `.env.local` file based on `.env.example`.

For `agent.py`, use Python 3.10 or newer. This repo has been verified with a project-local Python 3.12 environment:

```bash
source .venv312/bin/activate
python agent.py dev
```

Dispatch `agent.py` to place an outbound call:

```bash
set -a
source .env.local
set +a
lk dispatch create \
  --room my-sip-nemo \
  --agent-name my-agent \
  --metadata '{"phone_number":"+919444417220"}'
```

---

# Running the Agents

Start the agent server:

```
uv run app.py dev
uv run base.py dev
```

Create a dispatch to start the agent:

```
lk dispatch create --new-room --agent-name sales-agent
```

---

# Useful Scripts

### Check active calls and manually end a call

```
uv run .\active_call.py dev
```

---

### Fetch call recordings

```
uv run .\recordings.py dev
```

---

# Example Configuration Files

The repository also contains example configuration files:

```
dispatch_example.json
inbound-trunk_example.json
outbound-trunk_example.json
sip-participant_example.json
```

These can be used when creating SIP trunks or dispatch rules.

---

# Notes

* Ensure `.env.local` contains the required API keys.
* SIP trunks must be configured in **both Twilio and LiveKit** before placing calls.
* Make sure SIP trunks are properly connected between Twilio and LiveKit.
* Session reports will be generated after each call.
