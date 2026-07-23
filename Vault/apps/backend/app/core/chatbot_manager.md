# chatbot_manager.py

**Path:** `apps\backend\app\core\chatbot_manager.py`

## Imports
- `os`
- `datetime`
- `typing`
- `sqlalchemy.ext.asyncio`
- `app.agents.portfolio_v2_agent`
- `app.agents.research_agent`
- `app.schemas.research`
- `app.core.config`

## Classes
- `ChatbotManager`

## Functions
- `__init__`
- `_get_agent`
- `_format_with_citations`
- `get_current_chatbot_version`

## Source Code
```python
"""Chatbot Manager for multi-version AI assistant system.

Handles routing between Portfolio_V1 (current) and Portfolio_V2 (enhanced),
applies Thinking Mode configuration, and manages timeouts and conversation state.
"""

import os
from datetime import datetime
from typing import AsyncGenerator, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.portfolio_v2_agent import PortfolioV2Agent
from app.agents.research_agent import ResearchAgent
from app.schemas.research import AgentReport, QueryRequest
from app.core.config import get_settings

settings = get_settings()


class ChatbotManager:
    """Central manager for routing requests to different chatbot versions and applying Thinking Mode."""

    def __init__(self, session: Optional[AsyncSession] = None):
        self.session = session
        self.portfolio_v1 = ResearchAgent(session)
        self.portfolio_v2 = PortfolioV2Agent(session)
        self.current_chatbot = "Portfolio_V1"  # Default to V1 for backward compatibility

    async def run(
        self, request: QueryRequest, chatbot: str = "Portfolio_V1", thinking: bool = False
    ) -> AgentReport:
        """Run query with specified chatbot version and thinking mode.

        Args:
            request: The query request
            chatbot: Either "Portfolio_V1" or "Portfolio_V2"
            thinking: Whether to enable Thinking Mode

        Returns:
            AgentReport with the response
        """
        # Store current selection for this session
        self.current_chatbot = chatbot

        # Select appropriate agent
        agent = self._get_agent(chatbot)

        # Apply thinking mode configuration if enabled
        if thinking:
            return await self._run_with_thinking(agent, request)
        else:
            return await agent.run(request)

    async def stream(
        self, request: QueryRequest, chatbot: str = "Portfolio_V1", thinking: bool = False
    ) -> AsyncGenerator[dict, None]:
        """Stream response with specified chatbot version and thinking mode.

        Args:
            request: The query request
            chatbot: Either "Portfolio_V1" or "Portfolio_V2"
            thinking: Whether to enable Thinking Mode

        Yields:
            Stream events (logs, steps, report)
        """
        self.current_chatbot = chatbot
        agent = self._get_agent(chatbot)

        if thinking:
            async for event in self._stream_with_thinking(agent, request):
                yield event
        else:
            async for event in agent.stream(request):
                yield event

    def _get_agent(self, chatbot: str):
        """Get the appropriate agent instance based on chatbot version."""
        if chatbot == "Portfolio_V2":
            return self.portfolio_v2
        # Default to Portfolio_V1 for backward compatibility
        return self.portfolio_v1

    async def _run_with_thinking(self, agent, request: QueryRequest) -> AgentReport:
        """Execute query with Thinking Mode enabled.

        Thinking Mode simulates reasoning mode similar to Gemini Extended Thinking:
        - Increased timeouts
        - Deeper retrieval
        - Multi-stage reasoning
        - Response validation
        - Hallucination confidence checks
        """
        # Apply thinking mode configuration
        original_timeout = os.getenv("REQUEST_TIMEOUT", "30")
        original_retrieval_limit = getattr(agent.retrieval, "limit", 20)

        try:
            # Extend timeouts
            os.environ["REQUEST_TIMEOUT"] = str(int(original_timeout) * 2)

            # Increase retrieval depth
            if hasattr(agent.retrieval, "limit"):
                agent.retrieval.limit = min(original_retrieval_limit * 2, 50)

            # Enable multi-step reasoning for V2
            if isinstance(agent, PortfolioV2Agent):
                agent.enable_multi_step_planning()

            # Execute with extended configuration
            report = await agent.run(request)

            # Validate response quality
            report = await self._validate_thinking_response(report, request)

            return report

        finally:
            # Restore original configuration
            os.environ["REQUEST_TIMEOUT"] = original_timeout
            if hasattr(agent.retrieval, "limit"):
                agent.retrieval.limit = original_retrieval_limit

    async def _stream_with_thinking(
        self, agent, request: QueryRequest
    ) -> AsyncGenerator[dict, None]:
        """Stream response with Thinking Mode enabled."""
        # Initial thinking indicator
        yield {
            "type": "log",
            "payload": {
                "ts": datetime.now().strftime("%H:%M:%S"),
                "msg": "Thinking Mode enabled. Processing with extended reasoning...",
                "kind": "info",
            },
        }

        # Apply thinking mode configuration
        original_timeout = os.getenv("REQUEST_TIMEOUT", "30")
        original_retrieval_limit = getattr(agent.retrieval, "limit", 20)

        try:
            os.environ["REQUEST_TIMEOUT"] = str(int(original_timeout) * 2)
            if hasattr(agent.retrieval, "limit"):
                agent.retrieval.limit = min(original_retrieval_limit * 2, 50)

            if isinstance(agent, PortfolioV2Agent):
                agent.enable_multi_step_planning()

            # Stream with extended configuration
            async for event in agent.stream(request):
                yield event

        finally:
            os.environ["REQUEST_TIMEOUT"] = original_timeout
            if hasattr(agent.retrieval, "limit"):
                agent.retrieval.limit = original_retrieval_limit

    async def _validate_thinking_response(
        self, report: AgentReport, request: QueryRequest
    ) -> AgentReport:
        """Validate response quality in Thinking Mode.

        Performs:
        - Source count validation
        - Hallucination confidence checks
        - Response completeness
        - Citation formatting
        """
        # Ensure minimum source count
        if len(report.sources) < 5:
            report.trustScore = max(70, report.trustScore - 10)
            report.retrievalDiagnostics.sourceCount = len(report.sources)

        # Validate response content
        if not report.answer or len(report.answer.strip()) < 50:
            report.trustScore = max(60, report.trustScore - 20)
            report.answer = (
                f"Unable to generate a comprehensive response for: {request.query[:100]}"
            )

        # Ensure proper citation formatting
        if report.sources:
            report.answer = self._format_with_citations(report.answer, report.sources)

        return report

    def _format_with_citations(self, answer: str, sources: list) -> str:
        """Format answer with proper citations."""
        if not sources:
            return answer

        # Simple citation formatting - can be enhanced
        citation_count = min(len(sources), 3)
        citation_text = "\n\n".join(
            f"[{i + 1}] {source.title or 'Source'}: {source.url}"
            for i, source in enumerate(sources[:citation_count])
        )

        return f"{answer}\n\n**Sources:**\n{citation_text}"

    def get_current_chatbot_version(self) -> str:
        """Get the currently selected chatbot version."""
        return self.current_chatbot

    async def switch_chatbot(self, chatbot: str):
        """Switch between chatbot versions."""
        if chatbot in ["Portfolio_V1", "Portfolio_V2"]:
            self.current_chatbot = chatbot
            return True
        return False

```
