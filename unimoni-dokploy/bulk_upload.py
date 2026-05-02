import json
import mimetypes
import os

import requests

with open("audio/audio_agent.json") as fp:
    content = json.load(fp)


url = "http://localhost:8000/api/v1/conversation/add"
for item in content:
    print(item)
    headers = {"accept": "application/json"}
    audio_path = item["audio_file"]
    mime_type, _ = mimetypes.guess_type(audio_path)
    assert mime_type is not None, "Could not determine the mime type"
    files = [
        (
            "files",
            (
                str(os.path.basename(audio_path)),
                open(audio_path, "rb"),
                mime_type,
            ),
        )
    ]
    res = requests.post(url, files=files, params={"agent_id": item["agent_id"]})
    assert res.ok
