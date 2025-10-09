# AXIOM-LOOM v2.0 Specification Revisions
## Local Development Focus - No Cloud Deployment

**Date**: October 2025
**Revision**: Based on user feedback to focus on local development

---

## Summary of Changes

### Key Decision: Local Development Only
- **NO cloud deployment** (AWS/Azure/GCP)
- **NO repository uplift** feature
- **Focus**: Generate, validate, test locally
- **Timeline**: Reduced from 9 months to 7 months
- **Budget**: Significantly reduced (no cloud infrastructure costs)

---

## Major Changes

### 1. Removed Features
- ❌ **Phase 4: Repository Uplift** - Completely removed
  - No existing repository analysis
  - No uplift agent
  - No batch processing of existing repos
  - FR-1.2 (Existing Repository Input) removed

### 2. Infrastructure as Code (FR-4)
**OLD**: Deploy to cloud (AWS/Azure/GCP)
**NEW**: Generate and validate only, test locally

**Changes**:
- Generate IaC templates (Terraform, CloudFormation, etc.)
- **Validate** templates (terraform validate, tflint, checkov)
- **Do NOT deploy** to any cloud provider
- Generate docker-compose.yml for **local testing**
- All infrastructure runs locally via Docker Compose

### 3. Timeline Adjustments

**OLD**: 9 months (6 phases)
```
Phase 1: Foundation (Months 1-2)
Phase 2: Multi-Agent Orchestration (Months 3-4)
Phase 3: Web UI (Month 5)
Phase 4: Repository Uplift (Month 6)         ← REMOVED
Phase 5: Production Hardening (Months 7-8)
Phase 6: Advanced Features (Month 9)
```

**NEW**: 7 months (5 phases)
```
Phase 1: Foundation (Months 1-2)
Phase 2: Multi-Agent Orchestration (Months 3-4)
Phase 3: Web UI (Month 5)
Phase 4: Local Testing & Quality (Months 6-7)  ← REVISED
Phase 5: Advanced Features (optional)          ← SIMPLIFIED
```

### 4. Phase 4: Local Testing & Quality (NEW)
**Goal**: Comprehensive local testing and validation

**Focus**:
- Local infrastructure via Docker Compose
- Comprehensive testing (unit, integration, e2e)
- Security scanning
- Performance testing (local)
- Documentation quality checks
- Tier scoring validation

**NOT Included**:
- ❌ Kubernetes deployment to cloud
- ❌ Production monitoring setup
- ❌ Cloud load balancing
- ❌ Multi-region deployment
- ❌ Cloud-based disaster recovery

**Included**:
- ✅ docker-compose.yml for entire stack
- ✅ Local PostgreSQL, Redis, services
- ✅ All services accessible on localhost
- ✅ Automated testing (pytest, jest)
- ✅ Security scanning (Bandit, Snyk)
- ✅ Local performance benchmarks

### 5. Budget Revisions

#### OLD Budget (9 months, cloud deployment)
- Personnel (9 months): $450K
- Cloud Infrastructure: $17K
- Tooling: $6K
- **Total**: $473K

#### NEW Budget (7 months, local only)
- Personnel (7 months): $350K
- Local Development: $2K (powerful dev machines)
- Tooling: $4K (reduced - no cloud tools)
- **Total**: ~$356K

**Savings**: ~$117K (25% reduction)

---

## Detailed Phase Breakdown (Revised)

### Phase 1: Foundation (Months 1-2)
**NO CHANGES** - Remains the same
- API Gateway
- Workflow Engine (Temporal/Prefect)
- Project Architect Agent
- Database (PostgreSQL)

### Phase 2: Multi-Agent Orchestration (Months 3-4)
**MODIFIED** - Infrastructure Agent changes

**Code Generation Agent**: No changes
**Documentation Agent**: No changes
**QA Agent**: No changes
**Repository Management Agent**: No changes

**Infrastructure Agent - REVISED**:
- Generate Terraform templates (validation only, no apply)
- Generate CloudFormation templates (validation only)
- Generate docker-compose.yml (USED for local testing)
- Generate Dockerfile (multi-stage)
- Generate Kubernetes manifests (templates only, for reference)
- **NO terraform apply**
- **NO kubectl apply**
- **NO cloud resource creation**

### Phase 3: Web UI & Visualization (Month 5)
**NO CHANGES** - Remains the same
- Project Wizard
- Workflow Visualization
- Results Dashboard
- User Management

