import os

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)


def generate_answer(prompt):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "Cle API Groq introuvable dans .env"
        )

    client = Groq(api_key=api_key)

    completion = client.chat.completions.create(

        model=MODEL_NAME,

        messages=[
            {
                "role": "system",
                "content": (
                    "Tu es un assistant universitaire. "
                    "Respecte les instructions du prompt. "
                    "Utilise uniquement le contexte fourni."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.1,

        max_completion_tokens=2048

    )

    answer = completion.choices[0].message.content

    if not answer:
        raise RuntimeError("Reponse vide du LLM")

    return answer.strip()