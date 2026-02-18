from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.responses import RedirectResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import json
import httpx
import base64
from urllib.parse import urlencode, quote
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from cryptography.fernet import Fernet
from emergentintegrations.llm.chat import LlmChat, UserMessage

from figma_serializer import serialize_variant_to_figma, generate_svg_from_variant
from quality_checks import validate_variant

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Config
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')
FIGMA_CLIENT_ID = os.environ.get('FIGMA_CLIENT_ID')
FIGMA_CLIENT_SECRET = os.environ.get('FIGMA_CLIENT_SECRET')
ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY', 'default_key_change_me')

# Generate Fernet key from the encryption key
fernet_key = base64.urlsafe_b64encode(ENCRYPTION_KEY.ljust(32)[:32].encode())
fernet = Fernet(fernet_key)

app = FastAPI()
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# ============ Models ============

class GenerateRequest(BaseModel):
    prompt: str
    device: str = "desktop"
    preset: str = "landing_page"
    brand: dict = Field(default_factory=lambda: {
        "primaryColor": "#6366F1",
        "secondaryColor": "#A855F7",
        "font": "Inter",
        "name": "Brand"
    })

class ExportRequest(BaseModel):
    project_id: str
    variant_index: int
    session_id: str

class FigmaAuthResponse(BaseModel):
    connected: bool
    user_name: Optional[str] = None
    user_email: Optional[str] = None


# ============ Helper Functions ============

def encrypt_token(token: str) -> str:
    return fernet.encrypt(token.encode()).decode()

def decrypt_token(encrypted: str) -> str:
    return fernet.decrypt(encrypted.encode()).decode()


SYSTEM_PROMPT = """You are an expert UI/UX designer. Given a text prompt, generate a multi-screen UI prototype specification.

You MUST return EXACTLY a valid JSON object with this structure:
{
  "variants": [
    {
      "name": "Variant Name",
      "description": "Brief description of the design approach",
      "screens": [
        {
          "name": "Screen Name",
          "components": [
            {
              "type": "navbar|hero|card|list|cta|form|footer",
              ...component-specific properties
            }
          ]
        }
      ]
    }
  ]
}

Component types and their properties:
- navbar: { "type": "navbar", "items": ["Home", "Features", "Pricing", "Contact"] }
- hero: { "type": "hero", "heading": "...", "subtext": "...", "buttonText": "..." }
- card: { "type": "card", "title": "...", "body": "..." }
- list: { "type": "list", "items": ["...", "..."] }
- cta: { "type": "cta", "text": "...", "buttonText": "..." }
- form: { "type": "form", "fields": ["Email", "Password"], "buttonText": "Submit" }
- footer: { "type": "footer", "links": ["Privacy", "Terms", "Contact"] }

Rules:
1. Generate EXACTLY 3 variants with different design approaches
2. Each variant should have 2-4 screens
3. Every screen must have at least one CTA
4. Use the brand colors and font mentioned in the prompt
5. Make each variant distinctly different (e.g., minimal, bold, corporate)
6. Return ONLY valid JSON, no markdown, no code blocks, no explanation"""


async def generate_variants(prompt: str, device: str, preset: str, brand: dict) -> list:
    """Call OpenAI to generate 3 UI variants."""
    chat = LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=f"gen-{uuid.uuid4()}",
        system_message=SYSTEM_PROMPT
    )
    chat.with_model("openai", "gpt-4o")

    user_prompt = f"""Generate a UI prototype for: {prompt}

Device: {device}
Preset: {preset}
Brand:
- Primary Color: {brand.get('primaryColor', '#6366F1')}
- Secondary Color: {brand.get('secondaryColor', '#A855F7')}
- Font: {brand.get('font', 'Inter')}
- Brand Name: {brand.get('name', 'Brand')}

Return 3 variants as JSON."""

    message = UserMessage(text=user_prompt)
    response = await chat.send_message(message)

    # Parse the response
    try:
        # Try to extract JSON from the response
        response_text = response.strip()
        if response_text.startswith("```"):
            # Remove markdown code block
            lines = response_text.split('\n')
            json_lines = []
            in_block = False
            for line in lines:
                if line.startswith("```"):
                    in_block = not in_block
                    continue
                if in_block or not line.startswith("```"):
                    json_lines.append(line)
            response_text = '\n'.join(json_lines)
        
        data = json.loads(response_text)
        variants = data.get("variants", [])
        if not variants:
            raise ValueError("No variants in response")
        return variants[:3]
    except (json.JSONDecodeError, ValueError) as e:
        logger.error(f"Failed to parse LLM response: {e}")
        logger.error(f"Response was: {response[:500]}")
        # Return fallback variants
        return get_fallback_variants(brand)