### Phase 4: Local Testing & Quality (Months 6-7)
**NEW PHASE** - Replaces Production Hardening

#### Month 6: Local Infrastructure & Testing
**Goals**:
- Complete local testing environment
- Automated test suite
- Security validation

**Tasks**:
- [ ] Generate complete docker-compose.yml
  - API service
  - PostgreSQL database
  - Redis cache
  - Frontend (if generated)
  - Any additional services
- [ ] Local startup scripts
  - `./dev-up.sh` - Start all services
  - `./dev-down.sh` - Stop all services
  - `./dev-reset.sh` - Reset databases
- [ ] Automated testing
  - Unit tests (pytest/jest)
  - Integration tests (API endpoints)
  - E2E tests (if UI generated)
  - Test coverage reports
- [ ] Security scanning
  - Bandit (Python)
  - npm audit (Node.js)
  - Snyk (dependencies)
  - OWASP ZAP (API security)
- [ ] Code quality checks
  - Linters (pylint, eslint)
  - Formatters (black, prettier)
  - Type checking (mypy, tsc)
  - Complexity analysis

#### Month 7: Quality & Documentation
**Goals**:
- Validate all outputs
- Comprehensive documentation
- Tier scoring

**Tasks**:
- [ ] IaC validation
  - terraform validate
  - tflint
  - checkov (security)
  - Document what each template does
- [ ] Performance testing (local)
  - Load testing with k6 or Locust
  - Database query performance
  - API response times
  - Resource utilization
- [ ] Tier scoring implementation
  - Test coverage thresholds
  - Documentation completeness
  - Code quality metrics
  - Security scan results
  - Automated tier calculation
- [ ] Documentation review
  - README completeness
  - API documentation accuracy
  - Architecture diagrams
  - Deployment guides (for future cloud deployment)

**Deliverables**:
- Fully functional local development environment
- Comprehensive test suite (80%+ coverage)
- Security scan reports (clean)
- Validated IaC templates
- Complete documentation
- Tier scoring system

**Success Criteria**:
- `docker-compose up` brings up entire stack
- All tests pass locally
- Security scans: no critical vulnerabilities
- IaC validates successfully
- Tier scoring: 90%+ achieve Gold or higher

### Phase 5: Advanced Features (Optional/Future)
**SIMPLIFIED** - Nice-to-have features

This phase is now optional and can be done after initial release:
- Frontend code generation (React components)
- Multi-cloud IaC templates (Azure, GCP in addition to AWS)
- LLM cost optimization
- Team collaboration features
- Custom plugin system

---

## Updated Technology Stack

### Unchanged
- Frontend: React + TypeScript + Tailwind
- Backend: FastAPI (Python) or Express (Node.js)
- Workflow: Temporal or Prefect
- Agents: LangGraph + LangChain
- LLM: OpenAI GPT-4 Turbo / Anthropic Claude 3 Opus
- Database: PostgreSQL
- Cache: Redis

