from fastapi import APIRouter
from .utils import (
    generate_energies,
    decode_audio_base64,
    loudness_over_time,
    compute_response_times,
    energy_level_to_db,
    evaluate_energy_range,
    evaluate_content_continuity,
    evaluate_recovery,
)

from .InputModel import AnalysisPayload
from utilities import getAudioTranscription


router = APIRouter()




@router.get("/energy-levels")
async def generate_energy_levels(k: int):
    return await generate_energies(k=k)




@router.post("/analyze-energies")
async def analyze_energies(data: AnalysisPayload):
    # Decode audio from base64
    try:
        y, sr, audio_data = decode_audio_base64(data.audioBase64)

        # Compute loudness over time
        times, loudness_db = loudness_over_time(y, sr)

        # Extract energy change times and target loudness for energy prompts only
        energy_prompts = [p for p in data.promptTimestamps if p.prompt.type == "energy"]
        energy_change_times = [p.start for p in energy_prompts]
        target_loudness_levels = [energy_level_to_db(p.prompt.value or 5) for p in energy_prompts]

        # Compute response times to energy changes
        response_times = compute_response_times(
            energy_change_times,
            target_loudness_levels,
            times,
            loudness_db,
            threshold=2.0,
        )

        # Evaluate actual energy range shown
        loudness_data = {'times': times, 'values': loudness_db}
        energy_range_score = evaluate_energy_range(loudness_data, data.promptTimestamps)

        # Placeholder: transcript not available, so dummy continuity score
        transcript = await getAudioTranscription(audio_data)
        content_continuity_score = evaluate_content_continuity(data.topic, transcript)

        # Evaluate recovery on 'breathe' prompts
        recovery_score = evaluate_recovery(
            data.promptTimestamps,
            times,
            loudness_db,
            threshold=2.0,
        )

        # Compose overall data result
        result = {
            "responseSpeedSeconds": response_times,
            "energyRangeScore": energy_range_score,
            "contentContinuity": content_continuity_score,
            "recoveryScore": recovery_score,
        }
        print(f"Analysis result: {result}")

        return {
            "status": True,
            "data": result,
            "message": "Energy analysis complete",
        }
    except Exception as e:
        return {
            "status": False,
            "data": None,
            "message": f"An error occurred during energy analysis: {str(e)}",
        }