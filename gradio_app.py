#ui sys gradio
import gradio as gr
import subprocess
import threading
import os
import json
import sys
from compare import compare_reports

# ------------------------------------------------
# GLOBAL STATE
# ------------------------------------------------

process_ib = None
process_ob = None

logs_ib = ""
logs_ob = ""

logs_lock = threading.Lock()

REPORT_FOLDER = "session_reports"
RECORDINGS_FOLDER = "recordings"


# ------------------------------------------------
# LOG HANDLING
# ------------------------------------------------

def read_logs(process, agent_type):

    global logs_ib, logs_ob

    for line in iter(process.stdout.readline, ""):

        with logs_lock:

            if agent_type == "inbound":
                logs_ib += line
            else:
                logs_ob += line


def get_logs():

    with logs_lock:
        return logs_ib, logs_ob


# ------------------------------------------------
# START INBOUND AGENT
# ------------------------------------------------

def start_inbound(prompt):

    global process_ib

    env = os.environ.copy()
    env["INBOUND_PROMPT"] = prompt

    process_ib = subprocess.Popen(

        ["uv", "run", "agentib.py", "dev"],

        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        env=env
    )

    threading.Thread(
        target=read_logs,
        args=(process_ib, "inbound"),
        daemon=True
    ).start()

    return "Inbound agent started"


# ------------------------------------------------
# START OUTBOUND AGENT
# ------------------------------------------------

def start_outbound(prompt):

    global process_ob

    env = os.environ.copy()
    env["OUTBOUND_PROMPT"] = prompt

    process_ob = subprocess.Popen(

        ["uv", "run", "agentob.py", "dev"],

        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        env=env
    )

    threading.Thread(
        target=read_logs,
        args=(process_ob, "outbound"),
        daemon=True
    ).start()

    return "Outbound agent started"


# ------------------------------------------------
# DISPATCH CALL
# ------------------------------------------------

def dispatch_call():

    process = subprocess.Popen(
        ["lk", "dispatch", "create", "--new-room", "--agent-name", "sales-agent"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    threading.Thread(
        target=read_logs,
        args=(process, "outbound"),
        daemon=True
    ).start()

    return "Call dispatched"


# ------------------------------------------------
# END ACTIVE CALL
# ------------------------------------------------

def end_call():

    global process_ib, process_ob

    output = "Ending call...\n"

    try:

        twilio = subprocess.run(
            [sys.executable, "active_call.py"],
            capture_output=True,
            text=True
        )

        output += twilio.stdout
        output += twilio.stderr

    except Exception as e:

        output += f"\nTwilio error: {e}"

    if process_ib and process_ib.poll() is None:
        process_ib.terminate()
        output += "\nInbound agent stopped"

    if process_ob and process_ob.poll() is None:
        process_ob.terminate()
        output += "\nOutbound agent stopped"

    return output


# ------------------------------------------------
# REPORT FUNCTIONS
# ------------------------------------------------

def list_reports():

    os.makedirs(REPORT_FOLDER, exist_ok=True)

    files = [f for f in os.listdir(REPORT_FOLDER) if f.endswith(".json")]
    files.sort(reverse=True)

    return gr.update(
        choices=files,
        value=files[0] if files else None
    )


def list_reports_for_compare():

    files = [f for f in os.listdir(REPORT_FOLDER) if f.endswith(".json")]
    files.sort(reverse=True)

    return (
        gr.update(choices=files),
        gr.update(choices=files)
    )


def open_report(file):

    if not file:
        return ""

    path = os.path.join(REPORT_FOLDER, file)

    with open(path, "r", encoding="utf-8") as f:

        data = json.load(f)

    return json.dumps(data, indent=2)


# ------------------------------------------------
# COMPARE TRANSCRIPTS
# ------------------------------------------------

def run_compare(inbound, outbound):

    if not inbound or not outbound:
        return "Select inbound and outbound reports."

    return compare_reports(inbound, outbound)


# ------------------------------------------------
# RECORDINGS
# ------------------------------------------------

def download_recordings():

    subprocess.run([sys.executable, "recordings.py"])

    return list_recordings()


def list_recordings():

    recordings = []

    recordings_path = os.path.join(os.getcwd(), RECORDINGS_FOLDER)

    if not os.path.exists(recordings_path):
        return gr.update(choices=[], value=None)

    for file in os.listdir(recordings_path):

        if file.endswith(".mp3"):
            recordings.append(file)

    recordings.sort(reverse=True)

    return gr.update(
        choices=recordings,
        value=recordings[0] if recordings else None
    )


def play_recording(file):

    if not file:
        return None

    path = os.path.join(RECORDINGS_FOLDER, file)

    if os.path.exists(path):
        return path

    return None


# ------------------------------------------------
# UI
# ------------------------------------------------

with gr.Blocks(theme=gr.themes.Soft(), title="Voice Agent Dashboard") as demo:

    gr.Markdown(
        """
        # LiveKit Voice Agent Control Dashboard
        Manage voice agents, monitor live calls, review session reports and analyze call recordings.
        """
    )

    # NEW PROMPT BOXES
    inbound_prompt = gr.Textbox(label="Inbound Prompt", lines=12)

    outbound_prompt = gr.Textbox(label="Outbound Prompt", lines=12)

    with gr.Row():

        start_ib = gr.Button("Start Inbound Agent", variant="primary")

        start_ob = gr.Button("Start Outbound Agent", variant="primary")

        dispatch = gr.Button("Dispatch Call")

        end_btn = gr.Button("End Call", variant="stop")

    status = gr.Textbox(label="System Status")

    start_ib.click(start_inbound, inputs=inbound_prompt, outputs=status)

    start_ob.click(start_outbound, inputs=outbound_prompt, outputs=status)

    dispatch.click(dispatch_call, outputs=status)

    end_btn.click(end_call, outputs=status)

    gr.Markdown("### Live Agent Logs")

    with gr.Row():

        inbound_logs = gr.Textbox(label="Inbound Agent", lines=20, interactive=False)

        outbound_logs = gr.Textbox(label="Outbound Agent", lines=20, interactive=False)

    timer = gr.Timer(1)

    timer.tick(get_logs, outputs=[inbound_logs, outbound_logs])


    # SESSION REPORTS TAB
    with gr.Tab("Session Reports"):

        refresh = gr.Button("Refresh Reports")

        report_list = gr.Dropdown(label="Reports")

        report_view = gr.Code(lines=25)

        refresh.click(list_reports, outputs=report_list)

        report_list.change(open_report, report_list, report_view)


    # COMPARE TAB
    with gr.Tab("Compare Transcripts"):

        inbound_report = gr.Dropdown(label="Inbound Report")

        outbound_report = gr.Dropdown(label="Outbound Report")

        load_reports = gr.Button("Load Reports")

        compare_btn = gr.Button("Run Comparison")

        compare_output = gr.Textbox(lines=25)

        load_reports.click(
            list_reports_for_compare,
            outputs=[inbound_report, outbound_report]
        )

        compare_btn.click(
            run_compare,
            inputs=[inbound_report, outbound_report],
            outputs=compare_output
        )


    # RECORDINGS TAB
    with gr.Tab("Call Recordings"):

        fetch = gr.Button("Download Recordings")

        refresh_rec = gr.Button("Refresh Recordings")

        recordings_list = gr.Dropdown(label="Available Recordings")

        audio_player = gr.Audio(type="filepath")

        fetch.click(download_recordings, outputs=recordings_list)

        refresh_rec.click(list_recordings, outputs=recordings_list)

        recordings_list.change(play_recording, recordings_list, audio_player)


demo.launch(server_port=7860, debug=True)