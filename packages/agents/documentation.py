"""
Documentation Agent

Responsible for:
1. README.md with quick start guide
2. API documentation (OpenAPI/Swagger)
3. Architecture documentation
4. Deployment runbook
5. Developer guide
"""
from typing import Dict, Any
from langchain.prompts import ChatPromptTemplate
import structlog

from packages.agents.base import BaseAgent

logger = structlog.get_logger()


class DocumentationAgent(BaseAgent):
    """
    Documentation Agent

    Generates comprehensive documentation for the generated architecture.
    """

    def __init__(self):
        super().__init__("Documentation", model=None)

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute documentation generation

        Args:
            input_data: Must contain:
                - project_id: Project UUID
                - architecture: Architecture design
                - code: Generated code artifacts
                - infrastructure: Infrastructure artifacts

        Returns:
            Documentation artifacts
        """
        project_id = input_data["project_id"]
        architecture = input_data["architecture"]
        code = input_data.get("code", {})
        infrastructure = input_data.get("infrastructure", {})

        self._log_execution_start("documentation_generation", project_id=project_id)

        try:
            # Step 1: Generate README.md
            readme = await self._generate_readme(architecture, code, infrastructure)

            # Step 2: Generate API documentation (OpenAPI)
            api_docs = await self._generate_api_docs(architecture, code)

            # Step 3: Generate architecture documentation
            arch_docs = await self._generate_architecture_docs(architecture)

            # Step 4: Generate deployment runbook
            runbook = await self._generate_runbook(infrastructure)

            # Step 5: Generate developer guide
            dev_guide = await self._generate_developer_guide(architecture, code)

            # Step 6: Generate CONTRIBUTING.md
            contributing = await self._generate_contributing()

            result = {
                "project_id": project_id,
                "readme": readme,
                "api_docs": api_docs,
                "architecture_docs": arch_docs,
                "runbook": runbook,
                "developer_guide": dev_guide,
                "contributing": contributing,
                "status": "completed",
            }

            self._log_execution_complete(
                "documentation_generation", project_id=project_id
            )

            return result

        except Exception as e:
            self._log_error("documentation_generation", e, project_id=project_id)
            raise

    async def _generate_readme(
        self,
        architecture: Dict[str, Any],
        code: Dict[str, Any],
        infrastructure: Dict[str, Any],
    ) -> str:
        """Generate comprehensive README.md"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior technical writer creating README.md files.
Generate a comprehensive README.md with:
- Project title and description
- Key features
- Technology stack
- Prerequisites
- Quick start guide (installation, configuration, running)
- Project structure overview
- API endpoints summary
- Testing instructions
- Deployment guide
- Contributing guidelines
- License information

Use proper Markdown formatting with badges, code blocks, and sections.
Return ONLY the Markdown content.""",
                ),
                (
                    "user",
                    "Architecture: {architecture}\n\nCode: {code}\n\nInfrastructure: {infrastructure}",
                ),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {
                "architecture": str(architecture),
                "code": str(code),
                "infrastructure": str(infrastructure),
            }
        )

        return result.content

    async def _generate_api_docs(
        self, architecture: Dict[str, Any], code: Dict[str, Any]
    ) -> str:
        """Generate OpenAPI/Swagger documentation"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior API developer creating OpenAPI 3.0 specifications.
Generate a complete OpenAPI 3.0 spec in YAML format with:
- API info (title, version, description)
- Servers
- All endpoints with request/response schemas
- Authentication schemes
- Error responses
- Examples

Return ONLY the YAML content.""",
                ),
                (
                    "user",
                    "Architecture: {architecture}\n\nCode: {code}",
                ),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {"architecture": str(architecture), "code": str(code)}
        )

        return result.content

    async def _generate_architecture_docs(self, architecture: Dict[str, Any]) -> str:
        """Generate architecture documentation"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior software architect creating architecture documentation.
Generate comprehensive ARCHITECTURE.md with:
- System overview
- Architecture diagrams (include C4 diagrams if available)
- Component descriptions
- Data flow
- Technology decisions and rationale
- Architecture Decision Records (ADRs) summary
- Security architecture
- Scalability considerations
- Deployment architecture

Use proper Markdown formatting.
Return ONLY the Markdown content.""",
                ),
                ("user", "Architecture: {architecture}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke({"architecture": str(architecture)})

        return result.content

    async def _generate_runbook(self, infrastructure: Dict[str, Any]) -> str:
        """Generate deployment runbook"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior DevOps engineer creating deployment runbooks.
Generate a comprehensive RUNBOOK.md with:
- Prerequisites and requirements
- Local development setup (step-by-step)
- Docker Compose deployment
- Environment configuration
- Database migrations
- Monitoring and logging setup
- Backup and restore procedures
- Troubleshooting common issues
- Rollback procedures
- Health check endpoints

Use proper Markdown formatting with code blocks and checklists.
Return ONLY the Markdown content.""",
                ),
                ("user", "Infrastructure: {infrastructure}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke({"infrastructure": str(infrastructure)})

        return result.content

    async def _generate_developer_guide(
        self, architecture: Dict[str, Any], code: Dict[str, Any]
    ) -> str:
        """Generate developer guide"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior developer creating developer guides.
Generate a comprehensive DEVELOPER_GUIDE.md with:
- Development environment setup
- Project structure explanation
- Code organization and conventions
- Database schema and migrations
- API development guidelines
- Testing strategy (unit, integration, e2e)
- Debugging tips
- Code review checklist
- Performance optimization guidelines
- Security best practices

Use proper Markdown formatting with examples.
Return ONLY the Markdown content.""",
                ),
                (
                    "user",
                    "Architecture: {architecture}\n\nCode: {code}",
                ),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {"architecture": str(architecture), "code": str(code)}
        )

        return result.content

    async def _generate_contributing(self) -> str:
        """Generate CONTRIBUTING.md"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior open-source maintainer creating CONTRIBUTING.md.
Generate a comprehensive CONTRIBUTING.md with:
- How to contribute
- Code of conduct
- Development workflow (fork, branch, PR)
- Coding standards and style guide
- Commit message conventions
- Testing requirements
- Pull request process
- Issue reporting guidelines
- Community guidelines

Use proper Markdown formatting.
Return ONLY the Markdown content.""",
                ),
                ("user", "Generate a standard CONTRIBUTING.md file."),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke({})

        return result.content
