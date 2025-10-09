"""
Temporal worker main entry point

The worker polls Temporal for workflow tasks and executes activities.
"""
import asyncio
from temporalio.client import Client
from temporalio.worker import Worker
import structlog

from app.core.config import settings
from packages.workflow.workflows import ArchitectureGenerationWorkflow
from packages.workflow.activities import (
    analyze_requirements,
    generate_architecture,
    generate_code,
    generate_infrastructure,
    generate_documentation,
    assess_quality,
    create_repository,
)

logger = structlog.get_logger()

# Task queue name
TASK_QUEUE = "architecture-generation"


async def main():
    """Start the Temporal worker"""
    logger.info(
        "Starting Temporal worker",
        host=settings.TEMPORAL_HOST,
        port=settings.TEMPORAL_PORT,
        task_queue=TASK_QUEUE,
    )

    # Connect to Temporal
    client = await Client.connect(
        f"{settings.TEMPORAL_HOST}:{settings.TEMPORAL_PORT}",
        namespace="default",
    )

    # Create worker
    worker = Worker(
        client,
        task_queue=TASK_QUEUE,
        workflows=[ArchitectureGenerationWorkflow],
        activities=[
            analyze_requirements,
            generate_architecture,
            generate_code,
            generate_infrastructure,
            generate_documentation,
            assess_quality,
            create_repository,
        ],
    )

    logger.info("Worker started and listening for tasks")

    # Run worker until interrupted
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
