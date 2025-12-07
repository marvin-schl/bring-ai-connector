# Quick Start Guide

## 🚀 Get Up and Running in 5 Minutes

### Step 1: Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit the file with your details
nano .env  # or use your preferred editor
```

**Required changes in `.env`:**
```bash
BRING_EMAIL=your-actual-email@example.com
BRING_PASSWORD=your-actual-password
API_AUTH_TOKEN=your-secure-token-123456
```

### Step 2: Generate Secure Token

```bash
python scripts/generate_token.py
```

Copy the generated token to your `.env` file as `API_AUTH_TOKEN`.

### Step 3: Build Docker Image

```bash
docker build -t bring-connector:latest -f docker/Dockerfile .
```

### Step 4: Start the Service

```bash
docker-compose -f docker/docker-compose.yml up -d
```

### Step 5: Test It

```bash
# Check health
curl http://localhost:8000/health

# View API docs
open http://localhost:8000/docs  # macOS
# or
xdg-open http://localhost:8000/docs  # Linux
# or visit http://localhost:8000/docs in your browser
```

## 🧪 Test with curl

```bash
# Set your token
TOKEN="your-api-token-here"

# Get all lists
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/lists

# Get items from a list
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/lists/{LIST_UUID}/items
```

## 🔧 Troubleshooting

### Can't connect to Bring!
- Verify your email/password in `.env`
- Check logs: `docker-compose logs bring-connector`

### CORS errors
- Fixed! Just use `CORS_ORIGINS=*` in your `.env`
- For production: `CORS_ORIGINS=https://yourdomain.com`

### Authentication errors
- Ensure `API_AUTH_TOKEN` is set
- Token must match exactly (case-sensitive)
- Include `Authorization: Bearer <token>` header

## 📝 Next Steps

### For ChatGPT:
1. Go to ChatGPT → Create GPT → Actions
2. Import OpenAPI: `https://yourdomain.com/openapi.json`
3. Set auth: Bearer Token
4. Enter your `API_AUTH_TOKEN`

### For Claude Desktop:
1. Edit `~/.config/claude/claude_desktop_config.json`
2. Add the MCP server config (see README.md)
3. Restart Claude Desktop

## 🎉 You're Done!

Your Bring! Connector is now running and ready to use!

For more details, see [README.md](README.md).
