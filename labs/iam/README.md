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

## Extension: retrieval safety and evaluation (Dec. 31)

A retrieval-augmented generation (RAG) service gathers supporting context before sending a question to a generator. This **retrieval-only** lab pairs yesterday's access policy with a lexical baseline on tiny, fictional documents. No actual language model, vector database, embeddings, real user data or external API is involved. It does not secure a production application.

Run the same unittest command above. `retrieval.py` scores unique query-word overlap and returns up to `top_k` evidence items with stable source IDs. A missing result means abstain, not invent an answer. Access checks precede ranking and exclude unauthorized content, IDs and scores. In a real data store, apply trusted tenant filters at query time, restrict input and document sizes, scan for prompt injection, and check citation/answer correctness. Even authorized document text is untrusted instructions.

The toy evaluation compares source IDs with a manually labeled relevant set using recall@k. For two relevant sources, retrieving both gives 1.0; retrieving one gives 0.5. A separate no-evidence test checks abstention; recall is undefined with no relevant sources. This measures retrieval coverage, not answer accuracy.

### 20-minute independent practice

1. Add one fictional same-tenant document that shares no query words. Predict which results stay unchanged.
2. Write a test for a query returning one authorized source and a denial for the other tenant. Run it and check all results have the correct source IDs.
3. Compare recall at 1 and 2 with the existing fixtures. Explain why higher recall can increase context size, and why ranking before tenant filtering is risky.

Interview prompt: How do you prevent cross-tenant leakage in a RAG system, and how would you test recall and abstention before deploying? Start with a sketch of authentication, scoped retrieval, evidence ranking and generation. Explain what the lab does not yet cover (token validation, vector database ACLs, generation and citation verification).

Access Granted video: "RAG without hallucinations? Start with safe retrieval." Teach the synthetic case where the most relevant document is from the wrong tenant. Show why the correct response excludes that document and how recall changes with k. Describe the AI-assisted practice accurately.
