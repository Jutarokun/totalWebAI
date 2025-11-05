import os
import json
import logging
import random
from textwrap import dedent
from typing import Optional
from datetime import datetime

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import httpx

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ .env file loaded successfully")
except ImportError:
    print("⚠️  python-dotenv not installed. Install with: pip install python-dotenv")
except Exception as e:
    print(f"⚠️  Could not load .env file: {e}")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Config ---
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "YOUR_KEY_HERE")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")  # pick any available model
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
APP_TITLE = "Looping Site Generator"

# Theme options for random selection
THEMES = [
    "modern tech startup with neon accents",
    "elegant luxury brand with gold details",
    "minimalist Scandinavian design",
    "retro 80s cyberpunk style",
    "nature-inspired eco-friendly theme",
    "corporate professional with blue tones",
    "creative agency with bold colors",
    "medical/healthcare clean white theme",
    "restaurant/food with warm colors",
    "gaming/esports with dark theme",
    "fashion/beauty with pink accents",
    "financial services with navy blue",
    "educational institution with academic colors",
    "fitness/wellness with energetic vibes",
    "real estate with sophisticated grays"
]

app = FastAPI(title=APP_TITLE)

global app_content
app_content = ""

@app.get("/", response_class=HTMLResponse)
async def generate_initial(request: Request):
    global app_content
    """Generate initial HTML content for the website."""
    try:
        # Select random theme and company type
        selected_theme = random.choice(THEMES)
        company_types = ["TechNova Solutions", "Quantum Dynamics", "Digital Horizons", "Nexus Innovations", "Crystal Labs", "Vertex Systems", "Pulse Creative", "Echo Technologies", "Stellar Enterprises", "Prism Solutions"]
        selected_company = random.choice(company_types)
        
        payload = {
            "company": selected_company,
            "theme": selected_theme,
            "model": OPENROUTER_MODEL,
            "extra": "Initial generation"
        }
        
        logger.info(f"🔄 Generating initial HTML content for {selected_company} with {selected_theme} theme...")
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                OPENROUTER_URL,
                headers={
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": OPENROUTER_MODEL,
                    "messages": [
                        {
                            "role": "user",
                            "content": dedent(f"""
                                Create a complete multi-page HTML website for '{selected_company}' with a '{selected_theme}' aesthetic.
                                
                                WEBSITE STRUCTURE - Build as a Single Page Application with multiple sections/pages:
                                
                                REQUIRED PAGES/SECTIONS (all in one HTML file):
                                1. HOME - Hero section with company intro
                                2. ABOUT - Company story, mission, team
                                3. SERVICES/PRODUCTS - What the company offers
                                4. PORTFOLIO/GALLERY - Work examples or products
                                5. BLOG/NEWS - Articles or updates section
                                6. CONTACT - Contact form and information
                                7. DASHBOARD - Admin/user area (initially hidden)
                                
                                DESIGN REQUIREMENTS:
                                - Modern responsive design with beautiful CSS
                                - Each page/section should be a div with unique ID
                                - Only show HOME section initially, hide others with display:none
                                - Smooth transitions between sections
                                - Professional color scheme matching the theme
                                - Navigation menu with all page links
                                
                                NAVIGATION SYSTEM:
                                DO NOT create any client-side navigation functions. All navigation will be handled by the AI server.
                                
                                INTERACTIVE BUTTONS - Every button sends requests to the AI:
                                
                                Navigation buttons:
                                - "Home" - action: "navigate_home", description: "Show home page content"
                                - "About" - action: "navigate_about", description: "Show about page content"
                                - "Services" - action: "navigate_services", description: "Show services page content"
                                - "Portfolio" - action: "navigate_portfolio", description: "Show portfolio page content"
                                - "Blog" - action: "navigate_blog", description: "Show blog page content"
                                - "Contact" - action: "navigate_contact", description: "Show contact page content"
                                
                                Content action buttons:
                                - "Add Blog Post" - action: "add_blog_post", description: "Add a new blog article"
                                - "Add Team Member" - action: "add_team_member", description: "Add new team member to about page"
                                - "Add Service" - action: "add_service", description: "Add new service to services page"
                                - "Add Portfolio Item" - action: "add_portfolio", description: "Add new portfolio project"
                                - "Show Dashboard" - action: "show_dashboard", description: "Reveal admin dashboard section"
                                - "Add Testimonial" - action: "add_testimonial", description: "Add customer testimonial"
                                
                                JAVASCRIPT IMPLEMENTATION:
                                ```javascript
                                function sendAction(action, buttonName, description) {{
                                    fetch('http://localhost:8000/api/buttonAction', {{
                                        method: 'POST',
                                        headers: {{
                                            'Content-Type': 'application/json',
                                        }},
                                        body: JSON.stringify({{
                                            action: action,
                                            button: buttonName,
                                            description: description
                                        }})
                                    }})
                                    .then(response => response.text())
                                    .then(html => {{
                                        document.body.innerHTML = html;
                                    }});
                                }}
                                ```
                                
                                Return only the complete HTML code with all pages/sections, embedded CSS, and JavaScript.
                                Make it a beautiful, complete website with all sections populated with relevant content.
                            """)
                        }
                    ]
                }
            )
        
        if response.status_code == 200:
            data = response.json()
            html_content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if html_content:
                logger.info("✅ Initial HTML generation successful")
                logger.info(f"Generated HTML Content: {html_content[:100]}...")  # Log first 100 chars
                app_content = html_content
                return HTMLResponse(content=html_content)
            else:
                logger.error("❌ Initial generation failed - No HTML content returned")
                error_html = "<html><body><h1>Error</h1><p>No HTML content returned</p></body></html>"
                return HTMLResponse(content=error_html, status_code=500)
        else:
            logger.error(f"❌ Initial generation failed: {response.status_code} - {response.text}")
            error_html = f"<html><body><h1>Error</h1><p>Generation failed: {response.status_code}</p></body></html>"
            return HTMLResponse(content=error_html, status_code=500)
            
    except Exception as e:
        logger.error(f"❌ Initial generation error: {e}")
        error_html = f"<html><body><h1>Error</h1><p>{str(e)}</p></body></html>"
        return HTMLResponse(content=error_html, status_code=500)
    

