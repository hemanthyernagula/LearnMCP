# Hands-on MCP Server, Client and Enterprise Authorization Simulator

This project teaches Model Context Protocol (MCP) with a real, separate MCP
server and client communicating over **Streamable HTTP**. It uses SQLite for
local customer data and demonstrates server-side authentication and
authorization.

It is an educational simulator, not a production Salesforce integration.

## What this project demonstrates

1. An MCP server exposes tools.
2. An MCP client discovers those tools.
3. The client invokes tools through `ClientSession`.
4. The server executes the requested Python function.
5. Bearer authentication establishes an identity.
6. Server-side authorization decides whether that identity may execute a tool.
7. FastAPI exposes the same operations as REST routes for comparison.

The project does **not** use LangChain, LangGraph, OpenAI, an LLM, or mocked MCP
communication.

## SDK version choice

The current official MCP Python SDK documentation describes v2, where
`FastMCP` was renamed to `MCPServer`. This project must use `FastMCP`, so it
pins `mcp==1.26.0`, the current v1 release that supports:

- `mcp.server.fastmcp.FastMCP`
- `mcp.ClientSession`
- Streamable HTTP
- SDK-supported Bearer authentication middleware

The v1 API is not a deprecated transport. The server uses the supported
`streamable-http` transport, not SSE or stdio. For a new v2 project, follow the
official v2 migration guide and use `MCPServer` instead.

Official references:

- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Python SDK v2 migration guide](https://py.sdk.modelcontextprotocol.io/v2/migration/)
- [MCP specification](https://modelcontextprotocol.io/specification/latest)

## Project structure

```text
mcp_enterprise_demo/
  database/
    db.py                SQLite repository
    seed.py              Five fictional customers
  server/
    auth.py              Demo token verifier and authenticated identity
    permissions.py       Server-owned permission policy
    tools.py             FastMCP tool definitions and authorization checks
    mcp_server.py        Streamable HTTP server entry point
  client/
    mcp_client.py        Official ClientSession client and CLI
  fastapi_demo/
    api.py               REST comparison with equivalent authorization
tests/
  test_authentication.py
  test_permissions.py
  test_tools.py
README.md
requirements.txt
pytest.ini
```

## Users and permissions

| User | customer:read | customer:update |
|---|---:|---:|
| Alice | Yes | Yes |
| Bob | Yes | No |
| Charlie | No | No |

The demo credentials are:

| User | Test Bearer token |
|---|---|
| Alice | `alice-token` |
| Bob | `bob-token` |
| Charlie | `charlie-token` |

These are test-only strings. They are not production secrets.

## Architecture

```mermaid
flowchart LR
    User["User / CLI host"] --> Client["Python MCP client\nClientSession"]
    Client -->|"Streamable HTTP\nAuthorization: Bearer token"| HTTP["MCP HTTP endpoint\n/mcp"]
    HTTP --> Auth["SDK Bearer authentication\nTokenVerifier"]
    Auth --> Identity["Server-owned identity\nalice / bob / charlie"]
    Identity --> Tool["FastMCP tool\nget_customer or update_customer"]
    Tool --> Authz["Server permission check\ncustomer:read or customer:update"]
    Authz --> DB["SQLite\ncustomers table"]

    Client -. "tools/list" .-> HTTP
    Client -. "tools/call" .-> HTTP

    REST["Separate FastAPI app"] --> RESTAuth["Equivalent authentication\nand authorization"]
    RESTAuth --> DB
```

The server owns all business authorization. The client only selects a test
credential and displays the server's result.

## Setup

Python 3.11 or newer is required.

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run the MCP server

```powershell
python -m mcp_enterprise_demo.server.mcp_server
```

The server listens on:

```text
http://127.0.0.1:8000/mcp
```

The database is initialized automatically at:

```text
mcp_enterprise_demo/database/customers.db
```

It creates the `customers` table and inserts five fictional records when needed.

## Run the interactive MCP client

In another terminal:

```powershell
python -m mcp_enterprise_demo.client.mcp_client
```

The menu allows:

1. Scenario A: Alice reads and updates.
2. Scenario B: Bob reads and is denied an update.
3. Scenario C: Charlie is denied a read.
4. Scenario D: unauthenticated connection is rejected.
5. A custom user/tool call.

You can also run a scenario without the menu:

```powershell
python -m mcp_enterprise_demo.client.mcp_client --scenario A
python -m mcp_enterprise_demo.client.mcp_client --scenario B
python -m mcp_enterprise_demo.client.mcp_client --scenario C
python -m mcp_enterprise_demo.client.mcp_client --scenario D
```

## Sequence diagram

```mermaid
sequenceDiagram
    actor User
    participant Host as MCP host / CLI
    participant Client as MCP ClientSession
    participant HTTP as Streamable HTTP endpoint
    participant Auth as Bearer authentication
    participant Tool as FastMCP tool
    participant Policy as Permission policy
    participant DB as SQLite

    User->>Host: Select Alice / Bob / Charlie
    Host->>Client: Create HTTP client with Bearer token
    Client->>HTTP: initialize MCP session
    HTTP->>Auth: Validate Bearer token
    Auth-->>HTTP: Authenticated identity
    HTTP-->>Client: InitializeResult

    Client->>HTTP: tools/list
    HTTP->>Tool: List registered tools
    Tool-->>HTTP: Names, descriptions, input schemas
    HTTP-->>Client: ListToolsResult
    Client-->>Host: Display discovered tools

    User->>Host: Request get_customer or update_customer
    Host->>Client: call_tool(name, arguments)
    Client->>HTTP: tools/call JSON-RPC message
    HTTP->>Auth: Authenticate request
    Auth-->>HTTP: Identity
    HTTP->>Tool: Execute registered Python function
    Tool->>Policy: require_permission(identity, permission)
    alt Permission allowed
        Policy-->>Tool: Allow
        Tool->>DB: SELECT or UPDATE
        DB-->>Tool: Customer record
        Tool-->>HTTP: Structured tool result
    else Permission denied
        Policy-->>Tool: AuthorizationError
        Tool-->>HTTP: Tool error
    end
    HTTP-->>Client: CallToolResult
    Client-->>Host: Success or rejection reason
```

## Core concepts

### What is an MCP host?

An MCP host is the application that coordinates the user's interaction and owns
MCP clients. A desktop AI application or IDE can be a host. In this project, the
interactive CLI is a simple host-like shell and `mcp_client.py` contains the MCP
client.

The host does not make the business authorization decision. It asks the server
to execute a tool and displays the server's result.

### What is an MCP client?

An MCP client speaks the MCP protocol. It establishes a session, initializes
the protocol, discovers tools, and invokes tools.

This project uses the official `mcp.ClientSession`:

```python
async with streamable_http_client(url, http_client=http_client) as streams:
    read_stream, write_stream, _ = streams
    async with ClientSession(read_stream, write_stream) as session:
        await session.initialize()
```

`mcp_client.py` uses `session.list_tools()` and `session.call_tool(...)`.

### What is an MCP server?

An MCP server exposes capabilities such as tools, resources, and prompts.
This project uses `FastMCP` to expose:

- `get_customer`
- `update_customer`

The server is not the database. It is a protocol adapter and authorization
boundary around the database operations.

### What happens when the client connects?

The client creates an `httpx.AsyncClient` with a Bearer token, creates a
Streamable HTTP transport, and creates a `ClientSession`. `initialize()` sends
an MCP initialize request.

The SDK's server authentication middleware validates the token before the MCP
request reaches the server's protocol handler. A valid token is converted into
an authenticated identity in request context.

### How does tool discovery work?

The client calls:

```python
response = await session.list_tools()
```

This sends an MCP `tools/list` request. FastMCP returns each registered tool's:

- Name
- Description
- Input JSON schema

The client prints this information. Discovery does not grant permission.

### How does a tool invocation travel from client to server?

The client calls:

```python
await session.call_tool("get_customer", {"customer_id": 1})
```

The request travels over Streamable HTTP as an MCP JSON-RPC message. The server:

1. Authenticates the Bearer token.
2. Routes `tools/call` to the registered Python function.
3. Validates the input against the generated Pydantic schema.
4. Reads the authenticated identity.
5. Checks the required permission.
6. Executes SQLite logic only if authorization succeeds.
7. Returns a structured MCP `CallToolResult`.

### Where does authorization happen?

Authorization happens on the server, immediately before database execution.

In `server/tools.py`, `get_customer` requires `customer:read` and
`update_customer` requires `customer:update`. `permissions.py` contains the
server-owned identity-to-permission policy.

The client has no permission map and cannot make a tool authorized by changing
an argument.

### How does the server know Alice or Bob?

The client sends a Bearer token. `DemoTokenVerifier` maps the test token to a
server-owned identity:

- `alice-token` -> `alice`
- `bob-token` -> `bob`
- `charlie-token` -> `charlie`

The SDK authentication middleware places the resulting access token in the
request context. `get_authenticated_identity()` reads that context. The server
then derives permissions from `PERMISSIONS_BY_IDENTITY`.

The client does not send a role or permission argument.

### Why can Bob discover update_customer but cannot execute it?

Tool discovery and authorization are separate:

- Discovery answers: "Which tools exist?"
- Authorization answers: "May this identity execute this tool?"

The server publishes `update_customer` to every authenticated client, but
`require_permission("bob", "customer:update")` rejects Bob immediately before
database access.

### What happens when a user lacks permission?

The server raises `AuthorizationError`, which the tool converts to a clear MCP
tool error:

```text
AUTHORIZATION_DENIED: identity=bob required_permission=customer:update
```

The client receives `CallToolResult.isError == True` and displays the rejection.
The database operation is never performed.

## Authentication versus authorization

### Authentication

Authentication answers: "Who are you?"

The SDK Bearer authentication middleware validates the token. The demo token
verifier maps a valid test token to an identity.

### Authorization

Authorization answers: "What are you allowed to do?"

The server checks the authenticated identity against
`PERMISSIONS_BY_IDENTITY`, then executes the requested operation only if the
permission exists.

Authentication and authorization are intentionally separate. A valid token
does not automatically grant every tool.

## Demo limitations

The local authentication mechanism is for learning only:

- Test tokens are fixed strings.
- Tokens have no expiration or revocation.
- No OAuth authorization server is used.
- HTTP is local and unencrypted.
- No key rotation, account lockout, MFA, or audit system exists.

It is **not production-ready**.

## Sample output

The output below was produced with the real server and real ClientSession over
Streamable HTTP.

### Scenario A: Alice

```text
=== Scenario A ===
Authenticated identity: Alice
Discovered tools:
- get_customer
- update_customer

Requested tool: get_customer
Authorization decision: ALLOWED by server
Tool execution result:
{
  "customer_id": 1,
  "name": "Avery Stone",
  "email": "avery.stone@example.test",
  "company": "Northwind Retail"
}

Requested tool: update_customer
Authorization decision: ALLOWED by server
Tool execution result:
{
  "updated": true,
  "customer": {
    "customer_id": 1,
    "name": "Avery Stone (Alice updated)",
    "email": "avery.updated@example.test",
    "company": "Northwind Retail"
  }
}
```

### Scenario B: Bob

```text
=== Scenario B ===
Authenticated identity: Bob
Discovered tools:
- get_customer
- update_customer

Requested tool: get_customer
Authorization decision: ALLOWED by server

Requested tool: update_customer
Authorization decision: DENIED or rejected by server
Rejection reason:
Error executing tool update_customer:
AUTHORIZATION_DENIED: identity=bob required_permission=customer:update
```

### Scenario C: Charlie

```text
=== Scenario C ===
Authenticated identity: Charlie
Discovered tools:
- get_customer
- update_customer

Requested tool: get_customer
Authorization decision: DENIED or rejected by server
Rejection reason:
Error executing tool get_customer:
AUTHORIZATION_DENIED: identity=charlie required_permission=customer:read
```

### Scenario D: unauthenticated

```text
=== Scenario D ===
Authenticated identity: none
Requested operation: initialize MCP connection
Authentication decision: REJECTED
Rejection reason: unhandled errors in a TaskGroup (1 sub-exception)
```

The SDK wraps the HTTP 401 in an exception group. The important result is that
the MCP session never initializes.

## FastAPI comparison

Run the separate REST app:

```powershell
uvicorn mcp_enterprise_demo.fastapi_demo.api:app --host 127.0.0.1 --port 8080
```

OpenAPI documentation is available at:

```text
http://127.0.0.1:8080/docs
```

Example REST call:

```powershell
curl.exe -H "Authorization: Bearer bob-token" `
  http://127.0.0.1:8080/customers/2
```

Example denied update:

```powershell
curl.exe -X PUT `
  -H "Authorization: Bearer bob-token" `
  -H "Content-Type: application/json" `
  -d '{"name":"Denied","email":"denied@example.test"}' `
  http://127.0.0.1:8080/customers/2
```

### MCP tool versus FastAPI route

| MCP | FastAPI REST |
|---|---|
| Tool name: `get_customer` | Route: `GET /customers/{customer_id}` |
| Client calls `session.call_tool(...)` | Client sends an HTTP GET |
| Tool discovery with `tools/list` | Route documentation with OpenAPI |
| Input schema in MCP tool definition | Request parameter schema in OpenAPI |
| MCP JSON-RPC messages over Streamable HTTP | HTTP request and JSON response |
| Tool result has content and structured content | HTTP status plus JSON body |
| AI application selects a tool by name | AI application selects an HTTP operation |

MCP is not a replacement for FastAPI. It is a protocol layer for exposing
capabilities to MCP hosts and AI applications.

### How an AI application interacts

With MCP, the AI application obtains tool definitions through discovery and
chooses a tool. The MCP client sends `tools/call`.

With REST, the AI application obtains route descriptions from OpenAPI or an
external API specification, constructs an HTTP request, and interprets the
HTTP status and response body.

### Reusing an existing FastAPI backend

An existing FastAPI service can remain the backend. A new MCP server can call
that service over HTTP, or share the same repository/service classes. The MCP
server should still perform MCP authentication and authorization before calling
the backend.

Do not expose the FastAPI service's database credentials or secrets to the MCP
client.

## Testing

Run:

```powershell
python -m pytest -q
```

The integration tests start a real FastMCP server process and use the real
`ClientSession` and Streamable HTTP transport. They do not call external APIs.

Tests cover:

- Alice retrieval
- Alice update
- Bob retrieval
- Bob denied update
- Charlie denied retrieval
- Unauthenticated access rejection
- Invalid customer ID
- Invalid input data
- Server-owned permission policy
- Demo token mapping

Current result:

```text
13 passed
```

## How this would connect to a real Salesforce API

This project deliberately does not implement Salesforce integration.

A real architecture would be:

```text
MCP client
  -> MCP server
  -> authenticated enterprise identity
  -> authorization policy
  -> Salesforce API adapter
  -> Salesforce OAuth/API
```

The MCP tool would call a Salesforce adapter that:

1. Obtains a Salesforce access token for the authenticated user or a controlled
   service identity.
2. Applies least-privilege Salesforce scopes.
3. Uses a Salesforce API endpoint such as REST or Bulk API.
4. Maps Salesforce errors to clear MCP tool errors.
5. Does not expose Salesforce credentials to the client.

The current server-owned permission map would be replaced by enterprise
policy, such as RBAC or ABAC, backed by an identity provider.

## Securing this architecture in an enterprise

For production:

- Use OAuth 2.1/OIDC with a trusted identity provider.
- Validate issuer, audience, signature, expiry, and token type.
- Use PKCE for public clients.
- Use HTTPS and TLS certificates.
- Prefer short-lived access tokens and secure refresh-token handling.
- Apply least-privilege scopes and server-side authorization.
- Use centralized RBAC/ABAC policy and tenant isolation.
- Use workload identity or a secrets manager for backend credentials.
- Use mTLS or a private network for sensitive service-to-service access.
- Add structured audit logs without logging tokens or secrets.
- Add rate limiting, replay protection, and request size limits.
- Apply per-user Salesforce permissions rather than a shared super-user account.
- Use a resource server URL and protected-resource metadata as appropriate.

The demo token verifier is intentionally not a production authentication
system.
