# PortFlow
### Smart Dry-Port, Customs & Freight Rail Hub Management System

PortFlow is an academic full-stack Django application that simulates the operational activities of an inland dry port and freight terminal.

It provides a centralized platform for freight processing, container management, yard operations, customs clearance, financial processing, warehouse operations, security inspections, and controlled gate release.

> **Project status:** Core application implemented. End-to-end workflow demonstrated. Automated test suite passing.

---

## 1. Project Overview

PortFlow models the operational journey of freight containers through a simulated dry-port environment.

The application coordinates operational departments and enforces backend validation before containers can be released.

The system emphasizes:

- Centralized operational records.
- Role-based access control.
- Container lifecycle management.
- Departmental workflow coordination.
- Customs and financial accountability.
- Warehouse and security verification.
- Controlled gate-pass issuance and release.
- Automated testing and data integrity.

## 2. Implemented Modules

| Module | Responsibility |
|---|---|
| Accounts | Authentication, user accounts, roles and permissions |
| Freight | Freight manifests and container records |
| Yard | Yard zones, slots and container allocation |
| Customs | Declarations, inspections, duty assessment and holds |
| Finance | Invoices, duties and payment verification |
| Warehouse | Warehouse receipts, storage and allocation |
| Security | Security inspections and security holds |
| Gate | Gate-pass issuance and container release |
| QA | Testing and development quality-assurance support |

The application uses Django's modular architecture to separate operational responsibilities.

## 3. Critical Release Control

A central business principle of PortFlow is:

**A container must not leave the terminal unless all required release conditions are satisfied.**

Before gate-pass issuance and final release, backend services verify the applicable conditions, including:

1. Container is currently in the yard.
2. Freight manifest is in the required processing state.
3. Customs declaration is approved.
4. No active customs hold exists.
5. Customs duties have been assessed.
6. Financial invoice is paid.
7. Verified payments cover the invoice total.
8. Warehouse receipt is stored.
9. Required security inspection has passed.
10. No active security hold exists.

The release service rechecks eligibility when the container is released. Expired, used, or invalid gate passes cannot be reused.

Critical operations use database transactions and backend validation.

Machine-learning risk assessment, where developed, is advisory and must never independently authorize container release.

## 4. Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python 3.13 |
| Backend Framework | Django 5.2.20 |
| Database | PostgreSQL 18.6 |
| Database Access | Django ORM |
| Database Driver | Psycopg 3 |
| Frontend | Django Templates |
| Markup and Styling | HTML5 and CSS3 |
| Client-side Interactivity | JavaScript |
| Testing | Django TestCase and pytest-django |
| Version Control | Git and GitHub |
| Development Environment | Visual Studio Code and PowerShell |

Exact dependency versions are maintained in the project dependency files.

## 5. Architecture

PortFlow follows a **modular Django monolith architecture**.

The application separates:

- Presentation and request handling.
- Business workflow and service logic.
- Database models and relationships.
- Authentication and authorization.
- Operational modules.
- Testing and quality assurance.

Django Templates provide the server-rendered user interface.

PostgreSQL provides persistent relational data storage.

Critical business operations apply backend validation and database transactions to protect operational integrity.

## 6. User Roles

The application defines the following operational roles:

- Administrator
- Freight Operator
- Importer
- Clearing Agent
- Customs Inspector
- Customs Supervisor
- Warehouse Manager
- Financial Officer
- Security Officer
- Yard Operator

Access to operational functionality is controlled through role-based permissions.

## 7. Repository Structure

```text
PortFlow/
|
+-- accounts/       # Authentication and permissions
+-- config/         # Django project configuration
+-- freight/        # Freight and container management
+-- yard/           # Yard operations
+-- customs/        # Customs processing
+-- finance/        # Financial operations
+-- warehouse/      # Warehouse management
+-- security/       # Security inspections and holds
+-- gate/           # Gate passes and container release
+-- qa/             # Quality assurance support
|
+-- docs/
|   +-- architecture/
|   +-- database/
|   +-- decisions/
|   +-- design/
|   +-- planning/
|   +-- presentation/
|   +-- references/
|   +-- security/
|   +-- testing/
|   +-- user-manual/
|   +-- workflows/
|
+-- manage.py
+-- requirements.txt
+-- pytest.ini
+-- README.md
+-- CHANGELOG.md
+-- .gitignore
```

## 8. Documentation

Project documentation is maintained under `docs/`.

| Document | Purpose |
|---|---|
| PROJECT_SCOPE.md | Project objectives and boundaries |
| REQUIREMENTS.md | Functional and non-functional requirements |
| MASTER_ROADMAP.md | Overall development roadmap |
| SPRINT_TRACKER.md | Development progress |
| COMPLETION_MATRIX.md | Requirement and implementation traceability |
| TECH_STACK.md | Technology selection |
| SYSTEM_ARCHITECTURE.md | System architecture |
| DATABASE_DESIGN.md | Database design and relationships |
| DATA_DICTIONARY.md | Model and field definitions |
| BUSINESS_WORKFLOWS.md | Operational business processes |
| CONTAINER_LIFECYCLE.md | Container states and transitions |
| SECURITY_PLAN.md | Security and access-control requirements |
| TEST_STRATEGY.md | Testing approach |
| UI_UX_PLAN.md | Interface design |
| ARCHITECTURE_DECISIONS.md | Architectural decisions |
| DEMO_AND_VIVA_PLAN.md | Academic demonstration preparation |

## 9. Testing and Verification

The automated Django test suite currently contains **137 tests**, all passing in the latest full-suite run.

The following verification commands have also completed successfully:

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test -v 1
```

Latest verified results:

- 137 tests passed.
- No Django system-check issues.
- No uncommitted model migration changes detected.

## 10. Demonstrated Operational Workflow

The end-to-end demonstration includes:

1. Freight manifest processing.
2. Container registration.
3. Yard allocation.
4. Customs declaration and inspection.
5. Duty assessment.
6. Invoice and payment verification.
7. Warehouse receipt and storage.
8. Security inspection and hold management.
9. Gate-pass issuance.
10. Final container release and departure recording.

The demonstration successfully processed container `MSCU7654321` through the release workflow.

## 11. Project Boundaries

PortFlow is an academic operational simulation.

It does not claim live integration with:

- Pakistan Customs or FBR systems.
- WeBOC or Pakistan Single Window.
- Commercial banking or payment gateways.
- Live railway tracking infrastructure.
- Physical X-ray or scanning equipment.

External processes are represented through controlled application workflows and simulated records.

## 12. Academic Demonstration

**Academic demonstration target: 5 January 2027.**

The demonstration focuses on the complete container-processing lifecycle, departmental coordination, access control, release verification, and gate exit.

## 13. Project Progress

Development progress and implementation traceability are maintained through:

- `docs/planning/SPRINT_TRACKER.md`
- `docs/planning/COMPLETION_MATRIX.md`
- `docs/planning/MASTER_ROADMAP.md`
- `CHANGELOG.md`

Only implemented and verified functionality should be represented as completed.

---

**PortFlow - Smart Dry-Port, Customs & Freight Rail Hub Management System**
