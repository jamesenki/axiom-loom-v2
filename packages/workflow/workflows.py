"""
Temporal workflow definitions
"""
from datetime import timedelta
from temporalio import workflow
from temporalio.common import RetryPolicy
import structlog

logger = structlog.get_logger()

# Import activities
with workflow.unsafe.imports_passed_through():
    from packages.workflow.activities import (
        analyze_requirements,
        generate_architecture,
        generate_code,
        generate_infrastructure,
        generate_documentation,
        assess_quality,
    )


@workflow.defn
class ArchitectureGenerationWorkflow:
    """
    Main workflow for autonomous architecture generation

    This workflow orchestrates the 6 AI agents to generate a complete
    architecture package from a product brief.
    """

    def __init__(self):
        self.project_id: str = ""
        self.current_phase: str = ""
        self.progress: int = 0

    @workflow.run
    async def run(self, project_id: str, requirements: str, domain: str) -> dict:
        """
        Execute the architecture generation workflow

        Args:
            project_id: Project UUID
            requirements: Product brief / requirements
            domain: Target domain (automotive, iot, manufacturing, universal)

        Returns:
            Dictionary with workflow results and artifact IDs
        """
        logger.info(
            "Starting architecture generation workflow",
            project_id=project_id,
            domain=domain,
        )

        self.project_id = project_id
        results = {}

        # Configure retry policy for activities
        retry_policy = RetryPolicy(
            initial_interval=timedelta(seconds=1),
            maximum_interval=timedelta(seconds=30),
            maximum_attempts=3,
        )

        # Phase 1: Requirements Analysis (Project Architect Agent)
        self.current_phase = "requirements_analysis"
        self.progress = 10
        logger.info("Phase 1: Requirements Analysis", project_id=project_id)

        analysis_result = await workflow.execute_activity(
            analyze_requirements,
            args=[project_id, requirements, domain],
            start_to_close_timeout=timedelta(minutes=10),
            retry_policy=retry_policy,
        )
        results["requirements_analysis"] = analysis_result

        # Phase 2: Architecture Design (Project Architect Agent)
        self.current_phase = "architecture_design"
        self.progress = 25
        logger.info("Phase 2: Architecture Design", project_id=project_id)

        architecture_result = await workflow.execute_activity(
            generate_architecture,
            args=[project_id, analysis_result],
            start_to_close_timeout=timedelta(minutes=15),
            retry_policy=retry_policy,
        )
        results["architecture"] = architecture_result

        # Phase 3: Code Generation (Code Generator Agent)
        self.current_phase = "code_generation"
        self.progress = 45
        logger.info("Phase 3: Code Generation", project_id=project_id)

        code_result = await workflow.execute_activity(
            generate_code,
            args=[project_id, architecture_result],
            start_to_close_timeout=timedelta(minutes=20),
            retry_policy=retry_policy,
        )
        results["code"] = code_result

        # Phase 4: Infrastructure as Code (Infrastructure Agent)
        self.current_phase = "infrastructure_generation"
        self.progress = 65
        logger.info("Phase 4: Infrastructure Generation", project_id=project_id)

        infra_result = await workflow.execute_activity(
            generate_infrastructure,
            args=[project_id, architecture_result],
            start_to_close_timeout=timedelta(minutes=10),
            retry_policy=retry_policy,
        )
        results["infrastructure"] = infra_result

        # Phase 5: Documentation (Documentation Agent)
        self.current_phase = "documentation_generation"
        self.progress = 80
        logger.info("Phase 5: Documentation Generation", project_id=project_id)

        docs_result = await workflow.execute_activity(
            generate_documentation,
            args=[project_id, architecture_result, code_result],
            start_to_close_timeout=timedelta(minutes=15),
            retry_policy=retry_policy,
        )
        results["documentation"] = docs_result

        # Phase 6: Quality Assessment (QA Agent)
        self.current_phase = "quality_assessment"
        self.progress = 95
        logger.info("Phase 6: Quality Assessment", project_id=project_id)

        qa_result = await workflow.execute_activity(
            assess_quality,
            args=[project_id, results],
            start_to_close_timeout=timedelta(minutes=10),
            retry_policy=retry_policy,
        )
        results["quality_assessment"] = qa_result

        # Workflow complete
        self.current_phase = "completed"
        self.progress = 100
        logger.info("Architecture generation workflow completed", project_id=project_id)

        return {
            "status": "completed",
            "project_id": project_id,
            "results": results,
        }

    @workflow.query
    def get_status(self) -> dict:
        """Query current workflow status"""
        return {
            "project_id": self.project_id,
            "current_phase": self.current_phase,
            "progress": self.progress,
        }
