import random
from prompts import GAME2_ENERGYLEVEL_PROMPT_TEMPLATE, GAME2_ENERGYANALYSIS_PROMPT_TEMPLATE
from utilities import Model
from typing import Dict, Any
import librosa
import numpy as np
import base64
import io
import soundfile as sf




model = Model(
        temperature=random.uniform(0.2, 0.7)
    )


async def generate_energies(k: int) -> Dict[str, Any]:
    """
    Generate a sequence of energy modulation instructions for a public speaking training game.
    """
    response = model.generate_content(
        prompt=GAME2_ENERGYLEVEL_PROMPT_TEMPLATE.render(k=k)
    )
    return response




def rms_to_db(rms, ref=1.0):
    return librosa.amplitude_to_db(rms, ref=ref)

def loudness_over_time(y, sr, frame_length=2048, hop_length=512):
    rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
    loudness_db = rms_to_db(rms)
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop_length, n_fft=frame_length)
    return times, loudness_db

def compute_response_times(energy_change_times, target_loudness_levels, times, loudness_db, threshold=2.0):
    """
    energy_change_times: list of times when prompt changes (seconds)
    target_loudness_levels: list of target loudness dB for each energy prompt
    times: times of loudness samples
    loudness_db: loudness dB values corresponding to times
    threshold: dB difference considered as 'matched' loudness
    """
    response_times = []
    for i, change_time in enumerate(energy_change_times):
        target_db = target_loudness_levels[i]
        # Find index of change_time in times array
        start_idx = np.searchsorted(times, change_time)
        
        # Find first time loudness_db gets within threshold of target_db after change_time
        for j in range(start_idx, len(times)):
            if abs(loudness_db[j] - target_db) <= threshold:
                response_time = times[j] - change_time
                response_times.append(response_time)
                break
        else:
            # No match found within data
            response_times.append(None)
    return response_times





def decode_audio_base64(audio_base64: str):
    """Decode base64 audio (wav) to numpy array and sample rate."""
    audio_data = base64.b64decode(audio_base64)
    audio_buffer = io.BytesIO(audio_data)
    y, sr = sf.read(audio_buffer)
    # y: numpy array waveform, sr: sample rate
    return y, sr, audio_data

def rms_to_db(rms, ref=1.0):
    return librosa.amplitude_to_db(rms, ref=ref)

def loudness_over_time(y, sr, frame_length=2048, hop_length=512):
    rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
    loudness_db = rms_to_db(rms)
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop_length, n_fft=frame_length)
    return times, loudness_db

def compute_response_times(energy_change_times, target_loudness_levels, times, loudness_db, threshold=2.0):
    """
    Calculate response times to energy prompts.
    """
    response_times = []
    for i, change_time in enumerate(energy_change_times):
        target_db = target_loudness_levels[i]
        start_idx = np.searchsorted(times, change_time)
        response_time = None
        for j in range(start_idx, len(times)):
            if abs(loudness_db[j] - target_db) <= threshold:
                response_time = times[j] - change_time
                break
        response_times.append(response_time)
    return response_times

def energy_level_to_db(level: int):
    """
    Map energy levels (1 to 9) to approximate target loudness in dB.
    Adjust as per calibration.
    """
    # Example mapping (higher level → louder)
    base_db = -30  # whisper
    max_db = -5    # loudest
    return base_db + (level - 1) * (max_db - base_db) / 8

def evaluate_energy_range(loudness_db, prompt_timestamps):
    """
    Evaluate actual energy range shown during energy prompts.
    """
    energy_values = []
    for p in prompt_timestamps:
        if p.prompt.type == "energy" and p.end is not None:
            # Find average loudness during this prompt interval
            mask = (loudness_db['times'] >= p.start) & (loudness_db['times'] <= p.end)
            avg_db = np.mean(loudness_db['values'][mask]) if np.any(mask) else None
            if avg_db is not None:
                energy_values.append(avg_db)
    if not energy_values:
        return 0
    return float(np.ptp(energy_values))  # peak-to-peak loudness range

def evaluate_content_continuity(topic: str, transcript: str):
    """
    Placeholder for content continuity analysis.
    Needs NLP: semantic similarity, topic relevance, etc.
    For now, returns a dummy score.
    """
    response = model.generate_content(
        prompt=GAME2_ENERGYANALYSIS_PROMPT_TEMPLATE.render(topic=topic, transcript=transcript)
    )
    return response["data"]

def evaluate_recovery(prompt_timestamps, times, loudness_db, threshold=2.0):
    """
    Evaluate how well 'breathe' moments reset energy levels.
    Simple heuristic:
    - Check if loudness decreases to baseline during breathe prompts.
    - Score how many breathe prompts successfully reduce loudness.
    """
    baseline_db = -30  # assumed baseline loudness for 'breathe'
    successful_recoveries = 0
    breathe_prompts = [p for p in prompt_timestamps if p.prompt.type == "breathe" and p.end is not None]

    for p in breathe_prompts:
        mask = (times >= p.start) & (times <= p.end)
        avg_db = np.mean(loudness_db[mask]) if np.any(mask) else None
        if avg_db is not None and avg_db <= baseline_db + threshold:
            successful_recoveries += 1

    if not breathe_prompts:
        return 0
    return successful_recoveries / len(breathe_prompts) * 10  # scaled to 10