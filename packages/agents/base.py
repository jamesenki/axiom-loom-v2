"""
Base agent class for all AXIOM-LOOM agents
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from app.core.config import settings
import structlog

logger = structlog.get_logger()


class BaseAgent(ABC):
    """
    Base class for all AI agents

    Each agent inherits from this class and implements the execute() method.
    """

    def __init__(self, agent_name: str, model: Optional[str] = None):
        """
        Initialize agent

        Args:
            agent_name: Name of the agent for logging
            model: LLM model to use (defaults to settings.LLM_MODEL)
        """
        self.agent_name = agent_name
        self.model_name = model or settings.LLM_MODEL

        # Initialize LLM based on provider
        if settings.LLM_PROVIDER == "openai":
            self.llm = ChatOpenAI(
                model=self.model_name,
                api_key=settings.OPENAI_API_KEY,
                temperature=0.3,
            )
        elif settings.LLM_PROVIDER == "anthropic":
            self.llm = ChatAnthropic(
                model=self.model_name,
                api_key=settings.ANTHROPIC_API_KEY,
                temperature=0.3,
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {settings.LLM_PROVIDER}")

        logger.info(
            "Agent initialized",
            agent_name=self.agent_name,
            model=self.model_name,
            provider=settings.LLM_PROVIDER,
        )

    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's primary task

        Args:
            input_data: Input data for the agent

        Returns:
            Dictionary with agent execution results
        """
        pass

    def _log_execution_start(self, task: str, **kwargs):
        """Log execution start"""
        logger.info(
            f"{self.agent_name}: Starting {task}",
            agent=self.agent_name,
            task=task,
            **kwargs,
        )

    def _log_execution_complete(self, task: str, **kwargs):
        """Log execution completion"""
        logger.info(
            f"{self.agent_name}: Completed {task}",
            agent=self.agent_name,
            task=task,
            **kwargs,
        )

    def _log_error(self, task: str, error: Exception, **kwargs):
        """Log execution error"""
        logger.error(
            f"{self.agent_name}: Error in {task}",
            agent=self.agent_name,
            task=task,
            error=str(error),
            **kwargs,
        )
