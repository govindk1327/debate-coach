# Debate Coach MCP Server for Puch AI Hackathon

This project is a custom AI tool built on top of the [TurboML-Inc/mcp-starter](https://github.com/TurboML-Inc/mcp-starter) framework. It implements a **Debate Coach** tool designed to generate balanced debate points for user-provided topics, powered by OpenAI GPT-4o-mini.

---

## About MCP Starter

The [mcp-starter](https://github.com/TurboML-Inc/mcp-starter) is a starter project for building AI tools that integrate with Puch AI’s MCP (Modular Chat Protocol) infrastructure. It provides authentication, async streaming, and tool registration scaffolding.

Our project extends this base with a new debate coach tool suited for the hackathon challenge.

---

## Features

- **Bearer Token Authentication:** Secures the MCP server endpoints.
- **Debate Coach Tool:** Accepts topics formatted as `"SideA vs SideB"` and returns 5 pro points for each side using OpenAI GPT.
- **Validate Tool:** Returns user’s phone number formatted as required by Puch.
- **Async FastMCP Server:** Runs on `0.0.0.0:8086` with streaming HTTP transport.

---

## Setup Instructions

### Step 1: Install Dependencies

First, make sure you have Python 3.11 or higher installed. Then:

```bash
# Create virtual environment
uv venv

# Install all required packages
uv sync

# Activate the environment
source .venv/bin/activate
```

### Step 2: Set Up Environment Variables

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env
```

Then edit `.env` and add your details:

```env
AUTH_TOKEN=your_secret_token_here
MY_NUMBER=919876543210
OPENAI_API_KEY=your_openai_api_key
```

**Important Notes:**
- `AUTH_TOKEN`: This is your secret token for authentication. Keep it safe!
- `MY_NUMBER`: Your WhatsApp number in format `{country_code}{number}` (e.g., `919876543210` for +91-9876543210)
- `OPENAI_API_KEY`: YYour API key for accessing OpenAI services. Required to generate debate arguments via GPT. (e.g., `sk-xxxxxxxxxxxxxxxx`)

### Step 3: Run the Server

```bash
cd mcp-bearer-token
python mcp_starter.py
```

You'll see: `🚀 Starting MCP server on http://0.0.0.0:8086`

### Step 4: Make It Public (Required by Puch)

Since Puch needs to access your server over HTTPS, you need to expose your local server:

#### Option A: Using ngrok (Recommended)

1. **Install ngrok:**
   Download from https://ngrok.com/download

2. **Get your authtoken:**
   - Go to https://dashboard.ngrok.com/get-started/your-authtoken
   - Copy your authtoken
   - Run: `ngrok config add-authtoken YOUR_AUTHTOKEN`

3. **Start the tunnel:**
   ```bash
   ngrok http 8086
   ```

#### Option B: Deploy to Cloud

You can also deploy this to services like:
- Railway
- Render
- Heroku
- DigitalOcean App Platform

## How to Connect with Puch AI

1. **[Open Puch AI](https://wa.me/+919998881729)** in your browser
2. **Start a new conversation**
3. **Use the connect command:**
   ```
   /mcp connect https://your-domain.ngrok.app/mcp your_secret_token_here
   ```

## How to Use
### Debate Coach Tool
Send a request with a topic like "Cats vs Dogs".

The tool replies with balanced arguments — 5 points supporting each side.

### Validate Tool
Returns the phone number formatted for Puch AI.

## Hackathon Context
This project was built for the Puch AI hackathon to showcase building custom AI tools integrated via MCP, leveraging FastMCP and OpenAI.