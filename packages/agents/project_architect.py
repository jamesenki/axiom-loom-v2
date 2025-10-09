"""
Project Architect Agent

Responsible for:
1. Requirements analysis
2. Architecture design (C4 diagrams)
3. Architecture Decision Records (ADRs)
4. Technology stack recommendations
"""
from typing import Dict, Any
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
import structlog

from packages.agents.base import BaseAgent

logger = structlog.get_logger()


# Output schemas for structured responses
class ArchitecturalDrivers(BaseModel):
    """Key architectural drivers identified from requirements"""

    quality_attributes: list[str] = Field(description="Quality attributes (scalability, security, etc.)")
    constraints: list[str] = Field(description="Technical and business constraints")
    assumptions: list[str] = Field(description="Key assumptions")


class SystemBoundary(BaseModel):
    """System boundary definition"""

    in_scope: list[str] = Field(description="What is in scope")
    out_of_scope: list[str] = Field(description="What is out of scope")
    external_systems: list[str] = Field(description="External systems to integrate with")


class Component(BaseModel):
    """System component"""

    name: str = Field(description="Component name")
    description: str = Field(description="Component description")
    responsibilities: list[str] = Field(description="Component responsibilities")
    technology: str = Field(description="Recommended technology")


class RequirementsAnalysis(BaseModel):
    """Complete requirements analysis output"""

    architectural_drivers: ArchitecturalDrivers
    system_boundary: SystemBoundary
    key_components: list[Component]
    technology_stack: Dict[str, str] = Field(description="Recommended technology stack")


class ProjectArchitectAgent(BaseAgent):
    """
    Project Architect Agent

    Uses LLM to analyze requirements and design architecture.
    """

    def __init__(self):
        super().__init__("ProjectArchitect", model=None)

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute architecture generation

        Args:
            input_data: Must contain:
                - project_id: Project UUID
                - requirements: Product brief text
                - domain: Target domain

        Returns:
            Architecture analysis and design
        """
        project_id = input_data["project_id"]
        requirements = input_data["requirements"]
        domain = input_data["domain"]

        self._log_execution_start("architecture_generation", project_id=project_id)

        try:
            # Step 1: Analyze requirements
            analysis = await self._analyze_requirements(requirements, domain)

            # Step 2: Generate C4 diagrams (PlantUML)
            c4_context = await self._generate_c4_context(analysis, domain)
            c4_container = await self._generate_c4_container(analysis, domain)

            # Step 3: Generate ADRs
            adrs = await self._generate_adrs(analysis)

            # Step 4: Technology recommendations
            tech_stack = await self._recommend_technologies(analysis, domain)

            result = {
                "project_id": project_id,
                "analysis": analysis,
                "c4_context": c4_context,
                "c4_container": c4_container,
                "adrs": adrs,
                "technology_stack": tech_stack,
                "status": "completed",
            }

            self._log_execution_complete("architecture_generation", project_id=project_id)

            return result

        except Exception as e:
            self._log_error("architecture_generation", e, project_id=project_id)
            raise

    async def _analyze_requirements(
        self, requirements: str, domain: str
    ) -> RequirementsAnalysis:
        """Analyze requirements and identify architectural drivers"""

        parser = PydanticOutputParser(pydantic_object=RequirementsAnalysis)

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior software architect specializing in {domain} domain.
Analyze the given requirements and identify architectural drivers, system boundaries, and key components.

{format_instructions}""",
                ),
                ("user", "Requirements:\n\n{requirements}"),
            ]
        )

        chain = prompt | self.llm | parser

        result = await chain.ainvoke(
            {
                "domain": domain,
                "requirements": requirements,
                "format_instructions": parser.get_format_instructions(),
            }
        )

        return result

    async def _generate_c4_context(
        self, analysis: RequirementsAnalysis, domain: str
    ) -> str:
        """Generate C4 Context diagram in PlantUML format"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a software architect creating C4 Context diagrams.
Generate a PlantUML C4 Context diagram showing the system and its users and external systems.

Use this format:
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Context.puml

Person(user, "User", "Description")
System(system, "System Name", "Description")
System_Ext(external, "External System", "Description")

Rel(user, system, "Uses")
Rel(system, external, "Integrates with")

@enduml""",
                ),
                ("user", "Analysis:\n\n{analysis}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke({"analysis": analysis.model_dump_json()})

        return result.content

    async def _generate_c4_container(
        self, analysis: RequirementsAnalysis, domain: str
    ) -> str:
        """Generate C4 Container diagram in PlantUML format"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a software architect creating C4 Container diagrams.
Generate a PlantUML C4 Container diagram showing the high-level containers (applications, databases) and their interactions.

Use this format:
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml

Container(web, "Web Application", "Technology", "Description")
Container(api, "API", "Technology", "Description")
ContainerDb(db, "Database", "Technology", "Description")

Rel(web, api, "Uses", "Protocol")
Rel(api, db, "Reads/Writes", "Protocol")

@enduml""",
                ),
                ("user", "Analysis:\n\n{analysis}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke({"analysis": analysis.model_dump_json()})

        return result.content

    async def _generate_adrs(self, analysis: RequirementsAnalysis) -> list[Dict[str, str]]:
        """Generate Architecture Decision Records"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a software architect creating Architecture Decision Records (ADRs).
Generate 3-5 ADRs for the most important architectural decisions based on the analysis.

Each ADR should follow this format:
# ADR-XXX: Title

## Status
Accepted

## Context
What is the issue we're seeing that motivates this decision?

## Decision
What is the change we're proposing?

## Consequences
What becomes easier or more difficult because of this change?

Return as JSON array with keys: title, status, context, decision, consequences""",
                ),
                ("user", "Analysis:\n\n{analysis}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke({"analysis": analysis.model_dump_json()})

        # Parse JSON response
        import json

        try:
            adrs = json.loads(result.content)
            return adrs
        except:
            # If parsing fails, return empty list
            return []

    async def _recommend_technologies(
        self, analysis: RequirementsAnalysis, domain: str
    ) -> Dict[str, str]:
        """Recommend specific technologies for the technology stack"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior technical architect recommending technologies for a {domain} system.
Based on the analysis, recommend specific technologies for:
- Backend framework
- Frontend framework
- Database
- Message broker (if needed)
- Deployment platform
- Monitoring/observability

Return as JSON with these keys.""",
                ),
                ("user", "Analysis:\n\n{analysis}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {"domain": domain, "analysis": analysis.model_dump_json()}
        )

        # Parse JSON response
        import json

        try:
            tech_stack = json.loads(result.content)
            return tech_stack
        except:
            # If parsing fails, return defaults
            return {
                "backend": "FastAPI (Python)",
                "frontend": "React (TypeScript)",
                "database": "PostgreSQL",
                "deployment": "Docker Compose",
            }
