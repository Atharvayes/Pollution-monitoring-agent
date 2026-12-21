
from groq import Groq

from config.settings import settings


class GroqClient:

    def __init__(self):

        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing from .env")

        self.client = Groq(
            api_key=settings.GROQ_API_KEY
        )

        self.model = settings.GROQ_MODEL

    def generate_response(self, prompt):

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        return response.choices[0].message.content

    def chat_with_tools(
        self,
        messages,
        tools,
        tool_choice="auto"
    ):

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=tools,
            tool_choice=tool_choice,
            temperature=0.2
        )

        return response.choices[0].message

    def test_connection(self):

        return self.generate_response(
            "Reply with exactly: Groq connection successful"
        )


groq_client = GroqClient()
