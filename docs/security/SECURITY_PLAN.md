# PortFlow — Security Plan

**Project:** PortFlow  
**Document:** Application Security Specification  
**Version:** 1.0  
**Status:** Proposed  
**Target Demonstration:** 5 January 2027

---

# 1. Purpose

This document defines the security architecture and protection requirements for PortFlow.

It establishes how the application protects:

- User accounts and authentication credentials.
- Role-based permissions.
- Customer and business records.
- Customs declarations and inspection records.
- Financial information.
- Uploaded documents.
- Operational records and container movements.
- Audit history.
- Application configuration and secrets.

Security requirements must be enforced on the backend. Hiding buttons or pages in the frontend is not an authorization mechanism.

# 2. Security Objectives

PortFlow must provide:

1. Confidentiality: users can only access information they are authorized to view.
2. Integrity: unauthorized users cannot modify protected business records.
3. Availability: ordinary failures must not compromise the entire application.
4. Accountability: important actions must be attributable to authenticated users.
5. Least privilege: users receive only the permissions needed for their responsibilities.
6. Defense in depth: multiple security controls protect critical operations.
7. Traceability: sensitive changes and security-relevant events are auditable.

# 3. Security Architecture

The application uses Django's built-in security facilities and a modular authorization design.

Security controls are applied at several layers:

| Layer | Security responsibility |
|---|---|
| Browser | Secure interaction and safe presentation |
| Django middleware | Request, session, CSRF and security processing |
| Authentication | Verify user identity |
| Authorization | Enforce role and object permissions |
| Forms and validation | Validate user-provided data |
| Service layer | Enforce business and release rules |
| ORM and database | Maintain integrity and prevent invalid relationships |
| File storage | Restrict uploaded document access |
| Audit layer | Record important actions |

No single layer should be treated as sufficient protection by itself.

# 4. Authentication

## 4.1 Authentication Mechanism

Use Django's built-in authentication framework.

The application must support:

- User registration where permitted.
- Secure login.
- Logout.
- Password change.
- Password reset workflow where configured.
- Account activation and deactivation.
- Session-based authentication.

## 4.2 Password Security

- Use Django's password hashing framework.
- Never store plaintext passwords.
- Never log passwords.
- Never include passwords in audit records.
- Apply appropriate password validation.
- Use Django's supported password hashers.
- Do not create a custom password-hashing implementation.

## 4.3 Login Protection

- Validate credentials server-side.
- Display generic authentication failure messages.
- Do not disclose whether a particular account exists through login errors.
- Apply reasonable login-attempt protection.
- Avoid revealing sensitive account information.
- Record relevant authentication events without logging credentials.

## 4.4 Account Status

Inactive or disabled accounts must not be allowed to authenticate normally.

When an account is deactivated, future access must be blocked. Existing sessions must also be considered according to the account-deactivation policy.

## 4.5 Session Management

- Use Django's session framework.
- Use secure session cookie settings in production.
- Use HTTP-only session cookies.
- Configure an appropriate SameSite policy.
- Rotate session identifiers when authentication security requires it.
- Invalidate sessions on logout.
- Apply appropriate session expiry.
- Avoid exposing session identifiers in URLs or logs.

# 5. User Roles and Access Control

PortFlow uses role-based access control.

The proposed roles are:

1. Administrator
2. Freight Operator
3. Importer
4. Clearing Agent
5. Customs Inspector
6. Customs Supervisor
7. Warehouse Manager
8. Financial Officer
9. Security Officer
10. Yard Operator

A role defines a user's operational responsibilities. Django permissions and application-level checks enforce the actual access rules.

## 5.1 Administrator

May:

- Manage user accounts.
- Assign authorized roles.
- Activate or deactivate accounts.
- Manage reference data.
- Configure permitted system settings.
- View authorized system-wide reports.
- Review audit information.

Must not automatically bypass critical financial, customs or release safeguards.

## 5.2 Freight Operator

May:

- Register transport movements.
- Manage train and truck information.
- Create and process freight manifests.
- Register container arrival information.
- Record permitted freight-related information.

Must not approve customs clearance or financial settlement.

## 5.3 Importer

May:

- View their own business information.
- View their own containers and cargo.
- View permitted declaration progress.
- View their own invoices and payment status.
- Access documents they are authorized to view.
- Receive relevant notifications.

Must not access another importer's records.

## 5.4 Clearing Agent

May:

- Access authorized importer relationships.
- Prepare customs declarations.
- Submit permitted declaration information.
- Upload supporting documents.
- View permitted processing information.

Must not access unrelated importer records or approve their own restricted customs decisions.

