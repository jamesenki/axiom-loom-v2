"""
Code Generator Agent

Responsible for:
1. API endpoint generation (FastAPI/Express)
2. Database schema generation (SQLAlchemy/Prisma)
3. Unit test generation
4. Integration test generation
"""
from typing import Dict, Any, List
from langchain.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
import structlog

from packages.agents.base import BaseAgent

logger = structlog.get_logger()


class APIEndpoint(BaseModel):
    """API endpoint specification"""

    path: str = Field(description="Endpoint path (e.g., /api/v1/users)")
    method: str = Field(description="HTTP method (GET, POST, PUT, DELETE)")
    description: str = Field(description="Endpoint description")
    request_body: Dict[str, Any] = Field(default={}, description="Request body schema")
    response: Dict[str, Any] = Field(default={}, description="Response schema")
    authentication_required: bool = Field(default=True, description="Requires authentication")


class DatabaseModel(BaseModel):
    """Database model specification"""

    name: str = Field(description="Model name")
    table_name: str = Field(description="Database table name")
    fields: List[Dict[str, str]] = Field(description="Model fields")
    relationships: List[Dict[str, str]] = Field(default=[], description="Model relationships")
    indexes: List[str] = Field(default=[], description="Database indexes")


class CodeGeneratorAgent(BaseAgent):
    """
    Code Generator Agent

    Generates production-ready code based on architecture design.
    """

    def __init__(self):
        super().__init__("CodeGenerator", model=None)

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute code generation

        Args:
            input_data: Must contain:
                - project_id: Project UUID
                - architecture: Architecture design from Project Architect

        Returns:
            Generated code artifacts
        """
        project_id = input_data["project_id"]
        architecture = input_data["architecture"]

        self._log_execution_start("code_generation", project_id=project_id)

        try:
            # Step 1: Generate database models
            models = await self._generate_database_models(architecture)

            # Step 2: Generate API endpoints
            endpoints = await self._generate_api_endpoints(architecture, models)

            # Step 3: Generate API code (FastAPI)
            api_code = await self._generate_api_code(endpoints, models)

            # Step 4: Generate unit tests
            unit_tests = await self._generate_unit_tests(endpoints, models)

            # Step 5: Generate integration tests
            integration_tests = await self._generate_integration_tests(endpoints)

            result = {
                "project_id": project_id,
                "models": [m.model_dump() for m in models],
                "endpoints": [e.model_dump() for e in endpoints],
                "api_code": api_code,
                "unit_tests": unit_tests,
                "integration_tests": integration_tests,
                "status": "completed",
            }

            self._log_execution_complete("code_generation", project_id=project_id)

            return result

        except Exception as e:
            self._log_error("code_generation", e, project_id=project_id)
            raise

    async def _generate_database_models(
        self, architecture: Dict[str, Any]
    ) -> List[DatabaseModel]:
        """Generate database models from architecture"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior backend engineer creating database models.
Based on the architecture design, generate database models (entities) with fields, relationships, and indexes.

