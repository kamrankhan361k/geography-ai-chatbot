"""Mock LLM provider (assignment section 26).

Renders the final answer from VALIDATED structured facts only - it cannot
hallucinate statistics because it never invents data: every number comes from
the database through the query planner. Swap for OpenAIProvider/LocalLLM later
behind the same LLMProvider interface.
"""

from app.ai.llm.base import LLMProvider


class MockLLMProvider(LLMProvider):
    def generate(self, prompt: str, **kwargs) -> str:
        # The "prompt" is a pre-rendered factual draft; the mock echoes it.
        # Real providers would receive facts + question and rephrase.
        return prompt
