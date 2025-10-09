"""
Temporal workflow client configuration
"""
from temporalio.client import Client
from app.core.config import settings
import structlog

logger = structlog.get_logger()


async def get_temporal_client() -> Client:
    """
    Get or create Temporal client connection

    Returns:
        Temporal Client instance
    """
    try:
        client = await Client.connect(
            f"{settings.TEMPORAL_HOST}:{settings.TEMPORAL_PORT}",
            namespace="default",
        )
        logger.info(
            "Connected to Temporal",
            host=settings.TEMPORAL_HOST,
            port=settings.TEMPORAL_PORT,
        )
        return client
    except Exception as e:
        logger.error("Failed to connect to Temporal", error=str(e))
        raise


async def close_temporal_client(client: Client):
    """Close Temporal client connection"""
    if client:
        await client.close()
        logger.info("Closed Temporal client connection")