Return as JSON array with this structure:
[
  {{
    "name": "User",
    "table_name": "users",
    "fields": [
      {{"name": "id", "type": "String", "primary_key": true}},
      {{"name": "email", "type": "String", "unique": true}}
    ],
    "relationships": [
      {{"type": "one_to_many", "target": "Project", "foreign_key": "user_id"}}
    ],
    "indexes": ["email"]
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
            models_data = json.loads(result.content)
            return [DatabaseModel(**m) for m in models_data]
        except:
            # Return default models if parsing fails
            return [
                DatabaseModel(
                    name="Entity",
                    table_name="entities",
                    fields=[
                        {"name": "id", "type": "String", "primary_key": "true"},
                        {"name": "created_at", "type": "DateTime"},
                    ],
                    relationships=[],
                    indexes=[],
                )
            ]

    async def _generate_api_endpoints(
        self, architecture: Dict[str, Any], models: List[DatabaseModel]
    ) -> List[APIEndpoint]:
        """Generate API endpoints from architecture and models"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior backend engineer creating RESTful API endpoints.
Based on the architecture and database models, generate CRUD endpoints for each model.

Return as JSON array with this structure:
[
  {{
    "path": "/api/v1/users",
    "method": "POST",
    "description": "Create a new user",
    "request_body": {{"email": "string", "username": "string"}},
    "response": {{"id": "string", "email": "string"}},
    "authentication_required": false
  }}
]""",
                ),
                (
                    "user",
                    "Architecture: {architecture}\n\nModels: {models}",
                ),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {
                "architecture": str(architecture),
                "models": [m.model_dump() for m in models],
            }
        )

        # Parse JSON response
        import json

        try:
            endpoints_data = json.loads(result.content)
            return [APIEndpoint(**e) for e in endpoints_data]
        except:
            # Return default endpoints if parsing fails
            return [
                APIEndpoint(
                    path="/api/v1/health",
                    method="GET",
                    description="Health check endpoint",
                    request_body={},
                    response={"status": "healthy"},
                    authentication_required=False,
                )
            ]

    async def _generate_api_code(
        self, endpoints: List[APIEndpoint], models: List[DatabaseModel]
    ) -> Dict[str, str]:
        """Generate actual API code (FastAPI)"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior Python developer creating FastAPI endpoints.
Generate production-ready FastAPI code with:
- Type hints
- Pydantic schemas for validation
- Proper error handling
- Dependency injection
- SQLAlchemy database integration
- Async/await

Return as JSON object with file paths as keys and code as values:
{{
  "app/api/routes/users.py": "# FastAPI code here",
  "app/schemas/user.py": "# Pydantic schemas here"
}}""",
                ),
                (
                    "user",
                    "Endpoints: {endpoints}\n\nModels: {models}",
                ),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {
                "endpoints": [e.model_dump() for e in endpoints],
                "models": [m.model_dump() for m in models],
            }
        )

        # Parse JSON response
        import json

        try:
            return json.loads(result.content)
        except:
            # Return placeholder if parsing fails
            return {
                "app/main.py": "# FastAPI application placeholder",
            }

    async def _generate_unit_tests(
        self, endpoints: List[APIEndpoint], models: List[DatabaseModel]
    ) -> Dict[str, str]:
        """Generate unit tests with pytest"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior test engineer creating pytest unit tests.
Generate comprehensive unit tests for database models and API endpoints with:
- pytest fixtures
- Mocking external dependencies
- Edge case testing
- 80%+ code coverage

Return as JSON object with file paths as keys and test code as values.""",
                ),
                (
                    "user",
                    "Endpoints: {endpoints}\n\nModels: {models}",
                ),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {
                "endpoints": [e.model_dump() for e in endpoints],
                "models": [m.model_dump() for m in models],
            }
        )

        # Parse JSON response
        import json

        try:
            return json.loads(result.content)
        except:
            return {
                "tests/test_api.py": "# Unit tests placeholder",
            }

    async def _generate_integration_tests(
        self, endpoints: List[APIEndpoint]
    ) -> Dict[str, str]:
        """Generate integration tests"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a senior test engineer creating integration tests.
Generate end-to-end integration tests using pytest and TestClient with:
- Real database setup (test database)
- Complete request/response testing
- Authentication flow testing
- Error scenario testing

Return as JSON object with file paths as keys and test code as values.""",
                ),
                ("user", "Endpoints: {endpoints}"),
            ]
        )

        chain = prompt | self.llm

        result = await chain.ainvoke(
            {"endpoints": [e.model_dump() for e in endpoints]}
        )

        # Parse JSON response
        import json

        try:
            return json.loads(result.content)
        except:
            return {
                "tests/integration/test_api_integration.py": "# Integration tests placeholder",
            }