## 5.5 Customs Inspector

May:

- Access assigned inspection records.
- Record inspection findings.
- Complete inspection checklists.
- Record examination results.
- Submit inspection outcomes.

Must not perform unauthorized financial or security approvals.

## 5.6 Customs Supervisor

May:

- Review customs decisions.
- Approve permitted restricted customs actions.
- Resolve authorized customs holds.
- Review inspection-related exceptions.
- Access relevant customs reports.

Must retain accountability for decisions and hold resolution.

## 5.7 Warehouse Manager

May:

- Manage warehouse locations.
- Allocate warehouse capacity.
- Record storage operations.
- Authorize permitted dispatches.
- Review warehouse-related records.

Must not bypass customs or financial release restrictions.

## 5.8 Financial Officer

May:

- Prepare duty assessments.
- Generate invoices.
- Record payments.
- Verify payments.
- Manage permitted financial adjustments.
- View authorized financial reports.

Must not directly modify container release status to bypass the release-verification service.

## 5.9 Security Officer

May:

- Perform security checks.
- Review eligible gate passes.
- Issue permitted gate passes.
- Record authorized gate exits.
- Record relevant security events.

Must not authorize exit when current release conditions fail.

## 5.10 Yard Operator

May:

- View permitted yard information.
- Allocate containers to valid yard slots.
- Record container movements.
- Review yard capacity and availability.

Must not modify customs, financial or gate-clearance records.

# 6. Authorization Strategy

## 6.1 Django Permissions

Use Django's permission framework for model-level and action-level permissions.

Permissions should follow meaningful actions, for example:

- view_container
- add_container
- change_container
- register_container_arrival
- allocate_yard_slot
- submit_customs_declaration
- record_inspection
- approve_customs_decision
- verify_payment
- authorize_warehouse_dispatch
- issue_gate_pass
- record_gate_exit
- view_audit_events

Actual permission names must be reconciled with the final Django model inventory.

## 6.2 Role-to-Permission Mapping

Create a controlled mapping between roles and permissions.

Avoid scattering role-name comparisons throughout views and templates.

## 6.3 Server-Side Enforcement

Every protected operation must verify authorization on the server.

Controls should be applied in:

- Views.
- Forms where relevant.
- Service functions.
- Querysets.
- Object-level access checks.

A user must not gain permission by changing a URL, form field, request parameter or browser-side value.

## 6.4 Deny by Default

If the application cannot establish that an action is authorized, it must deny the action.

Unknown roles must not inherit operational permissions.

# 7. Object-Level Access and Data Ownership

Role checks alone are not sufficient.

PortFlow must also verify that a user is permitted to access the specific business record.

## 7.1 Importer Ownership

Importers may access only records associated with their own importer account.

This includes:

- Containers.
- Cargo records.
- Customs declarations.
- Invoices.
- Payments.
- Relevant documents.
- Notifications.

## 7.2 Clearing-Agent Representation

Clearing Agents may access importer records only where a valid authorization relationship exists.

Revoked or disabled authorization must block future restricted access.

## 7.3 Departmental Access

Operational personnel should access records relevant to their assigned responsibilities.

Examples:

- Customs Inspector: permitted inspection and customs records.
- Financial Officer: permitted duty, invoice and payment records.
- Warehouse Manager: permitted warehouse records.
- Security Officer: permitted gate and security records.
- Yard Operator: permitted yard and movement records.

## 7.4 Queryset Filtering

Object access must be enforced when retrieving records, not only when displaying them.

For example, an importer dashboard must query records belonging to the authenticated importer rather than retrieving all records and hiding unrelated rows in the template.

## 7.5 Direct Object References

Changing a record ID in a URL must never allow a user to retrieve or modify another user's protected record.

# 8. Separation of Duties

Sensitive operations should be separated where practical.

Examples:

- Clearing Agent prepares a declaration; authorized customs personnel make the customs decision.
- Customs Inspector records inspection findings; a Customs Supervisor reviews restricted decisions where required.
- Financial Officer verifies payments; security personnel cannot independently mark invoices as paid.
- Release verification evaluates all applicable departments' records.
- Security Officer records exit only after current release validation.

The system should prevent unauthorized self-approval where the workflow requires independent review.

Any exceptional override must require explicit permission, a reason and an audit event.

# 9. Critical Release Security

Container release is a protected business operation.

The backend release-verification service must check current authoritative records.

It must evaluate:

1. Container identity.
2. Eligible customs declaration.
3. Authorized customs decision.
4. Applicable active customs holds.
5. Required inspection completion.
6. Unresolved inspection blockers.
7. Duty assessment and required financial obligations.
8. Verified payment status.
9. Applicable financial restrictions.
10. Required warehouse authorization.
11. Security requirements.
12. Other applicable operational restrictions.

The following safeguards are mandatory:

- ML predictions cannot authorize release.
- Frontend status values cannot authorize release.
- A previously successful verification cannot override a new hold.
- Gate-pass issuance must revalidate eligibility.
- Gate exit must revalidate current conditions.
- A used gate pass cannot authorize another exit.
- Failed verification must not partially update release records.

Critical release operations must use controlled backend services and appropriate database transactions.

# 10. CSRF, XSS and Request Security

## 10.1 Cross-Site Request Forgery

- Keep Django CSRF protection enabled.
- Include CSRF tokens in applicable POST forms.
- Do not disable CSRF middleware to resolve application errors.
- Protect state-changing requests.
- Use secure cookie configuration in production.

## 10.2 Cross-Site Scripting

- Use Django template autoescaping.
- Avoid marking untrusted content as safe.
- Validate and sanitize rich text if such functionality is introduced.
- Avoid inserting untrusted content directly into JavaScript.
- Escape user-controlled content in generated reports where applicable.

## 10.3 Request Validation

- Validate all submitted fields server-side.
- Reject unexpected values.
- Do not trust hidden form fields.
- Do not trust client-supplied user IDs or role names.
- Validate numeric and monetary inputs.
- Apply limits to text and file inputs.
- Use Django forms and model validation appropriately.

# 11. SQL Injection and Database Security

- Use Django ORM for normal database access.
- Avoid constructing SQL queries using string concatenation.
- Use parameterized queries for any necessary raw SQL.
- Validate database query inputs.
- Use database constraints for important integrity rules.
- Do not expose database credentials.
- Restrict database access to the application environment.
- Use appropriate database backups.

# 12. File Upload and Document Security

Uploaded files may contain sensitive customs, financial and customer information.

## 12.1 Upload Validation

- Enforce a maximum upload size.
- Restrict permitted file categories and extensions.
- Validate file content and detected type where practical.
- Reject executable or dangerous file types.
- Generate server-controlled storage names.
- Do not trust the original filename.
- Prevent path traversal.
- Avoid accepting arbitrary file paths from users.

## 12.2 Storage and Access

- Store private business documents outside unrestricted public access.
- Serve private documents through authorized views.
- Verify ownership and permissions before download.
- Do not expose sensitive document paths.
- Do not allow unauthorized users to browse storage directories.

## 12.3 Document Revisions

- Preserve document revision history.
- Restrict replacement and deletion.
- Audit important document operations.
- Ensure a new revision does not silently destroy required historical evidence.

# 13. Sensitive Data Protection

Sensitive information includes:

- Passwords and authentication secrets.
- Customer identity and contact information.
- Financial records.
- Customs documentation.
- Private business documents.
- Session identifiers.
- Application configuration secrets.

Requirements:

- Collect only information required by the project.
- Restrict access according to business responsibility.
- Avoid exposing sensitive values in dashboards.
- Do not log authentication credentials.
- Do not commit secrets to Git.
- Protect backups and exported reports.
- Use secure file access controls.

# 14. Environment and Secret Management

Use environment variables for sensitive configuration.

Examples:

- Django SECRET_KEY.
- Database credentials.
- Email credentials if configured.
- External service credentials if introduced.

Requirements:

- Maintain a local `.env` file.
- Keep `.env` excluded from Git.
- Provide `.env.example` containing placeholder values only.
- Never commit real credentials.
- Do not hardcode production secrets.
- Use a strong unique secret in deployment.
- Rotate exposed secrets.
- Restrict access to deployment configuration.

# 15. Django Security Configuration

The final deployment configuration should review the following settings:

| Setting | Intended production behavior |
|---|---|
| DEBUG | False |
| SECRET_KEY | Strong secret from environment |
| ALLOWED_HOSTS | Explicit trusted hostnames |
| CSRF_TRUSTED_ORIGINS | Explicit trusted origins where required |
| SESSION_COOKIE_SECURE | True under HTTPS |
| CSRF_COOKIE_SECURE | True under HTTPS |
| SESSION_COOKIE_HTTPONLY | True |
| SECURE_SSL_REDIRECT | Enabled where HTTPS deployment supports it |
| SECURE_CONTENT_TYPE_NOSNIFF | True |
| SECURE_REFERRER_POLICY | Restrictive appropriate policy |
| X_FRAME_OPTIONS | DENY unless embedding is explicitly required |
| SECURE_HSTS_SECONDS | Configured after HTTPS deployment is confirmed |