### Changed/Simplified
- **Infrastructure**: Docker Compose (local) instead of Kubernetes (cloud)
- **IaC**: Templates only (validate but don't deploy)
- **Monitoring**: Simple logging instead of Prometheus/Grafana
- **Deployment**: Local only

### Removed
- ❌ AWS EKS/ECS
- ❌ Kubernetes clusters
- ❌ Cloud load balancers
- ❌ Production monitoring tools (Datadog, etc.)
- ❌ Multi-region deployment
- ❌ Cloud-based CI/CD

---

## Updated Success Metrics

### Quality Metrics (Unchanged)
- ✅ 80% of projects achieve Gold tier or higher
- ✅ 90% of generated code passes tests
- ✅ 95% of generated IaC validates successfully

### Performance Metrics (Revised for Local)
- ✅ Small project generation <10 minutes
- ✅ API response time <200ms (95th percentile)
- ✅ Workflow success rate >95%
- ✅ Local docker-compose startup <30 seconds

### Cost Metrics (Revised)
- ✅ LLM cost per project <$5
- ✅ Infrastructure cost per project: $0 (local only)
- ✅ Total cost per project <$5 (just LLM)

### Adoption Metrics (Unchanged)
- ✅ 1,000 registered users in 6 months post-launch
- ✅ 100 active users (1+ project/month)
- ✅ 500 architecture packages generated

---

## Infrastructure Agent Behavior (Detailed)

### What the Infrastructure Agent DOES:
1. **Generates** Terraform HCL files
   - VPC, subnets, security groups
   - RDS database configuration
   - ECS/EKS compute resources
   - S3 buckets
   - Load balancers
   - All properly parameterized

2. **Validates** all IaC
   ```bash
   terraform init
   terraform validate   # ← THIS
   terraform plan       # ← THIS (shows what WOULD be created)
   # terraform apply    # ← NOT THIS (would actually create resources)
   ```

3. **Generates** docker-compose.yml
   ```yaml
   version: '3.8'
   services:
     api:
       build: ./api
       ports:
         - "3000:3000"
       environment:
         - DATABASE_URL=postgresql://postgres:password@db:5432/myapp
       depends_on:
         - db
         - redis

     db:
       image: postgres:15
       environment:
         - POSTGRES_PASSWORD=password
       volumes:
         - pgdata:/var/lib/postgresql/data

     redis:
       image: redis:7-alpine
       ports:
         - "6379:6379"

   volumes:
     pgdata:
   ```

4. **Generates** usage documentation
   ```markdown
   # Local Development

   ## Start the application
   docker-compose up -d

   ## View logs
   docker-compose logs -f

   ## Stop the application
   docker-compose down

   # Cloud Deployment (Future)

   If you want to deploy to AWS in the future:
   1. Review terraform/ directory
   2. Configure AWS credentials
   3. Run: terraform init && terraform plan
   4. Review the plan carefully
   5. Run: terraform apply
   ```

### What the Infrastructure Agent DOES NOT DO:
- ❌ Does not run `terraform apply`
- ❌ Does not create AWS/Azure/GCP accounts
- ❌ Does not configure cloud credentials
- ❌ Does not deploy to any cloud provider
- ❌ Does not create actual cloud resources
- ❌ Does not set up cloud monitoring
- ❌ Does not configure cloud networking

---

## Updated Functional Requirements Summary

| Requirement | OLD | NEW |
|-------------|-----|-----|
| FR-1.1: Greenfield Input | Deploy to AWS/Azure/GCP | Local Docker Compose OR IaC templates |
| FR-1.2: Existing Repo Uplift | Full feature | ❌ REMOVED |
| FR-1.3: Batch Processing | Yes | Renumbered to FR-1.2 |
| FR-4.1: Infrastructure | Deploy to cloud | Generate templates only |
| FR-4.2: IaC Frameworks | Deploy with all tools | Validate only |
| FR-4.3: Container Orchestration | Kubernetes + Docker | Docker Compose only (K8s templates for reference) |

---

## Migration from OLD Spec to NEW Spec

If you've already read the full specification, here's what changed:

### Section Updates
1. **Executive Summary**: Added "Local Development Focus"
2. **Vision & Objectives**: Removed "deployment automation"
3. **FR-1**: Removed FR-1.2 (Existing Repository Input)
4. **FR-4**: Completely rewritten for local-only focus
5. **Implementation Phases**: Removed Phase 4, revised Phase 5 → new Phase 4
6. **Resource Requirements**: Reduced budget and team size options
7. **Success Metrics**: Updated for local development

### Timeline
- OLD: 9 months
- NEW: 7 months
- Savings: 2 months (22% faster)

### Budget
- OLD: $473K
- NEW: $356K
- Savings: $117K (25% reduction)

---

## Next Steps

1. **Review this revision document**
2. **Approve the local-development-only approach**
3. **Proceed with Phase 1 implementation**
   - API Gateway
   - Workflow Engine
   - First Agent (Project Architect)
4. **Focus on local Docker Compose testing in Phase 4**

---

## Open Questions

1. **Future Cloud Deployment**: Should we keep cloud IaC templates for future use?
   - **Answer**: Yes, keep templates as reference, fully validated but not deployed

2. **Phase 5 (Advanced Features)**: Should this be part of v2.0 or v2.1?
   - **Recommendation**: v2.1 (after successful v2.0 release)

3. **Kubernetes Templates**: Generate K8s manifests even if not using them?
   - **Answer**: Yes, as templates/reference for future migration

4. **Multi-Cloud**: Generate templates for AWS, Azure, AND GCP?
   - **Recommendation**: Start with AWS only, add others in Phase 5

---

**Revision Status**: Complete
**Approved By**: [Pending]
**Next Review**: [Date]
**Version**: 2.0-R1 (Revised for Local Development)