@app.post("/api/buttonAction", response_class=HTMLResponse)
async def button_action(request: Request):
    global app_content
    """Handle button actions from the generated website."""
    try:
        data = await request.json()
        action = data.get("action", "")
        button_info = data.get("button", "")
        logger.info(f"🔄 Button action received: {action}, Button: {button_info}")
        
        # Make request to OpenRouter with current HTML and button info
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                OPENROUTER_URL,
                headers={
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": OPENROUTER_MODEL,
                    "messages": [
                        {
                            "role": "user",
                            "content": dedent(f"""
                                Current website HTML:
                                {app_content}
                                
                                USER ACTION:
                                - Action: {action}
                                - Button: {button_info}
                                - Description: {data.get("description", "No description provided")}
                                
                                YOU are the intelligent website engine! Handle this action creatively and intelligently.
                                
                                ACTION HANDLING - AI DOES ALL THE WORK:
                                
                                🏠 NAVIGATION ACTIONS:
                                
                                "navigate_home": 
                                - Modify the HTML to show the home section prominently
                                - Hide other sections or make them less prominent
                                - Update navigation styling to show "Home" as active
                                - Maybe add a "Welcome back!" message or highlight hero content
                                
                                "navigate_about":
                                - Show the about section prominently
                                - Highlight team members, company story
                                - Update navigation to show "About" as active
                                - Maybe add an interesting company fact or expand team bios
                                
                                "navigate_services":
                                - Prominently display services/products section
                                - Show pricing, features, benefits
                                - Update active navigation state
                                - Maybe add a special offer or highlight popular services
                                
                                "navigate_portfolio":
                                - Showcase portfolio/gallery section
                                - Highlight best projects and work examples
                                - Update navigation styling
                                - Maybe add project details or case study previews
                                
                                "navigate_blog":
                                - Show blog/news section prominently
                                - Display recent articles and updates
                                - Update navigation state
                                - Maybe add reading time estimates or article previews
                                
                                "navigate_contact":
                                - Display contact section prominently
                                - Show contact form, information, location
                                - Update navigation state
                                - Maybe add office hours or response time information
                                
                                ➕ CONTENT ADDITION ACTIONS:
                                
                                "add_blog_post": Add a fascinating new blog post with realistic content
                                "add_team_member": Add a new team member with background and expertise
                                "add_service": Add a new service offering with features and pricing
                                "add_portfolio": Add a new project showcase with details and images
                                "add_testimonial": Add a glowing customer testimonial
                                "show_dashboard": Reveal and populate admin dashboard with widgets and data
                                
                                CREATIVE AI GUIDELINES:
                                1. 🎨 Be creative and intelligent with your modifications
                                2. 🔥 Add personality and character to the website
                                3. 💡 Generate realistic, engaging content that fits the theme
                                4. 🎯 Make navigation feel dynamic and responsive
                                5. 🚀 Surprise users with thoughtful details and enhancements
                                6. 🎭 Each action should feel unique and purposeful
                                7. ✨ Add smooth transitions, highlights, or visual cues
                                8. 🌟 Keep all existing content but make the requested section shine
                                
                                TECHNICAL REQUIREMENTS:
                                - Return the complete modified HTML
                                - Maintain all existing functionality and styling
                                - Keep all sendAction() buttons working
                                - Preserve the overall design aesthetic
                                - Add new content that integrates seamlessly
                                
                                Make this interaction feel magical and intelligent! Show your creativity!
                            """)
                        }
                    ]
                }
            )
        
        if response.status_code == 200:
            data = response.json()
            updated_html = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if updated_html:
                app_content = updated_html
                logger.info("✅ Button action processed and HTML updated")
                return HTMLResponse(content=app_content)
            else:
                logger.error("❌ No updated HTML content returned")
                error_html = "<html><body><h1>Error</h1><p>No updated HTML content returned</p></body></html>"
                return HTMLResponse(content=error_html, status_code=500)
        else:
            logger.error(f"❌ OpenRouter request failed: {response.status_code} - {response.text}")
            error_html = f"<html><body><h1>Error</h1><p>Request failed: {response.status_code}</p></body></html>"
            return HTMLResponse(content=error_html, status_code=500)
            
    except Exception as e:
        logger.error(f"❌ Button action error: {e}")
        error_html = f"<html><body><h1>Error</h1><p>{str(e)}</p></body></html>"
        return HTMLResponse(content=error_html, status_code=500)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)