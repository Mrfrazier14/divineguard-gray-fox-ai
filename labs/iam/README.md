# IAM exercise: role-based access and tenant boundaries

This AI-assisted educational lab is a local, original simulation for Aaron's software engineering and AI engineering practice. It is **not integrated with Gray Fox AI's server**, is not a complete identity system, and does not represent past employment or production deployment. No external calls, customer data, secrets, or paid services are used.

## Run from the repository root

With Python 3.11 or newer:

```sh
python -m unittest discover -s labs/iam -v
```

The mock resource is a draft belonging to a tenant. A viewer can read, an editor can read or edit, and an admin can also manage members. Even an admin cannot operate on another tenant's resources.

## Design decisions

- Authentication answers *who is calling*. Authorization answers *what they may do*. This policy assumes trusted server-side identity and resource resolution; it does not validate tokens.
- Reject anonymous and missing-identity principals, cross-tenant access, and unknown roles/actions by default.
- Scope roles to the tenant. A real application must load roles from verified identity claims or a trusted membership store rather than from a client JSON body, and look up the resource's tenant server-side.
- The policy is a pure function. Unit tests exercise both allow and deny paths with synthetic IDs. Enforcement at every real API endpoint and data query, audit logs, token validation, revocation, and concurrency controls remain future work. This is not a security certification.

## 20-minute independent practice

1. Before looking at the implementation, draw a role/action matrix.
2. Add a new `publish_draft` permission that only editors and admins may use. First write tests that fail for publishers in the wrong tenant and viewers in the correct tenant.
3. Run the tests, implement the change, and rerun them. Explain why the cross-tenant check happens before role checks.

Interview prompt: What can go wrong if an API trusts a user-supplied tenant ID or role? Explain how you would test the endpoint and its data access layer.

Access Granted video idea: "Authentication vs. Authorization: why an admin still can't read another company's data." Demonstrate a passing allow test and a cross-tenant deny test with fake data. Describe the lab honestly as AI-assisted and explain your own changes.
