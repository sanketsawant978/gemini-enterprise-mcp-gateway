"""
server.py
The primary entry point for the FastAPI application.
Acts as a secure, OAuth-protected gateway that translates Gemini Enterprise requests 
into the StreamableHTTP protocol expected by FastMCP.
"""

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Import configurations and tools
from config import config
from mcp_tools import mcp

# 1. Initialize FastMCP app FIRST
mcp_asgi_app = mcp.http_app(path="/", transport="streamable-http")

# 2. Initialize FastAPI
app = FastAPI(
    title="Gemini Enterprise Custom MCP Gateway",
    description="A secure bridge between Gemini Enterprise and internal MCP tools.",
    lifespan=mcp_asgi_app.lifespan
)

# 3. Explicit CORS Middleware using config
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "mcp-protocol-version", "mcp-session-id"],
    expose_headers=["mcp-protocol-version", "mcp-session-id"],
)

@app.middleware("http")
async def verify_oauth_token(request: Request, call_next):
    """
    Security Middleware: Validates the OAuth 2.0 Access Token.
    Ensures the token is valid AND intended for this specific application.
    """
    if request.url.path.startswith("/mcp"):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=401, 
                content={"detail": "Missing or invalid Authorization header"}
            )
        
        token = auth_header.split(" ")[1]
        
        async with httpx.AsyncClient() as client:
            try:
                # Use the dynamic URL from config
                response = await client.get(
                    f"{config.TOKENINFO_URL}?access_token={token}"
                )
                
                if response.status_code != 200:
                    return JSONResponse(
                        status_code=401, 
                        content={"detail": "Invalid or expired access token"}
                    )
                
                # CRITICAL SECURITY FIX: Verify the Audience (Confused Deputy Prevention)
                token_data = response.json()
                if token_data.get("aud") != config.CLIENT_ID:
                    return JSONResponse(
                        status_code=403, 
                        content={"detail": "Token audience mismatch. Unauthorized application."}
                    )
                    
            except httpx.RequestError:
                return JSONResponse(
                    status_code=500, 
                    content={"detail": "Authentication service unavailable"}
                )
            
    return await call_next(request)

@app.get("/health")
def health_check():
    """Unauthenticated endpoint required for Cloud Run container health verification."""
    return {"status": "healthy", "service": "mcp-gateway"}

# 4. Mount the FastMCP application
app.mount("/mcp", mcp_asgi_app)

if __name__ == "__main__":
    # Uvicorn natively reads the config.PORT (which safely defaults to 8080 or the Cloud Run $PORT)
    # We also enable proxy_headers natively here so Uvicorn trusts the Google Load Balancer.
    uvicorn.run(
        "server:app", 
        host="0.0.0.0", 
        port=config.PORT,
        proxy_headers=True,
        forwarded_allow_ips="*"
    )