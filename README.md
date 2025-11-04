# Streamlit OIDC Authentication Demo

A simple Streamlit application demonstrating OpenID Connect (OIDC) authentication with Clerk.

## Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) package manager
- A Clerk account and application

## Quick Start

1. **Install dependencies:**
   ```bash
   uv sync
   ```

2. **Set up environment variables:**
   Copy the example file and fill in your Clerk credentials:
   ```bash
   cp .env.example .env
   # Edit .env with your actual Clerk credentials
   ```
   
   Or set them directly:
   ```bash
   export CLERK_CLIENT_ID="your-clerk-client-id"
   export CLERK_CLIENT_SECRET="your-clerk-client-secret"
   export CLERK_DOMAIN="your-clerk-domain"
   ```

3. **Run the application:**
   ```bash
   uv run streamlit run app.py
   ```

4. **Open your browser:**
   The app will be available at `http://localhost:8501`

## OIDC Setup with Clerk

1. **Create a Clerk application:**
   - Go to [clerk.com](https://clerk.com) and create an account
   - Create a new application
   - Note your domain (e.g., `clerk.your-app.com`)

2. **Configure OAuth settings:**
   - In your Clerk dashboard, go to "OAuth applications"
   - Create a new OAuth application
   - Set the redirect URI to: `http://localhost:8501`
   - Copy the Client ID and Client Secret

3. **Set environment variables:**
   ```bash
   # Your Clerk OAuth app credentials
   export CLERK_CLIENT_ID="your-oauth-client-id"
   export CLERK_CLIENT_SECRET="your-oauth-client-secret"
   
   # Your Clerk domain (without https://)
   export CLERK_DOMAIN="clerk.your-app.com"
   ```

## How It Works

This implementation uses the standard OAuth2/OIDC flow:

1. **Authorization Request:** User clicks login, gets redirected to Clerk
2. **Authorization Grant:** User authorizes, Clerk redirects back with code
3. **Token Exchange:** App exchanges authorization code for access token
4. **User Info:** App uses token to fetch user profile information
5. **Session Management:** User info stored in Streamlit session state

## Project Structure

```
streamlit-test/
├── app.py              # Main Streamlit application (clean entry point)
├── auth.py             # ClerkAuth class - handles all authentication logic
├── ui_components.py    # Reusable UI components for the app
├── pyproject.toml      # Project dependencies and configuration
├── .env                # Environment variables (create from .env.example)
├── .env.example        # Example environment variables
└── README.md           # This file
```

## Code Architecture

- **`app.py`** - Clean main entry point with minimal logic
- **`auth.py`** - `ClerkAuth` class encapsulates all authentication functionality
- **`ui_components.py`** - Reusable UI functions for different app sections
- **Separation of Concerns** - Authentication, UI, and main app logic are separated

## Development

- **Add dependencies:** `uv add package-name`
- **Remove dependencies:** `uv remove package-name`
- **Update dependencies:** `uv sync --upgrade`