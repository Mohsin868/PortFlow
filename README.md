# PortFlow
### Smart Dry-Port, Customs & Freight Rail Hub Management System

PortFlow is an academic full-stack web application designed to simulate the operational activities of an inland dry port and freight terminal.

The system brings together freight transport, container management, yard operations, customs processing, inspections, financial clearance, warehouse operations and controlled gate release within one centralized platform.

> **Project status:** Planning and system design completed; application implementation is forthcoming.

---

## 1. Project Overview

Dry ports coordinate multiple operational departments and stakeholders. Managing freight movements, container records, customs declarations, inspections, payments and final release requires accurate records and coordination.

PortFlow aims to provide a centralized operational environment where authorized users can manage these activities and track the progress of freight containers.

The system emphasizes:
- Centralized operational records.
- Role-based access control.
- Traceable container lifecycle management.
- Departmental workflow coordination.
- Controlled release authorization.
- Financial and customs accountability.
- Automated testing and data integrity.

## 2. Core Modules

| Module | Responsibility |
|---|---|
| Authentication and Authorization | User accounts, roles and permissions |
| Customer Management | Importers, clearing agents and contacts |
| Transport Management | Trains, wagons, trucks, drivers and movements |
| Manifest Management | Freight manifests and cargo details |
| Container Management | Container registration and identification |
| Weighbridge | Weight records and discrepancy checks |
| Yard Management | Yard zones, slots, allocation and movement |
| Customs Management | Declarations, HS codes, decisions and holds |
| Risk Assessment | Operational risk indicators and advisory assessment |
| Inspection Management | Physical inspection and simulated X-ray records |
| Financial Management | Duties, invoices, payments and adjustments |
| Warehouse Management | Warehouse allocation and dispatch |
| Release Management | Centralized release eligibility verification |
| Gate Management | Gate passes, security checks and exit records |
| Document Management | Operational documents and revisions |
| Notifications | Operational notifications |
| Audit Management | Accountability and activity history |
| Dashboards and Reports | Operational summaries and reporting |

These are planned modules; their implementation status will be tracked separately.

## 3. Critical Release Control

A central business principle of PortFlow is that a container must not leave the terminal unless all applicable release conditions are satisfied.

The release verification process is intended to check:

1. Customs clearance.
2. Completion of required inspections.
3. Financial clearance.
4. Required warehouse authorization.
5. Absence of applicable active holds and blocking exceptions.
6. Required security authorization.

Gate-pass issuance and exit recording must follow successful release verification.

Machine learning may support advisory risk assessment, but it must never independently authorize a container's release.

## 4. Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python 3.14 |
| Backend Framework | Django 5.2 LTS |
| Database | PostgreSQL 18 |
| Database Access | Django ORM |
| Database Driver | Psycopg 3 |
| Frontend | Django Templates |
| UI Framework | Bootstrap 5 |
| Markup and Styling | HTML5 and CSS3 |
| Client-side Interactivity | Vanilla JavaScript |
| Charts | Chart.js |
| Data Processing | Pandas and NumPy |
| Machine Learning | Scikit-learn |
| Model Persistence | Joblib |
| Testing | Django TestCase and pytest-django |
| PDF Generation | ReportLab |
| Version Control | Git and GitHub |
| Development Environment | Visual Studio Code and PowerShell |

The exact installed package versions will be recorded in the project's dependency files during implementation.

## 5. Architecture

PortFlow follows a modular Django monolith architecture.

The planned application structure separates:
- Presentation and request handling.
- Business services and workflow logic.
- Data models and database relationships.
- Authentication and authorization.
- Reporting and supporting functionality.

Critical business operations will use backend validation and appropriate database transactions.

Django Templates will provide the server-rendered user interface rather than a separate React application.

## 6. User Roles

The planned operational roles include:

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

Access will be restricted according to role permissions and applicable record ownership rules.

## 7. Repository Structure

The documentation structure currently includes:

    PortFlow/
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
    +-- README.md
    +-- CHANGELOG.md
    +-- .gitignore

The Django application directories and configuration files will be added after the documentation review.

## 8. Documentation

| Document | Purpose |
|---|---|
| PROJECT_SCOPE.md | Project objectives and boundaries |
| REQUIREMENTS.md | Functional and non-functional requirements |
| MASTER_ROADMAP.md | Overall implementation roadmap |
| SPRINT_TRACKER.md | Daily development progress |
| COMPLETION_MATRIX.md | Requirement-to-test traceability |
| TECH_STACK.md | Technology selection |
| SYSTEM_ARCHITECTURE.md | System structure and architecture |
| DATABASE_DESIGN.md | Database design and relationships |
| DATA_DICTIONARY.md | Planned model and field definitions |
| BUSINESS_WORKFLOWS.md | Operational business processes |
| CONTAINER_LIFECYCLE.md | Container states and transitions |
| SECURITY_PLAN.md | Security and access-control requirements |
| TEST_STRATEGY.md | Testing approach |
| UI_UX_PLAN.md | User interface and experience |
| ARCHITECTURE_DECISIONS.md | Recorded architectural decisions |
| DEMO_AND_VIVA_PLAN.md | Academic demonstration preparation |

## 9. Project Boundaries

PortFlow is an academic operational simulation.

It does not claim to provide live integration with:
- Pakistan Customs or FBR systems.
- WeBOC or Pakistan Single Window.
- Commercial banking or payment gateways.
- Live railway tracking infrastructure.
- Physical X-ray or scanning equipment.

External processes will be represented through controlled application workflows and simulated records.

## 10. Development Priorities

Development will follow this order:

1. Project foundation and database configuration.
2. Authentication and authorization.
3. Transport, manifests and container management.
4. Yard management.
5. Customs and inspections.
6. Financial and warehouse operations.
7. Release verification and gate management.
8. Documents, audit and notifications.
9. Dashboards and reporting.
10. Testing, stabilization and demonstration preparation.

A working end-to-end operational workflow takes priority over optional enhancements.

## 11. Demonstration Target

**Academic demonstration target: 5 January 2027.**

The demonstration will focus on a complete container-processing scenario, including arrival, registration, yard allocation, customs processing, inspections, financial clearance, release verification and gate exit.

## 12. Project Documentation and Progress

Development progress is maintained through:
- `docs/planning/SPRINT_TRACKER.md`
- `docs/planning/COMPLETION_MATRIX.md`
- `docs/planning/MASTER_ROADMAP.md`
- `CHANGELOG.md`

Only implemented and verified functionality will be represented as completed.

---

**PortFlow - Smart Dry-Port, Customs & Freight Rail Hub Management System**