import base64
from utilities import Model, generalOutput
from prompts import GAME1_ANALOGY_PROMPT_TEMPLATE, GAME1_CONTENT_COMPLETION_RELEVANT_CREATIVITY_PROMPT_TEMPLATE
from typing import Dict, Any, List
import random
from io import BytesIO
from dotenv import load_dotenv
import os
import numpy as np
import librosa
import asyncio
from utilities import getAudioTranscription

load_dotenv(
    dotenv_path="../.env"  # Adjust the path to your .env file
)



model = Model(
        temperature=random.uniform(0.2, 0.7)
    )



async def generate_analogy_prompts(k: int) -> Dict[str, Any]:
    """
    Generate a list of analogy prompts.

    """
    response = model.generate_content(
        prompt=GAME1_ANALOGY_PROMPT_TEMPLATE.render(k=k)
    )
    return response



async def feedbackMain(input_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    try:
        # Prepare tasks to call getAudioTranscription in parallel for all items with audio
        async def process_item(item):
            prompt = item.get("prompt", "")
            audio = item.get("audio", None)

            if not prompt:
                raise ValueError("Prompt must not be empty.")
            
            if audio:
                voice_start, total_duration = detect_voice_start_and_duration_from_base64(audio_b64=audio)
                voiceStart = voice_start
                totalDuration = total_duration

                # Convert base64 to bytes for getAudioTranscription
                audio_bytes = base64.b64decode(audio)

                # Call transcription async function
                user_response = await getAudioTranscription(audio_bytes)
            else:
                voiceStart = item.get("responseTime", 0)
                totalDuration = item.get("audioDuration", 0)
                user_response = ""
            
            return {
                "prompt": prompt,
                "userResponse": user_response,
                "responseTime": voiceStart,
                "audioDuration": totalDuration
            }

        # Run all tasks concurrently and collect results
        tasks = [process_item(item) for item in input_data]
        processedData = await asyncio.gather(*tasks)

        if not processedData:
            raise ValueError("Input data must contain at least one valid item.")

        # Call your feedback function only after all transcriptions are done
        response = get_feedback(input_data=processedData)
        return response

    except ValueError as ve:
        return generalOutput(
            data=None,
            message=str(ve)
        )
    except Exception as e:
        return generalOutput(
            data=None,
            message=f"Error processing input data: {str(e)}"
        )







def get_feedback(input_data) -> Dict[str, Any]:
    response = model.generate_content(
        prompt=GAME1_CONTENT_COMPLETION_RELEVANT_CREATIVITY_PROMPT_TEMPLATE.render(input=input_data)
    )
    return response



def detect_voice_start_and_duration_from_base64(audio_b64, silence_thresh_db=-40.0, frame_duration_ms=10):
    audio_bytes = base64.b64decode(audio_b64)
    audio_buffer = BytesIO(audio_bytes)

    # Load audio as waveform (y) and sample rate (sr)
    y, sr = librosa.load(audio_buffer, sr=None)  # sr=None preserves native sampling rate

    total_duration_sec = len(y) / sr

    # Calculate frame length in samples
    frame_length = int(sr * frame_duration_ms / 1000)

    # Compute RMS (root mean square energy) for each frame to detect silence
    rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=frame_length)[0]

    # Convert rms to dB
    rms_db = librosa.amplitude_to_db(rms, ref=np.max)

    # Find the first frame where rms_db > silence threshold
    voice_start_frame = np.argmax(rms_db > silence_thresh_db)

    # If no frame is above silence threshold, consider full duration silence
    if rms_db[voice_start_frame] <= silence_thresh_db:
        voice_start_sec = total_duration_sec
    else:
        voice_start_sec = voice_start_frame * (frame_duration_ms / 1000)

    return voice_start_sec, total_duration_sec
