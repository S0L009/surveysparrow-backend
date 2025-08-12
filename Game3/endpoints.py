from fastapi import APIRouter
from .utils import get_words   


router = APIRouter()

@router.get("/get-words")
async def get_distract_words(k: int):
    return await get_words(k=k)
