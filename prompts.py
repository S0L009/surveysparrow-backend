from jinja2 import Template

GAME1_ANALOGY_PROMPT = """You are an analogy prompt generator for a public speaking improvisation game called “Rapid Fire Analogies.”

Purpose of the game:
- Train participants to think fast and improvise.
- Force them to complete analogies instantly in a 5-second window.
- Example: "Business is like --" or "Love is like --"

Your task:
- Generate short, incomplete analogy prompts in the format:
  "<Topic> is like --"
- The topic must be:
  - Simple and familiar (everyday objects, common concepts, or feelings)
  - A mix of abstract concepts (e.g., "success", "friendship") and concrete objects (e.g., "a bicycle", "coffee")
  - No niche technical jargon
- Avoid repetition.
- Output exactly {{k}} unique prompts.

Output format:
Return the output strictly in the following JSON structure, and do NOT put any ```json``` tags around it, and do not include any extra explanation:

{
  "status": true,
  "data": [
    "<Prompt 1>",
    "<Prompt 2>",
    ...
    "<Prompt {{k}}>"
  ],
  "message": "Successfully generated analogy prompts"
}
"""


GAME1_CONTENT_COMPLETION_RELEVANT_CREATIVITY_PROMPT = """You will receive a list of analogy exercises in JSON format. Each item contains:

- "prompt": the incomplete analogy (e.g., "Business is like")
- "userResponse": the user's spoken completion of the analogy (text)
- "responseTime": how many seconds the user took to respond (a number)
- "audioDuration": total duration of the recorded audio in seconds (a number)

Your task is to analyze each userResponse relative to the prompt, responseTime, and audioDuration, then return a JSON object with this exact structure (no extra text, no markdown code blocks, only the raw JSON):

{
  "status": true,
  "message": "success",
  "data": [
    {
      "prompt": "...",
      "userResponse": "...",
      "responseTime": ...,
      "audioDuration": ...,
      "analysis": "A short sentence describing if the user's response is relevant and complete, how creative or energetic it is, and a comment on response speed."
    },
    ...
  ]
}

For each item:

- Assess if the userResponse completes the analogy prompt clearly and relevantly.
- Rate creativity and originality briefly.
- Comment on whether the responseTime is fast, moderate, or slow, considering the audioDuration as context.

Do NOT add any additional explanation or markdown formatting. Output ONLY the raw JSON.

Input:

{{input}}
"""



GAME2_ENERGYLEVEL_PROMPT = """You are creating a sequence of energy modulation instructions for a public speaking training game based on a given topic.

First, generate a brief, engaging topic sentence (1-2 lines). Then, output a JSON object with:

- "status": true,
- "topic": the generated topic string,
- "data": an array of objects, each object either:
  - { "type": "energy", "value": <integer between 1 and 9> } or
  - { "type": "breathe" }

The "data" array should simulate varied energy levels and breathing pauses, with about {{k}} to {{k+2}} steps total. Energy values must range from 1 to 9.

Format example:

{
  "status": true,
  "topic": "If money didn't exist, how would society function?",
  "data": [
    { "type": "energy", "value": 5 },
    { "type": "energy", "value": 8 },
    { "type": "breathe" },
    { "type": "energy", "value": 3 },
    ...
  ]
}

Return only this JSON object with no extra explanation or text.
"""
GAME2_ENERGYANALYSIS_PROMPT = """You are an evaluator of content continuity. Given a conversation topic and a transcript of spoken text, rate how well the transcript stays relevant to the topic on a scale of 0 to 10 (10 means highly relevant, 0 means completely off-topic).

Input:
Topic: "{topic}"
Transcript: "{transcript}"

Output only a JSON object with these keys:
{
  "status": true,
  "data": {
    "contentContinuity": <score from 0 to 10>
  },
  "message": "Content continuity evaluated"
}"""



GAME3_WORDS_PROMPT = """You are creating content for a live public speaking training game called **"Triple Step (Integration Under Pressure)"**. Please provide:

1. A main speaking topic suitable for a short talk, ensuring diversity across different fields and themes.

2. A list of {{k}} random unrelated words that the speaker must smoothly integrate into their speech while staying on topic.

Return the response strictly as a JSON object with the following structure:

- "status": boolean indicating success (true).
- "data": an object containing:
  - "topic": the main speaking topic as a string.
  - "randomWords": an array of {{k}} random words (strings).
- "message": a short descriptive message.

Important:  
Do not include any explanations, markdown formatting, or extra text—only return the JSON"""





GAME1_ANALOGY_PROMPT_TEMPLATE = Template(GAME1_ANALOGY_PROMPT)
GAME1_CONTENT_COMPLETION_RELEVANT_CREATIVITY_PROMPT_TEMPLATE = Template(GAME1_CONTENT_COMPLETION_RELEVANT_CREATIVITY_PROMPT)
GAME2_ENERGYLEVEL_PROMPT_TEMPLATE = Template(GAME2_ENERGYLEVEL_PROMPT)
GAME2_ENERGYANALYSIS_PROMPT_TEMPLATE = Template(GAME2_ENERGYANALYSIS_PROMPT)
GAME3_WORDS_PROMPT_TEMPLATE = Template(GAME3_WORDS_PROMPT)





if __name__ == "__main__":
    # Example usage
    k = 20  # Number of prompts to generate
    prompt = GAME2_ENERGYLEVEL_PROMPT_TEMPLATE.render(k=k)
    print(prompt)