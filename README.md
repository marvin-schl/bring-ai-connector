# Bring! Connector

A versatile connector service for the Bring! shopping list app that works with Claude (Desktop & Web), ChatGPT, and as a standalone REST API.

## Features

✨ **Multi-Interface Support**
- 🌐 **HTTP REST API** - For ChatGPT GPT Actions and custom integrations
- 🖥️ **MCP STDIO** - For Claude Desktop (local)
- 🔐 **Bearer Token Auth** - Simple, secure authentication
- 🐳 **Docker Ready** - Easy deployment with Docker Compose

🛒 **Full Bring! API Coverage (15 operations)**
- List Management (3 operations)
- Item Operations (8 operations)
- User & System (4 operations)

## Quick Start

### 1. Prerequisites

- Docker and Docker Compose
- Bring! account (email & password)

### 2. Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd bring-mcp

# Copy environment template
cp .env.example .env

# Edit .env with your Bring! credentials
nano .env
```

**Required settings in `.env`:**
```bash
BRING_EMAIL=your@email.com
BRING_PASSWORD=yourpassword
RUN_MODE=http
API_AUTH_TOKEN=your-secure-token-here
```

### 3. Generate Authentication Token

```bash
# Generate a secure token
python scripts/generate_token.py

# Copy the token to your .env file
```

### 4. Build and Run

```bash
# Build the Docker image
docker build -t bring-connector:latest -f docker/Dockerfile .

# Start the service
docker-compose -f docker/docker-compose.yml up -d

# Check logs
docker-compose -f docker/docker-compose.yml logs -f
```

### 5. Test the Service

```bash
# Health check
curl http://localhost:8000/health

# Get API documentation
open http://localhost:8000/docs
```

## Usage

### For ChatGPT (GPT Actions)

1. Create a new GPT in ChatGPT
2. Go to Actions → Import from URL
3. Enter: `https://yourdomain.com/openapi.json`
4. Set authentication: **Bearer Token**
5. Enter your `API_AUTH_TOKEN`

### For Claude Desktop (Local)

Edit `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "bring": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm",
        "-e", "BRING_EMAIL=your@email.com",
        "-e", "BRING_PASSWORD=yourpassword",
        "-e", "RUN_MODE=mcp",
        "bring-connector:latest"
      ]
    }
  }
}
```

### For Claude Web (Custom Connector)

> ⚠️ **Note:** Claude's custom connector expects MCP-over-HTTP with OAuth 2.0, which requires additional implementation. Currently, use Claude Desktop instead.

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BRING_EMAIL` | - | **Required** - Your Bring! email |
| `BRING_PASSWORD` | - | **Required** - Your Bring! password |
| `RUN_MODE` | `http` | Operation mode: `http`, `mcp`, or `both` |
| `API_HOST` | `0.0.0.0` | API server host |
| `API_PORT` | `8000` | API server port |
| `API_AUTH_ENABLED` | `true` | Enable/disable authentication |
| `API_AUTH_TOKEN` | - | Bearer token for authentication |
| `CORS_ORIGINS` | `*` | CORS origins (* or comma-separated) |
| `LOG_LEVEL` | `INFO` | Logging level |
| `LOG_FORMAT` | `json` | Log format: `json` or `text` |

See `.env.example` for all available options.

### Operation Modes

- **`http`**: Run as HTTP REST API server (recommended for production)
- **`mcp`**: Run as MCP STDIO server (for Claude Desktop)
- **`both`**: Run both HTTP and MCP simultaneously

## API Endpoints

### Lists
- `GET /api/v1/lists` - Get all shopping lists
- `GET /api/v1/lists/default` - Get default list
- `GET /api/v1/lists/{listUuid}/users` - Get list users

### Items
- `GET /api/v1/lists/{listUuid}/items` - Get items
- `GET /api/v1/lists/{listUuid}/items/details` - Get items with details
- `POST /api/v1/lists/{listUuid}/items` - Add/update item
- `POST /api/v1/lists/{listUuid}/items/batch` - Batch update items
- `DELETE /api/v1/lists/{listUuid}/items/{itemId}` - Remove item
- `POST /api/v1/lists/{listUuid}/items/{itemId}/recent` - Move to recent
- `DELETE /api/v1/lists/{listUuid}/items` - Delete multiple items

### User & System
- `GET /api/v1/user/settings` - Get user settings
- `GET /api/v1/user/invitations` - Get pending invitations
- `GET /api/v1/translations?locale={locale}` - Get translations
- `GET /api/v1/catalog?locale={locale}` - Get item catalog

### Health & Info
- `GET /health` - Health check
- `GET /api/v1/info` - Service information

Full API documentation available at: `http://localhost:8000/docs`

## Development

### Project Structure

```
bring-connector/
├── src/
│   ├── core/              # Core configuration and models
│   ├── services/          # Business logic
│   ├── interfaces/
│   │   ├── http/          # FastAPI REST API
│   │   └── mcp/           # MCP STDIO server
│   └── utils/             # Utilities
├── docker/                # Docker configuration
├── scripts/               # Utility scripts
└── tests/                 # Tests
```

### Running Locally (without Docker)

```bash
# Install dependencies
pip install -r requirements.txt

# Copy and configure .env
cp .env.example .env

# Run the service
python -m src.main
```

### Running Tests

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
pytest
```

## Deployment

### With Reverse Proxy

If you're using a reverse proxy (nginx, Traefik, etc.):

1. Configure your reverse proxy to point to port 8000
2. Ensure `API_HOST=0.0.0.0` in `.env`
3. Set appropriate CORS settings if needed

Example nginx config:
```nginx
location / {
    proxy_pass http://localhost:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

### Security Considerations

- ✅ Always use HTTPS in production
- ✅ Generate strong authentication tokens
- ✅ Restrict CORS origins in production
- ✅ Keep your `.env` file secure
- ✅ Regularly update dependencies

## Troubleshooting

### Service won't start

**Check logs:**
```bash
docker-compose logs bring-connector
```

**Common issues:**
- Missing required environment variables (BRING_EMAIL, BRING_PASSWORD)
- Invalid Bring! credentials
- Port 8000 already in use

### Authentication failures

- Ensure `API_AUTH_TOKEN` is set correctly
- Token must match exactly (case-sensitive)
- Include `Authorization: Bearer <token>` header

### CORS errors

- Set `CORS_ORIGINS` to your domain: `CORS_ORIGINS=https://yourdomain.com`
- For development: `CORS_ORIGINS=*`

## Technology Stack

- **Python 3.11+** - Modern async support
- **FastAPI** - High-performance web framework with auto-generated OpenAPI
- **Pydantic** - Data validation and settings management
- **bring-api** - Unofficial Bring! API client
- **MCP** - Model Context Protocol for Claude integration

## License

[Your License Here]

## Disclaimer

This is an **unofficial** implementation using the Bring! API. The Bring! API may change or be blocked at any time, potentially rendering this service non-functional without warning.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing issues for solutions

---

**Made with ❤️ for the Bring! community**
