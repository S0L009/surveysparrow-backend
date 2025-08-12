import re
import json
from typing import Dict, Any
import os
import google.generativeai as genai
# from pydub import AudioSegment
from dotenv import load_dotenv  
from io import BytesIO
import base64
from google.genai import types
from google.genai import Client

load_dotenv(
    verbose=True,
    dotenv_path='.env'
)



def generalOutput(
        data: Any, 
        message: str
    ) -> Dict:
    return {
        "status": True if data else False,
        "data": data,
        "message": message
    }





class Model:
    def __init__(self, temperature: float = 0.5):
        self.model_name = os.getenv("MODEL_NAME", "gemini-1.5-pro")
        self.api_key = os.getenv("API_KEY")
        genai.configure(
            api_key=self.api_key
        )
        self.model = genai.GenerativeModel(self.model_name)
        self.generation_config = genai.GenerationConfig(temperature=temperature)

        # self.url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"

    def generate_content(self, prompt: str) -> str: 
        try:       
            response = self.model.generate_content(prompt, generation_config=self.generation_config)
            if not response.text:
                raise ValueError("Empty response from the model")
            
        except ValueError as ve:
            return generalOutput(
                data=None,
                message=str(ve)
            )
        
        except Exception as e:
            return generalOutput(
                data=None,
                message=f"An error occurred: {str(e)}"
            )
        
        return self.clean_output(response.text)

    def clean_output(
            self,
            output : str
        ) -> Dict:
        """ Function to clean the output from the model """

        try:
            output = output.replace("json", "")
            match = re.search(r'\{.*\}', output, re.DOTALL)
            if match:
                json_str = match.group()
                data = json.loads(json_str)
                return data
            
            return generalOutput(
                data=None,
                message="No valid JSON found in the output"
            )
        except json.JSONDecodeError as e:
            return generalOutput(
                data=None,
                message=f"JSON decoding error: {str(e)}"
            )
        except Exception as e:
            return generalOutput(
                data=None,
                message=f"An error occurred while cleaning output: {str(e)}"
            )
        
    def get_model_name(self) -> str:
        return self.model_name
    


client = Client(
        api_key=os.getenv("API_KEY")
    )


async def getAudioTranscription(audio_bytes: bytes) -> str:
    """
    Get clean, plain text transcription from the audio bytes,
    without any commentary or noise labels.
    """
    prompt_text = (
        "Transcribe the spoken words in this audio clip clearly and concisely. "
        "Do not include descriptions of noise, silence, or any commentary. "
        "Provide only the spoken text exactly as said."
    )

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=[
            prompt_text,
            types.Part.from_bytes(
                data=audio_bytes,
                mime_type='audio/wav',
            ),
        ]
    )

    output = response.text
    output = " ".join(line.strip() for line in output.strip().splitlines())
    return output





# def detect_voice_start_and_duration(audio_path, silence_thresh=-40.0, chunk_ms=10):
#     """
#     Detect how long the initial silence lasts and total audio duration in seconds.

#     Params:
#     - audio_path: path to audio file
#     - silence_thresh: silence threshold in dBFS (default -40 dBFS)
#     - chunk_ms: chunk size in milliseconds to analyze

#     Returns:
#     - voice_start_sec: time in seconds when voice starts (after silence)
#     - total_duration_sec: total length of audio in seconds
#     """
#     audio = AudioSegment.from_file(audio_path)
#     total_chunks = len(audio) // chunk_ms

#     for i in range(total_chunks):
#         chunk = audio[i*chunk_ms:(i+1)*chunk_ms]
#         if chunk.dBFS > silence_thresh:
#             voice_start_sec = i * (chunk_ms / 1000.0)
#             total_duration_sec = len(audio) / 1000.0
#             return voice_start_sec, total_duration_sec

#     # If no voice detected, return full duration as silence
#     return len(audio) / 1000.0, len(audio) / 1000.0



# def detect_voice_start_and_duration_from_base64(audio_b64, silence_thresh=-40.0, chunk_ms=10):
#     """
#     Detect how long the initial silence lasts and total audio duration in seconds
#     from a base64 encoded audio string.

#     Params:
#     - audio_b64: base64 encoded audio data string (without data URL prefix)
#     - silence_thresh: silence threshold in dBFS (default -40 dBFS)
#     - chunk_ms: chunk size in milliseconds to analyze

#     Returns:
#     - voice_start_sec: time in seconds when voice starts (after silence)
#     - total_duration_sec: total length of audio in seconds
#     """
#     audio_bytes = base64.b64decode(audio_b64)
#     audio_file = BytesIO(audio_bytes)
#     audio = AudioSegment.from_file(audio_file)
    
#     total_chunks = len(audio) // chunk_ms

#     for i in range(total_chunks):
#         chunk = audio[i*chunk_ms:(i+1)*chunk_ms]
#         if chunk.dBFS > silence_thresh:
#             voice_start_sec = i * (chunk_ms / 1000.0)
#             total_duration_sec = len(audio) / 1000.0
#             return voice_start_sec, total_duration_sec

#     # If no voice detected, return full duration as silence
#     return len(audio) / 1000.0, len(audio) / 1000.0


# # Example usage
# audio_file = "archive/harvard.wav"
# voice_start, duration = detect_voice_start_and_duration(audio_file)
# print(f"Voice starts at: {voice_start:.3f} seconds")
# print(f"Total audio duration: {duration:.3f} seconds")
