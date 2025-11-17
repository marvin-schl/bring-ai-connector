#!/usr/bin/env python3
"""
Generate secure tokens for Bring! Connector authentication.
"""
import secrets
import sys


def generate_bearer_token(length: int = 32) -> str:
    """Generate a secure Bearer token"""
    return secrets.token_urlsafe(length)


def generate_oauth_credentials() -> dict:
    """Generate OAuth 2.0 credentials"""
    return {
        "client_id": "bring-connector-client",
        "client_secret": secrets.token_urlsafe(32),
    }


def main():
    print("=" * 70)
    print("Bring! Connector - Authentication Credentials Generator")
    print("=" * 70)
    print()

    # Generate Bearer token for REST API
    bearer_token = generate_bearer_token()
    print("📝 Bearer Token (for ChatGPT / REST API):")
    print("-" * 70)
    print(f"   {bearer_token}")
    print()

    # Generate OAuth credentials for Claude
    oauth_creds = generate_oauth_credentials()
    print("🔐 OAuth 2.0 Credentials (for Claude Custom Connector):")
    print("-" * 70)
    print(f"   Client ID:     {oauth_creds['client_id']}")
    print(f"   Client Secret: {oauth_creds['client_secret']}")
    print()

    # Environment variables
    print("📋 Add to your .env file:")
    print("-" * 70)
    print(f"API_AUTH_TOKEN={bearer_token}")
    print(f"OAUTH_CLIENT_ID={oauth_creds['client_id']}")
    print(f"OAUTH_CLIENT_SECRET={oauth_creds['client_secret']}")
    print()

    # Claude connector setup
    print("🌐 When adding connector in Claude:")
    print("-" * 70)
    print(f"   Remote MCP server URL: https://yourdomain.com/mcp")
    print(f"   OAuth Client ID:       {oauth_creds['client_id']}")
    print(f"   OAuth Client Secret:   {oauth_creds['client_secret']}")
    print()
    print("=" * 70)


if __name__ == "__main__":
    main()
