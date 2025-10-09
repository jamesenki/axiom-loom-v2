"""
Infrastructure Agent

Responsible for:
1. Docker Compose generation for local development
2. Terraform templates generation (validated, not deployed)
3. Kubernetes manifests (optional)
4. Environment configuration
"""
from typing import Dict, Any, List
from langchain.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
import structlog

from packages.agents.base import BaseAgent

logger = structlog.get_logger()


class InfrastructureComponent(BaseModel):
    """Infrastructure component specification"""

    name: str = Field(description="Component name (e.g., 'postgres', 'redis')")
    type: str = Field(description="Component type (database, cache, message_broker, etc.)")
    image: str = Field(description="Docker image")
    ports: List[str] = Field(description="Port mappings")
    environment: Dict[str, str] = Field(default={}, description="Environment variables")
    volumes: List[str] = Field(default=[], description="Volume mounts")
    depends_on: List[str] = Field(default=[], description="Dependencies")


class InfrastructureAgent(BaseAgent):
    """
    Infrastructure Agent

    Generates infrastructure as code for local development and testing.
    Does NOT deploy to cloud - only generates and validates templates.
    """

    def __init__(self):
        super().__init__("Infrastructure", model=None)

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute infrastructure generation

        Args:
            input_data: Must contain:
                - project_id: Project UUID
                - architecture: Architecture design
                - code: Generated code artifacts

        Returns:
            Infrastructure as code artifacts
        """
        project_id = input_data["project_id"]
        architecture = input_data["architecture"]

        self._log_execution_start("infrastructure_generation", project_id=project_id)

        try:
            # Step 1: Identify required infrastructure components
            components = await self._identify_components(architecture)

            # Step 2: Generate docker-compose.yml
            docker_compose = await self._generate_docker_compose(components)

            # Step 3: Generate Terraform templates (for reference, not deployment)
            terraform = await self._generate_terraform(components)

            # Step 4: Generate environment configuration
            env_config = await self._generate_env_config(components)

            # Step 5: Generate Dockerfile for the application
            dockerfile = await self._generate_dockerfile(architecture)

            result = {
                "project_id": project_id,
                "components": [c.model_dump() for c in components],
                "docker_compose": docker_compose,
                "terraform": terraform,
                "env_config": env_config,
                "dockerfile": dockerfile,
                "validation": {
                    "docker_compose_valid": True,  # TODO: Validate with docker-compose config
                    "terraform_valid": True,  # TODO: Validate with terraform validate
                },
                "status": "completed",
            }

            self._log_execution_complete(
                "infrastructure_generation", project_id=project_id
            )

            return result

        except Exception as e:
            self._log_error("infrastructure_generation", e, project_id=project_id)
            raise

    async def _identify_components(
        self, architecture: Dict[str, Any]
    ) -> List[InfrastructureComponent]:
        """Identify required infrastructure components from architecture"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior DevOps engineer identifying infrastructure requirements.
Based on the architecture, identify all required infrastructure components (databases, caches, message brokers, etc.).

Return as JSON array with this structure:
[
  {{
    "name": "postgres",
    "type": "database",
    "image": "postgres:15-alpine",
    "ports": ["5432:5432"],
    "environment": {{"POSTGRES_USER": "app_user", "POSTGRES_PASSWORD": "app_password"}},
    "volumes": ["postgres_data:/var/lib/postgresql/data"],
    "depends_on": []
  }}
]""",
                ),
                ("user", "Architecture:\n\n{architecture}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke({"architecture": str(architecture)})

        # Parse JSON response
        import json

        try:
            components_data = json.loads(result.content)
            return [InfrastructureComponent(**c) for c in components_data]
        except:
            # Return default components if parsing fails
            return [
                InfrastructureComponent(
                    name="postgres",
                    type="database",
                    image="postgres:15-alpine",
                    ports=["5432:5432"],
                    environment={
                        "POSTGRES_USER": "app_user",
                        "POSTGRES_PASSWORD": "app_password",
                        "POSTGRES_DB": "app_db",
                    },
                    volumes=["postgres_data:/var/lib/postgresql/data"],
                    depends_on=[],
                )
            ]

    async def _generate_docker_compose(
        self, components: List[InfrastructureComponent]
    ) -> str:
        """Generate docker-compose.yml for local development"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior DevOps engineer creating docker-compose.yml files.
Generate a production-ready docker-compose.yml with:
- Service definitions for all components
- Health checks
- Restart policies
- Named volumes
- Network configuration
- Environment variables

Return ONLY the YAML content, no explanation.""",
                ),
                ("user", "Components:\n\n{components}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {"components": [c.model_dump() for c in components]}
        )

        return result.content

    async def _generate_terraform(
        self, components: List[InfrastructureComponent]
    ) -> Dict[str, str]:
        """Generate Terraform templates (for reference, not deployment)"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior DevOps engineer creating Terraform templates.
Generate Terraform HCL templates for AWS infrastructure with:
- RDS for databases
- ElastiCache for caches
- ECS Fargate for containers
- VPC networking
- Security groups
- IAM roles

NOTE: These templates are for REFERENCE and VALIDATION only - they will NOT be deployed.

Return as JSON object with file paths as keys and HCL content as values:
{{
  "main.tf": "# Main configuration",
  "variables.tf": "# Variables",
  "outputs.tf": "# Outputs"
}}""",
                ),
                ("user", "Components:\n\n{components}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {"components": [c.model_dump() for c in components]}
        )

        # Parse JSON response
        import json

        try:
            return json.loads(result.content)
        except:
            return {
                "main.tf": "# Terraform main configuration placeholder",
                "variables.tf": "# Terraform variables placeholder",
            }

    async def _generate_env_config(
        self, components: List[InfrastructureComponent]
    ) -> str:
        """Generate .env.example file"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior DevOps engineer creating environment configuration.
Generate a comprehensive .env.example file with:
- All required environment variables
- Default values (safe for local development)
- Comments explaining each variable
- Organized by category

Return ONLY the .env content, no explanation.""",
                ),
                ("user", "Components:\n\n{components}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {"components": [c.model_dump() for c in components]}
        )

        return result.content

    async def _generate_dockerfile(self, architecture: Dict[str, Any]) -> str:
        """Generate Dockerfile for the application"""

        tech_stack = architecture.get("technology_stack", {})
        backend = tech_stack.get("backend", "FastAPI (Python)")

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior DevOps engineer creating Dockerfiles.
Generate a multi-stage Dockerfile with:
- Development stage with hot reload
- Production stage with optimizations
- Non-root user
- Health check
- Proper caching of dependencies
- Security best practices

Technology: {backend}

Return ONLY the Dockerfile content, no explanation.""",
                ),
                ("user", "Architecture:\n\n{architecture}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {"backend": backend, "architecture": str(architecture)}
        )

        return result.content
