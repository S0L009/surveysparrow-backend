from prompts import GAME3_WORDS_PROMPT_TEMPLATE
from utilities import Model
import random


model = Model(
        temperature=random.uniform(0.2, 0.7)
    )



async def get_words(k: int):
    """
    Generate a main speaking topic and a list of random words for the Triple Step game.
    """
    response = model.generate_content(
        prompt=GAME3_WORDS_PROMPT_TEMPLATE.render(k=k)
    )
    return response