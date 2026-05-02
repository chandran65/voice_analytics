import json
import os
import subprocess
from pathlib import Path

from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs
from loguru import logger
from sarvamai import SarvamAI

load_dotenv(".env")

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
DATA_FOLDER = os.getenv("DATA_FOLDER")


def get_sample_rate(file_path):
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "a:0",
        "-show_entries",
        "stream=sample_rate",
        "-of",
        "json",
        file_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    info = json.loads(result.stdout)
    return int(info["streams"][0]["sample_rate"])


eleven_lab_client = ElevenLabs(
    api_key=ELEVENLABS_API_KEY,
)


def format_time(seconds):
    """Convert seconds to SRT time format"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def get_srt(transcript):
    srt_entries = []
    counter = 1
    current_speaker = None
    current_text = ""
    current_start = None
    current_end = None

    for word in transcript["words"]:
        if word["text"].strip() == "":
            continue

        speaker = word["speaker_id"]
        if current_speaker is None:
            # Initialize first segment
            current_speaker = speaker
            current_start = word["start"]
            current_end = word["end"]
            current_text = word["text"]
        elif speaker == current_speaker:
            # Continue same speaker segment
            current_end = word["end"]
            current_text += " " + word["text"]
        else:
            # Speaker changed, save previous segment
            srt_entries.append(
                f"{counter}\n{format_time(current_start)} --> {format_time(current_end)} [Speaker {current_speaker[-1]}]\n{current_text}\n"
            )
            counter += 1
            current_speaker = speaker
            current_start = word["start"]
            current_end = word["end"]
            current_text = word["text"]

    # Append last segment
    if current_text:
        srt_entries.append(
            f"{counter}\n{format_time(current_start)} --> {format_time(current_end)} [Speaker {current_speaker[-1]}]\n{current_text}\n"
        )

    # Combine all entries
    srt_text = "\n".join(srt_entries)

    return srt_text


def get_transcript(audio_file_path):
    with open(audio_file_path, "rb") as fp:
        response = eleven_lab_client.speech_to_text.convert(
            model_id="scribe_v1",
            file=fp,  # pass the opened file
            # language_code="ben",
            num_speakers=2,
            diarize=True,
            tag_audio_events=True,
            timestamps_granularity="word",
        )
    transcript = response.dict()
    language = response.language_code
    return transcript, language


def get_transcript_sarvam(audio_file_path):
    client = SarvamAI(api_subscription_key=SARVAM_API_KEY)

    job = client.speech_to_text_job.create_job(
        # language_code="en-IN",
        language_code="unknown",
        model="saarika:v2.5",
        with_diarization=True,
        num_speakers=2,
    )

    language_code_dict = {
        "hi-IN": "Hindi",
        "bn-IN": "Bengali",
        "ta-IN": "Tamil",
        "te-IN": "Telugu",
        "gu-IN": "Gujarati",
        "kn-IN": "Kannada",
        "ml-IN": "Malayalam",
        "mr-IN": "Marathi",
        "pa-IN": "Punjabi",
        "od-IN": "Odia",
        "en-IN": "English",
    }

    audio_paths = [audio_file_path]
    job.upload_files(file_paths=audio_paths)

    job.start()

    final_status = job.wait_until_complete()

    if job.is_failed():
        logger.error("STT job failed.")
        return

    output_dir = DATA_FOLDER + "_output"
    job.download_outputs(output_dir=output_dir)
    logger.info(f"Output downloaded to: {output_dir}")

    file_name = Path(audio_file_path).name

    with open(output_dir + "/" + f"{file_name}" + ".json", "r") as file:
        output = json.load(file)

    language = language_code_dict[output["language_code"]]
    transcript = output["diarized_transcript"]["entries"]

    return transcript, language


def get_srt_sarvam(transcript):
    srt_output = []
    for i, item in enumerate(transcript, start=1):
        start = format_time(item["start_time_seconds"])
        end = format_time(item["end_time_seconds"])
        text = f"Speaker {item['speaker_id']}: {item['transcript']}"
        srt_output.append(f"{i}\n{start} --> {end}\n{text}\n")

    srt_text = "\n".join(srt_output)

    return srt_text
