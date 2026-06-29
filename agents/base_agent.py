import logging
from typing import Optional, Any
from google import genai
from google.genai import types

logger = logging.getLogger("base_agent")

class BaseAgent:
    """
    Base class for CareerPilot AI Agents.
    Wraps standard Gemini model calls, manages system instructions,
    and handles graceful fallback/mock execution when API keys are absent.
    """
    def __init__(
        self,
        client: Optional[genai.Client] = None,
        system_instruction: str = "",
        model_name: str = "gemini-2.5-flash"
    ):
        self.client = client
        self.system_instruction = system_instruction
        self.model_name = model_name
        self.mock_mode = (client is None)

    def call_gemini(
        self,
        prompt: str,
        temperature: float = 0.2,
        response_mime_type: Optional[str] = None
    ) -> str:
        """
        Executes a prompt against the Gemini model using the structured config.
        """
        if self.mock_mode or not self.client:
            logger.info("Agent running in Mock/Fallback mode. Raising exception to trigger agent-specific fallback.")
            raise ConnectionError("Gemini API client is not configured (Mock/Fallback mode).")

        try:
            config = types.GenerateContentConfig(
                system_instruction=self.system_instruction,
                temperature=temperature,
                response_mime_type=response_mime_type,
            )
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config
            )
            return response.text if response.text else ""
        except Exception as e:
            logger.error(f"Gemini API failure: {e}. Attempting mock fallback...")
            return self.get_mock_response(prompt)

    def get_mock_response(self, prompt: str) -> str:
        """
        Subclasses should override this method to provide specific mock/fallback
        content when Gemini API is offline or not configured.
        """
        return "Mock response: API client is not configured."