def get_fallback_variants(brand: dict) -> list:
    """Return fallback variants if LLM fails."""
    primary = brand.get("primaryColor", "#6366F1")
    name = brand.get("name", "Brand")
    return [
        {
            "name": "Minimal Clean",
            "description": "A clean, minimalist approach with ample whitespace",
            "screens": [
                {
                    "name": "Home",
                    "components": [
                        {"type": "navbar", "items": ["Home", "Features", "Pricing", "Contact"]},
                        {"type": "hero", "heading": f"Welcome to {name}", "subtext": "Build something extraordinary with our platform", "buttonText": "Get Started"},
                        {"type": "card", "title": "Fast & Reliable", "body": "Lightning-fast performance you can count on"},
                        {"type": "card", "title": "Secure by Design", "body": "Enterprise-grade security built into every layer"},
                        {"type": "cta", "text": "Ready to transform your workflow?", "buttonText": "Start Free Trial"},
                        {"type": "footer", "links": ["Privacy", "Terms", "Contact"]}
                    ]
                }
            ]
        },
        {
            "name": "Bold & Dynamic",
            "description": "Eye-catching design with strong visual hierarchy",
            "screens": [
                {
                    "name": "Landing",
                    "components": [
                        {"type": "navbar", "items": ["Home", "Solutions", "Pricing", "Blog"]},
                        {"type": "hero", "heading": f"{name}: Reimagined", "subtext": "The future of design is here", "buttonText": "Explore Now"},
                        {"type": "list", "items": ["AI-Powered Design", "Real-time Collaboration", "Instant Export", "Version Control"]},
                        {"type": "form", "fields": ["Full Name", "Email", "Company"], "buttonText": "Request Demo"},
                        {"type": "footer", "links": ["About", "Blog", "Careers", "Support"]}
                    ]
                }
            ]
        },
        {
            "name": "Corporate Professional",
            "description": "Trustworthy, professional layout for enterprise audiences",
            "screens": [
                {
                    "name": "Main",
                    "components": [
                        {"type": "navbar", "items": ["Products", "Solutions", "Enterprise", "Contact"]},
                        {"type": "hero", "heading": f"Enterprise {name}", "subtext": "Trusted by Fortune 500 companies worldwide", "buttonText": "Contact Sales"},
                        {"type": "card", "title": "99.9% Uptime", "body": "Industry-leading reliability with guaranteed SLAs"},
                        {"type": "card", "title": "SOC2 Certified", "body": "Full compliance with enterprise security standards"},
                        {"type": "card", "title": "24/7 Support", "body": "Dedicated support team available around the clock"},
                        {"type": "cta", "text": "Join 10,000+ companies using our platform", "buttonText": "Schedule Demo"},
                        {"type": "footer", "links": ["Security", "Compliance", "Status", "Legal"]}
                    ]
                }
            ]
        }
    ]


# ============ Routes ============

@api_router.get("/")
async def root():
    return {"message": "Prompt2UI Web API"}


