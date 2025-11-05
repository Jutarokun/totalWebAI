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
                - Page Context: {data.get("pageId", "current page")}
                
                IMPORTANT: DO NOT regenerate the entire website. Instead, ADD content or MODIFY existing sections.
                
                ACTION HANDLING RULES:
                
                🔄 NAVIGATION ACTIONS (show_page):
                - If action is "show_page", just return the EXACT same HTML without changes
                - The frontend JavaScript showPage() function will handle the page switching
                - Do not modify anything for navigation actions
                
                ➕ CONTENT ADDITION ACTIONS:
                
                📝 "add_blog_post":
                - Find the blog/news section in the HTML
                - Add a new blog post with title, date, content, and author
                - Insert it at the top of the existing blog posts
                - Keep all existing content and structure
                
                👥 "add_team_member":
                - Find the team section in the about page
                - Add a new team member with photo placeholder, name, role, and bio
                - Insert alongside existing team members
                
                �️ "add_service":
                - Find the services section
                - Add a new service with icon, title, description, and pricing
                - Insert with existing services
                
                📁 "add_portfolio":
                - Find the portfolio/gallery section
                - Add a new project with image placeholder, title, description, and tags
                - Insert with existing portfolio items
                
                🎯 "add_testimonial":
                - Find testimonials section or create one if it doesn't exist
                - Add new customer testimonial with quote, name, and company
                
                � "show_dashboard":
                - Make the dashboard section visible (change display:none to display:block)
                - Add some admin widgets, charts, or management tools if not present
                
                💬 "show_contact":
                - Navigate to contact page and enhance the contact form
                - Add additional contact methods or information
                
                CONTENT CREATION GUIDELINES:
                1. Generate realistic, relevant content that fits the company and theme
                2. Use appropriate placeholder images (https://via.placeholder.com/ or CSS gradients)
                3. Maintain the existing design style and CSS classes
                4. Keep all existing JavaScript functions and navigation
                5. Add content that feels natural and professional
                6. Preserve all existing content - only ADD, don't remove
                7. Ensure new content integrates seamlessly with existing design
                
                RETURN RULES:
                - Return the complete HTML with the new content added
                - Keep all existing pages, navigation, and functionality
                - Only modify the specific section related to the action
                - Maintain all CSS styling and JavaScript functions
                - For navigation actions, return unchanged HTML
                
                Generate realistic, high-quality content that enhances the website!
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