![Python](https://img.shields.io/badge/python-3.11-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)
![Google Cloud Run](https://img.shields.io/badge/Google_Cloud_Run-Deployed-4285F4.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

# Gemini Enterprise BYOMCP: Bring Your Own MCP Gateway on Cloud Run

*📖 **Read the full architectural breakdown and tutorial on [Medium](#)*** *(Link to be updated after publication)*

This repository provides a production-ready template for configuring a **Bring Your Own MCP (BYOMCP) Server** for **Gemini Enterprise**. 

Designed to be deployed on **Google Cloud Run**, this custom Custom Model Context Protocol (MCP) gateway solves the transport protocol mismatch between enterprise AI platforms and standard remote MCP servers, acting as a secure, authenticated bridge to your internal APIs, databases, and third-party SaaS platforms.

## 🏗️ The Architectural Challenge & Solution

While many off-the-shelf MCP servers use the older Server-Sent Events (SSE) transport protocol, **Gemini Enterprise strictly requires the `StreamableHTTP` protocol** for enhanced enterprise security and connection state management. 

This microservice acts as your BYOMCP universal adapter:
1. It accepts `StreamableHTTP` connections directly from Gemini Enterprise.
2. It strictly validates Google OAuth 2.0 Access Tokens (including Confused Deputy `aud` claim checks).
3. It routes the requests to isolated Python functions (`mcp_tools.py`) where you can implement standard REST calls to your backend systems or SaaS tools (e.g., Miro, Jira, Salesforce).

### Authentication & Data Flow
```mermaid
sequenceDiagram
    autonumber
    participant Gemini as Gemini Enterprise
    participant Gateway as BYOMCP Gateway (Cloud Run)
    participant SaaS as Internal Systems / APIs

    Gemini->>Gateway: Request via StreamableHTTP + OAuth Bearer Token
    Note over Gateway: Custom Middleware: Verifies Token & Audience (aud) claim
    Gateway->>SaaS: Standard REST/GraphQL Query
    SaaS-->>Gateway: JSON Response
    Gateway-->>Gemini: Formatted StreamableHTTP Response

```

## 💡 Enterprise Use Cases

By separating the security middleware from the business logic, AI engineering teams can easily implement high-value tools:

* **SecOps & Governance:** Intercept and strip PII before data reaches the LLM, and log all tool invocations to an audit database.
* **FinOps:** Connect internal cloud billing APIs to allow natural language queries regarding infrastructure costs.
* **Legacy Integrations:** Wrap bespoke, on-premise SQL databases in this modern REST/MCP gateway.

## 📂 Repository Structure

The project uses a clean, flat directory structure optimized for readability and rapid deployment.

```text
.
├── config.py           # Centralized environment variable parsing
├── mcp_tools.py        # Business logic: Define your AI tools here
├── server.py           # Infrastructure: FastAPI, FastMCP, & Security Middleware
├── Dockerfile          # Enterprise-hardened container definition (non-root user)
├── requirements.txt    # Pinned Python dependencies
├── .env.example        # Environment variable template
├── .gitignore          # Standard Git exclusions
├── .dockerignore       # Prevents secret leakage in container builds
└── LICENSE             # MIT License

```

## 🚀 Deployment Guide

### 1. Prerequisites

* A Google Cloud Project with Cloud Run enabled.
* A Google OAuth 2.0 Client ID (Web Application type).
* The Google Cloud CLI (`gcloud`) installed locally.

### 2. Local Setup & Testing

Clone the repository and set up your environment:

```bash
git clone [https://github.com/](https://github.com/)<YOUR-GITHUB-HANDLE>/gemini-byomcp-cloudrun-gateway.git
cd gemini-byomcp-cloudrun-gateway

# Set up local environment variables
cp .env.example .env

```

*(Ensure you add your specific `GOOGLE_CLIENT_ID` to the `.env` file).*

Install dependencies and run the server locally:

```bash
pip install -r requirements.txt
python server.py

```

### 3. Deploy to Google Cloud Run

Deploy the service directly using the `gcloud` CLI. The provided Dockerfile handles the containerization automatically.

```bash
gcloud run deploy gemini-byomcp-gateway \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_CLIENT_ID="your-client-id.apps.googleusercontent.com"

```

*(Note: `--allow-unauthenticated` is required at the Cloud Run IAM level so Gemini can reach the endpoint; our custom Python middleware handles the strict OAuth verification).*

## ⚙️ Connecting to Gemini Enterprise

Once deployed, link the server to your Google Workspace environment.

1. Navigate to the **Gemini Enterprise** admin console.
2. Go to **Data stores** > **+ Create data store** > **Custom MCP Server (Preview)**.
3. Use the following configuration:
* **MCP Server URL:** `https://<YOUR-CLOUD-RUN-URL>.run.app/mcp/` *(⚠️ CRITICAL: The trailing slash is required to prevent 307 redirects)*
* **Authorization URL:** `https://accounts.google.com/o/oauth2/v2/auth`
* **Authorization URL Parameters:** `&access_type=offline&prompt=consent`
* **Token URL:** `https://oauth2.googleapis.com/token`
* **Client ID & Secret:** From your Google Cloud Credentials.
* **Scopes:** `openid email profile`


4. Click **Login**, authenticate, and then click **Reload custom actions** to fetch your tools.

## 🛡️ Security Features

This repository implements several high-level security patterns suitable for enterprise AI architectures:

* **Token Audience Validation:** Prevents token spoofing by verifying the `aud` claim matches your specific Client ID.
* **Non-Root Container:** The Dockerfile executes as a limited-privilege user (`mcpuser`).
* **Lifespan Management:** Correctly maps FastMCP's background task groups to FastAPI's ASGI lifespan to prevent memory leaks and dropped streams.

## 🛠️ Adding Custom Tools

To extend the AI's capabilities, simply add new decorated functions to `mcp_tools.py`. FastMCP automatically translates your Python docstrings and type hints into strict JSON schemas for the LLM.

```python
@mcp.tool
def trigger_system_scan(target_ip: str) -> str:
    """
    Initiates a security scan on the specified IP address.
    
    Args:
        target_ip (str): The IPv4 address to scan.
    """
    # Your custom API logic here
    return f"Scan initiated for {target_ip}."

```

## 📚 References

* [Google Cloud: Set up a Custom MCP Server (BYOMCP)](https://docs.cloud.google.com/gemini/enterprise/docs/connectors/custom-mcp-server/set-up-custom-mcp-server)
* [Model Context Protocol Specification](https://modelcontextprotocol.io/)

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.