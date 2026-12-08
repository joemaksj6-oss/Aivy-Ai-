"""AI Provider adapters package."""

from core.providers.claude_provider import ClaudeProvider
from core.providers.elevenlabs_provider import ElevenLabsProvider
from core.providers.gemini_provider import GeminiProvider
from core.providers.openai_provider import OpenAIProvider
from core.providers.perplexity_provider import PerplexityProvider
from core.providers.runway_provider import RunwayProvider

PROVIDER_REGISTRY = {
    "OpenAI": OpenAIProvider(),
    "Claude": ClaudeProvider(),
    "Gemini": GeminiProvider(),
    "Perplexity": PerplexityProvider(),
    "Runway": RunwayProvider(),
    "ElevenLabs": ElevenLabsProvider(),
}
