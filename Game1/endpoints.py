from fastapi import APIRouter
from .utils import generate_analogy_prompts, feedbackMain
from .InputModel import Feedback


router = APIRouter()






@router.get("/generate-analogy-prompts")
async def generate_analogies(k: int):
    return await generate_analogy_prompts(k=k)



@router.post("/get-feedback")
async def get_outputFeedback(input_data: Feedback):
    return await feedbackMain(input_data=input_data.data)
