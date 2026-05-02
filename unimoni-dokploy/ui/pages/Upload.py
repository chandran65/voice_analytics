import mimetypes
import os
import tempfile
from urllib.parse import urljoin

import requests
import streamlit as st

st.set_page_config(layout="wide")
st.header("Upload Audio Files")

backend_url = os.environ.get("BACKEND_URL", "http://localhost:8000")
url = urljoin(backend_url, "/api/v1/agent/list")
add_conversation_url = urljoin(backend_url, "/api/v1/conversation/add")
upload_zip_url = urljoin(backend_url, "/api/v1/conversation/upload_zip")
data = {None: {}}
agent_map = {}

try:
    response = requests.get(url)
    assert response.ok
    data = response.json()
    for country, zones in data.items():
        for zone, regions in zones.items():
            for region, branches in regions.items():
                for branch_name, branch_data in branches.items():
                    for agent_name, agent_id in branch_data["agents"]:
                        agent_map[agent_name] = agent_id

except (requests.ConnectionError, AssertionError):
    st.error("Could not establish connection to backend")

st.space("small")
st.subheader("Upload Zip File")
st.info("Upload a zip file with structure: Zone → Region → Branch → Agent_name.wav")

zip_file = st.file_uploader(
    "Select Zip File",
    type=["zip"],
    key="zip_uploader",
    help="Upload a zip file containing organized audio files",
)


def upload_zip_callback(zip_file):
    headers = {"accept": "application/json"}
    files = {"file": (zip_file.name, zip_file.getvalue(), "application/zip")}
    response = requests.post(upload_zip_url, headers=headers, files=files)
    return response.ok


proceed_button = st.button(
    "Proceed",
    disabled=False if zip_file else True,
    key="proceed_zip",
)

if proceed_button:
    with st.spinner("Processing zip file... This may take a while."):
        success = upload_zip_callback(zip_file)

    if not success:
        st.error("Could not process the zip file")
    else:
        st.success("Zip file processed successfully!")

# Divider
st.divider()
st.space("small")
st.subheader("Upload Audio Files on Agent Basis")
st.info("Select Zone → Region → Branch → Agent - to upload audio files for that agent")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    country = st.selectbox(
        "Select Country",
        options=list(data.keys()),
        help="Select the country",
    )

with col2:
    zone = st.selectbox(
        "Select Zone",
        options=[] if not country else list(data[country].keys()),
        disabled=False if country else True,
    )

with col3:
    region = st.selectbox(
        "Select Region",
        options=[] if not zone else list(data[country][zone].keys()),
        disabled=False if zone else True,
    )

with col4:
    option_list = []
    if region:
        option_list = list(data[country][zone][region].keys())
    branch = st.selectbox(
        "Select Branch",
        options=option_list,
        disabled=False if region else True,
    )

with col5:
    option_list = []
    if region:
        option_list = [
            agent_name
            for agent_name, _ in data[country][zone][region][branch]["agents"]
        ]
    agent_name = st.selectbox(
        "Select Agent",
        options=option_list,
        disabled=False if region else True,
    )

to_upload_files = st.file_uploader(
    "Upload Audio Files",
    accept_multiple_files=True,
    disabled=False if agent_name else True,
)


def upload_and_process_audio_callback(audio_file_list, agent_map, agent_name):
    agent_id = agent_map[agent_name]
    headers = {"accept": "application/json"}
    params = {"agent_id": agent_id}
    files = []
    opened_files = []
    with tempfile.TemporaryDirectory() as temp_dir:
        for audio_file in audio_file_list:
            save_path = os.path.join(temp_dir, audio_file.name)
            with open(save_path, "wb") as fp:
                fp.write(audio_file.getbuffer())

            mime_type, _ = mimetypes.guess_type(save_path)
            f = open(save_path, "rb")
            opened_files.append(f)
            files.append(
                ("files", (audio_file.name, f, mime_type))
            )
        response = requests.post(
            add_conversation_url, headers=headers, params=params, files=files
        )
        for f in opened_files:
            f.close()
        return response.ok


submit_button = st.button(
    "Upload Files",
    disabled=False if to_upload_files else True,
)


if submit_button:
    with st.spinner():
        success = upload_and_process_audio_callback(
            to_upload_files, agent_map, agent_name
        )

    if not success:
        st.error("Could not process the audio files")
    else:
        st.success("Files processed successfully")


