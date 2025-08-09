import asyncio
import os
import traceback
from typing import Annotated
from dotenv import load_dotenv
from fastmcp import FastMCP
from fastmcp.server.auth.providers.bearer import BearerAuthProvider, RSAKeyPair
from mcp import ErrorData, McpError
from mcp.server.auth.provider import AccessToken
from mcp.types import TextContent
from pydantic import BaseModel, Field

from openai import AsyncOpenAI

# --- Load environment variables ---
load_dotenv()

TOKEN = os.environ.get("AUTH_TOKEN")
MY_NUMBER = os.environ.get("MY_NUMBER")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

assert TOKEN is not None, "Please set AUTH_TOKEN in your .env file"
assert MY_NUMBER is not None, "Please set MY_NUMBER in your .env file"
assert OPENAI_API_KEY is not None, "Please set OPENAI_API_KEY in your .env file"

# --- Auth Provider using BearerAuthProvider (deprecated but working) ---
class SimpleBearerAuthProvider(BearerAuthProvider):
    def __init__(self, token: str):
        k = RSAKeyPair.generate()
        super().__init__(public_key=k.public_key, jwks_uri=None, issuer=None, audience=None)
        self.token = token

    async def load_access_token(self, token: str) -> AccessToken | None:
        if token == self.token:
            return AccessToken(
                token=token,
                client_id="puch-client",
                scopes=["*"],
                expires_at=None,
            )
        return None

# --- Rich Tool Description model ---
class RichToolDescription(BaseModel):
    description: str
    use_when: str
    side_effects: str | None = None

# --- MCP Server Setup ---
mcp = FastMCP(
    "Debate Coach MCP Server",
    auth=SimpleBearerAuthProvider(TOKEN),
)

# --- Tool: validate (required by Puch) ---
@mcp.tool
async def validate() -> str:
    # Remove '+' and spaces to match Puch's {country_code}{number} format
    return MY_NUMBER.replace("+", "").replace(" ", "")

# --- Debate Coach Tool Description ---
DebateCoachDescription = RichToolDescription(
    description="Helps generate balanced debate points for a topic in 'SideA vs SideB' format.",
    use_when="User provides a topic with two sides separated by 'vs' to get pros and cons.",
    side_effects="Generates text-based points supporting both sides."
)

# --- Updated debate_coach tool ---
@mcp.tool(description=DebateCoachDescription.model_dump_json())
async def debate_coach(
    topic: Annotated[str, Field(description="Topic in 'SideA vs SideB' format.")]
) -> list[TextContent]:
    client = AsyncOpenAI(api_key=OPENAI_API_KEY)

    try:
        # Parse sides from input
        if "vs" not in topic.lower():
            raise McpError(ErrorData(code=400, message="Topic must be in 'SideA vs SideB' format."))

        side_a, side_b = [s.strip() for s in topic.lower().split("vs", 1)]

        prompt = (
            f"Provide 5 clear, concise points **in favor** of '{side_a}' and 5 clear, concise points **in favor** of '{side_b}'.\n\n"
            f"Format as:\n"
            f"For {side_a}:\n1. ...\n2. ...\n...\n5. ...\n\n"
            f"For {side_b}:\n1. ...\n2. ...\n...\n5. ..."
        )

        resp = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a debate coach. "
                        "Given two sides of an argument, you provide balanced points for both."
                    )
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=600,
        )

        counter_points = resp.choices[0].message.content

        return [TextContent(type="text", text=counter_points)]

    except McpError:
        raise
    except Exception as e:
        traceback.print_exc()
        raise McpError(ErrorData(
            code=500,
            message=f"Debate coach tool failed: {type(e).__name__} - {str(e)}"
        ))

# --- Run MCP Server ---
async def main():
    print("🚀 Starting Debate Coach MCP server on http://0.0.0.0:8086")
    await mcp.run_async("streamable-http", host="0.0.0.0", port=8086)

if __name__ == "__main__":
    asyncio.run(main())