These settings must be tested in the actual deployment environment.

Do not enable HTTPS-only settings blindly in local development without configuring local HTTPS appropriately.

# 16. Error Handling and Information Disclosure

- Show ordinary users understandable error messages.
- Do not expose stack traces in production.
- Do not disclose database credentials or secret configuration.
- Do not reveal internal filesystem paths.
- Do not return sensitive model fields unnecessarily.
- Log technical details securely for authorized troubleshooting.
- Preserve transaction rollback behavior when critical operations fail.

# 17. Audit and Security Monitoring

Important security-relevant events should be recorded.

Examples:

- Successful login where appropriate.
- Failed authentication attempts.
- Account deactivation.
- Role assignment and removal.
- Permission changes.
- Unauthorized access attempts.
- Customs hold creation and resolution.
- Financial verification and adjustment.
- Release verification.
- Gate-pass issuance and revocation.
- Gate exit.
- Document access and important document modifications.
- Administrative configuration changes.

Audit records should include, where appropriate:

- Acting user.
- Action.
- Affected entity.
- Timestamp.
- Outcome.
- Reason.
- Relevant request reference.

Never record plaintext passwords, secret keys, session cookies or authentication tokens.

# 18. Database and Operational Protection

- Use database constraints for critical uniqueness and integrity requirements.
- Use transactions for multi-record financial and release operations.
- Restrict database credentials.
- Back up the database regularly.
- Test restoration procedures.
- Protect uploaded media and generated reports.
- Avoid sharing production database files through Git.
- Restrict administrative access to authorized personnel.

# 19. Testing and Security Verification

Security tests must include:

## 19.1 Authentication

- Anonymous users cannot access protected pages.
- Valid credentials authenticate successfully.
- Invalid credentials are rejected.
- Disabled users cannot authenticate normally.
- Logout invalidates the applicable session.

## 19.2 Role Authorization

- Each role can perform its permitted actions.
- Unauthorized roles are denied.
- Unknown roles are denied by default.
- Role changes affect subsequent authorization checks.

## 19.3 Object Ownership

- Importer A cannot access Importer B's records.
- Clearing Agents cannot access unrelated importer records.
- Direct URL manipulation does not bypass ownership checks.
- Unauthorized downloads are rejected.

## 19.4 Business Security

- Active holds block release.
- Unverified payments block financial clearance.
- ML predictions cannot authorize release.
- Invalid gate passes are rejected.
- Used gate passes cannot be reused.
- Security restrictions block gate exit.

## 19.5 Web Security

- CSRF protection is active.
- Untrusted template content is escaped.
- Invalid form values are rejected.
- SQL injection attempts do not bypass validation.
- Upload restrictions are enforced.
- Private documents require authorization.

## 19.6 Audit Security

- Important operations generate audit events.
- Ordinary users cannot modify protected audit history.
- Sensitive credentials are excluded from logs.

# 20. Development Security Checklist

Before implementation is considered complete:

- [ ] Custom user model and role strategy are established before the first migration.
- [ ] Django authentication is configured.
- [ ] Role-to-permission mapping is documented.
- [ ] Server-side authorization is implemented.
- [ ] Object ownership is enforced.
- [ ] Clearing-agent authorization is enforced.
- [ ] Critical operations use controlled services.
- [ ] Release safeguards are implemented.
- [ ] CSRF protection remains enabled.
- [ ] Template autoescaping is preserved.
- [ ] Upload validation and private access are implemented.
- [ ] Secrets are stored outside source control.
- [ ] Audit history is protected.
- [ ] Financial and release operations are transactional.
- [ ] Security tests cover allowed and denied operations.
- [ ] Production settings are reviewed before deployment.

# 21. Security Acceptance Criteria

The security implementation is acceptable when:

- Authentication is handled through Django's supported framework.
- Passwords are securely hashed.
- Permissions are enforced server-side.
- Object ownership is checked for every protected resource.
- Clearing-agent access is relationship-based.
- Critical duties are separated where required.
- Active holds cannot be bypassed.
- Release verification is authoritative and server-side.
- Gate exit cannot occur through an unauthorized action.
- Private documents are protected.
- Secrets are not committed to source control.
- CSRF and template protections remain active.
- Important actions are auditable.
- Automated tests cover security boundaries.

# 22. Final Security Rule

**Authentication identifies the user; authorization determines what that user may do; business services determine whether the operation is valid.**

All three must succeed before a protected PortFlow operation is accepted.

No frontend restriction, manually modified status, administrator convenience action or ML prediction may bypass critical backend security and business rules.