# --- Generate ---
@api_router.post("/generate")
async def generate_ui(request: GenerateRequest):
    """Generate 3 UI variants from a text prompt."""
    project_id = str(uuid.uuid4())
    
    variants = await generate_variants(
        request.prompt,
        request.device,
        request.preset,
        request.brand
    )
    
    # Run quality checks on each variant
    quality_results = []
    for variant in variants:
        qr = validate_variant(variant)
        quality_results.append(qr)
    
    # Store project
    project = {
        "id": project_id,
        "prompt": request.prompt,
        "device": request.device,
        "preset": request.preset,
        "brand": request.brand,
        "variants": variants,
        "quality_results": quality_results,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.projects.insert_one(project)
    
    return {
        "project_id": project_id,
        "variants": variants,
        "quality_results": quality_results
    }


# --- Projects ---
@api_router.get("/projects")
async def list_projects():
    """List recent projects."""
    projects = await db.projects.find({}, {"_id": 0}).sort("created_at", -1).to_list(50)
    return {"projects": projects}


@api_router.get("/projects/{project_id}")
async def get_project(project_id: str):
    """Get a specific project."""
    project = await db.projects.find_one({"id": project_id}, {"_id": 0})
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


# --- Figma OAuth ---
@api_router.get("/figma/auth")
async def figma_auth(session_id: str = Query(...), redirect_url: str = Query(...)):
    """Initiate Figma OAuth flow."""
    state = f"{session_id}|{redirect_url}"
    encoded_state = base64.urlsafe_b64encode(state.encode()).decode()
    
    # Build callback URL - must match exactly what's registered in Figma app settings
    callback_url = f"{redirect_url.rstrip('/')}/api/figma/callback"
    
    # Build OAuth URL with proper encoding
    params = {
        "client_id": FIGMA_CLIENT_ID,
        "redirect_uri": callback_url,
        "scope": "file_content:read,current_user:read",
        "state": encoded_state,
        "response_type": "code",
    }
    figma_auth_url = f"https://www.figma.com/oauth?{urlencode(params)}"
    
    logger.info(f"Figma OAuth initiated. Callback URL: {callback_url}")
    return {
        "auth_url": figma_auth_url,
        "callback_url": callback_url,
        "note": "Ensure this callback_url is registered in your Figma app settings at https://www.figma.com/developers/apps"
    }


@api_router.get("/figma/callback")
async def figma_callback(code: str = Query(...), state: str = Query(...)):
    """Handle Figma OAuth callback."""
    logger.info(f"Figma callback received with code length: {len(code)}")
    try:
        decoded_state = base64.urlsafe_b64decode(state.encode()).decode()
        session_id, redirect_url = decoded_state.split("|", 1)
    except Exception as e:
        logger.error(f"Failed to decode state: {e}")
        raise HTTPException(status_code=400, detail="Invalid state parameter")
    
    # Must use the exact same callback URL
    callback_url = f"{redirect_url.rstrip('/')}/api/figma/callback"
    
    # Exchange code for token using Basic auth
    auth_string = f"{FIGMA_CLIENT_ID}:{FIGMA_CLIENT_SECRET}"
    auth_header = base64.b64encode(auth_string.encode()).decode()
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as http_client:
            token_response = await http_client.post(
                "https://api.figma.com/v1/oauth/token",
                headers={
                    "Authorization": f"Basic {auth_header}",
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                data={
                    "redirect_uri": callback_url,
                    "code": code,
                    "grant_type": "authorization_code"
                }
            )
        
        logger.info(f"Figma token response status: {token_response.status_code}")
        
        if token_response.status_code != 200:
            logger.error(f"Figma token error status: {token_response.status_code}")
            logger.error(f"Figma token error body: {token_response.text}")
            error_msg = "token_exchange_failed"
            try:
                err_data = token_response.json()
                error_msg = err_data.get("message", err_data.get("error", error_msg))
            except Exception:
                pass
            return RedirectResponse(url=f"{redirect_url}?figma_error={quote(error_msg)}")
        
        token_data = token_response.json()
        access_token = token_data.get("access_token", "")
        refresh_token = token_data.get("refresh_token", "")
        expires_in = token_data.get("expires_in", 86400)
        
        if not access_token:
            logger.error(f"No access token in response: {token_data}")
            return RedirectResponse(url=f"{redirect_url}?figma_error=no_access_token")
        
        # Get user info
        user_info = {}
        async with httpx.AsyncClient(timeout=15.0) as http_client:
            me_response = await http_client.get(
                "https://api.figma.com/v1/me",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            if me_response.status_code == 200:
                user_info = me_response.json()
                logger.info(f"Figma user connected: {user_info.get('handle', 'unknown')}")
            else:
                logger.error(f"Figma /me failed: {me_response.status_code} {me_response.text}")
        
        # Store encrypted token
        await db.figma_tokens.update_one(
            {"session_id": session_id},
            {"$set": {
                "session_id": session_id,
                "access_token": encrypt_token(access_token),
                "refresh_token": encrypt_token(refresh_token) if refresh_token else "",
                "expires_at": (datetime.now(timezone.utc).timestamp() + expires_in),
                "user_handle": user_info.get("handle", ""),
                "user_email": user_info.get("email", ""),
                "user_img_url": user_info.get("img_url", ""),
            }},
            upsert=True
        )
        
        handle = user_info.get("handle", "connected")
        return RedirectResponse(url=f"{redirect_url}?figma_connected=true&figma_user={quote(handle)}")
    
    except httpx.RequestError as e:
        logger.error(f"HTTP request error during Figma OAuth: {e}")
        return RedirectResponse(url=f"{redirect_url}?figma_error=connection_error")


@api_router.get("/figma/status/{session_id}")
async def figma_status(session_id: str):
    """Check if user has connected Figma. Auto-refreshes expired tokens."""
    token_doc = await db.figma_tokens.find_one({"session_id": session_id}, {"_id": 0})
    if not token_doc:
        return {"connected": False}
    
    # Check if token is expired (with 5-min buffer)
    expires_at = token_doc.get("expires_at", 0)
    now = datetime.now(timezone.utc).timestamp()
    
    # Handle legacy string format from older records
    if isinstance(expires_at, str):
        try:
            expires_at = datetime.fromisoformat(expires_at).timestamp()
        except Exception:
            expires_at = 0
    
    if now > (expires_at - 300) and token_doc.get("refresh_token"):
        # Token expired or about to expire — attempt refresh
        refreshed = await refresh_figma_token(session_id, token_doc)
        if not refreshed:
            # Refresh failed, user needs to re-authenticate
            return {
                "connected": False,
                "expired": True,
                "message": "Figma session expired. Please reconnect."
            }
        # Re-fetch updated doc
        token_doc = await db.figma_tokens.find_one({"session_id": session_id}, {"_id": 0})
    
    return {
        "connected": True,
        "user_name": token_doc.get("user_handle", ""),
        "user_email": token_doc.get("user_email", ""),
        "user_img_url": token_doc.get("user_img_url", ""),
    }


async def refresh_figma_token(session_id: str, token_doc: dict) -> bool:
    """Refresh an expired Figma access token. Returns True on success."""
    encrypted_refresh = token_doc.get("refresh_token", "")
    if not encrypted_refresh:
        return False
    
    try:
        refresh_token = decrypt_token(encrypted_refresh)
    except Exception:
        logger.error(f"Failed to decrypt refresh token for session {session_id}")
        return False
    
    auth_string = f"{FIGMA_CLIENT_ID}:{FIGMA_CLIENT_SECRET}"
    auth_header = base64.b64encode(auth_string.encode()).decode()
    
    try:
        async with httpx.AsyncClient(timeout=15.0) as http_client:
            res = await http_client.post(
                "https://api.figma.com/v1/oauth/token",
                headers={
                    "Authorization": f"Basic {auth_header}",
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                data={
                    "refresh_token": refresh_token,
                    "grant_type": "refresh_token"
                }
            )
        
        if res.status_code != 200:
            logger.error(f"Figma token refresh failed: {res.status_code} {res.text}")
            return False
        
        data = res.json()
        new_access = data.get("access_token", "")
        new_refresh = data.get("refresh_token", refresh_token)
        new_expires = data.get("expires_in", 86400)
        
        if not new_access:
            return False
        
        await db.figma_tokens.update_one(
            {"session_id": session_id},
            {"$set": {
                "access_token": encrypt_token(new_access),
                "refresh_token": encrypt_token(new_refresh),
                "expires_at": (datetime.now(timezone.utc).timestamp() + new_expires),
            }}
        )
        logger.info(f"Figma token refreshed for session {session_id}")
        return True
    
    except Exception as e:
        logger.error(f"Error refreshing Figma token: {e}")
        return False


@api_router.get("/figma/setup-info")
async def figma_setup_info(origin: str = Query(...)):
    """Return the callback URL that must be registered in Figma app settings."""
    callback_url = f"{origin.rstrip('/')}/api/figma/callback"
    return {
        "callback_url": callback_url,
        "client_id": FIGMA_CLIENT_ID,
        "setup_steps": [
            "1. Go to https://www.figma.com/developers/apps",
            "2. Find your app or create one",
            f"3. Add this callback URL: {callback_url}",
            "4. Ensure scope 'file_content:read' is enabled",
            "5. Save and try connecting again"
        ]
    }


# --- Export ---
@api_router.post("/export-to-figma")
async def export_to_figma(request: ExportRequest):
    """Convert variant to Figma node structure and return exportable data."""
    project = await db.projects.find_one({"id": request.project_id}, {"_id": 0})
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    variants = project.get("variants", [])
    if request.variant_index >= len(variants):
        raise HTTPException(status_code=400, detail="Invalid variant index")
    
    variant = variants[request.variant_index]
    brand = project.get("brand", {})
    device = project.get("device", "desktop")
    
    # Check Figma connection
    token_doc = await db.figma_tokens.find_one({"session_id": request.session_id}, {"_id": 0})
    figma_connected = token_doc is not None
    
    # Quality checks
    quality = validate_variant(variant)
    
    # Serialize to Figma node tree
    figma_tree = serialize_variant_to_figma(variant, brand, device)
    
    # Generate SVG
    svg_content = generate_svg_from_variant(variant, brand, device)
    
    return {
        "figma_connected": figma_connected,
        "figma_node_tree": figma_tree,
        "svg_content": svg_content,
        "quality_checks": quality,
        "export_note": "Figma REST API does not support direct file creation. Use the Figma node tree JSON with a Figma plugin, or import the SVG directly into Figma.",
        "variant_name": variant.get("name", "Variant"),
    }


@api_router.post("/figma/disconnect/{session_id}")
async def figma_disconnect(session_id: str):
    """Disconnect Figma account."""
    await db.figma_tokens.delete_one({"session_id": session_id})
    return {"disconnected": True}


# Include the router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
