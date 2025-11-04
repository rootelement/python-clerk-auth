# Streamlit OIDC Authentication Demo

A production-ready Streamlit application demonstrating secure OpenID Connect (OIDC) authentication with Clerk. This implementation showcases best practices for OAuth2/OIDC integration, including CSRF protection, proper token management, and clean architecture.

## ✨ Features

- 🔐 **Secure OIDC Authentication** with Clerk
- 🛡️ **CSRF Protection** using state parameter validation
- 🎫 **Complete Token Management** (Access, ID, and Refresh tokens)
- 🖥️ **Clean UI Components** with user profile display
- 🔌 **Live API Testing** with JWT authentication
- 📱 **Responsive Design** with Streamlit's modern layout
- 🏗️ **Modular Architecture** with separation of concerns

## 🛠️ Prerequisites

- **Python 3.13+**
- **[uv](https://github.com/astral-sh/uv)** package manager (recommended) or pip
- **Clerk account** with OAuth application configured

## 🚀 Quick Start

### 1. Install Dependencies
```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install streamlit requests python-dotenv
```

### 2. Configure Environment Variables
Create a `.env` file with your Clerk credentials:
```bash
cp .env.example .env
```

Edit `.env` with your actual values:
```env
CLERK_CLIENT_ID=your-oauth-client-id
CLERK_CLIENT_SECRET=your-oauth-client-secret
CLERK_DOMAIN=your-clerk-domain.clerk.accounts.dev
REDIRECT_URI=http://localhost:8501
API_BASE_URL=https://your-api.com/v1  # Optional: for API testing
```

### 3. Run the Application
```bash
# Using uv
uv run streamlit run app.py

# Or using pip
streamlit run app.py
```

### 4. Access the App
Open your browser to `http://localhost:8501`

## ⚙️ Clerk Setup Guide

### 1. Create Clerk Application
1. Go to [clerk.com](https://clerk.com) and sign up/login
2. Create a new application in your dashboard
3. Note your domain (e.g., `your-app.clerk.accounts.dev`)

### 2. Configure OAuth Application
1. In your Clerk dashboard, navigate to **"Configure" → "OAuth Applications"**
2. Click **"Create OAuth Application"**
3. Configure the application:
   - **Name**: `Streamlit OIDC Demo` (or your preferred name)
   - **Redirect URI**: `http://localhost:8501`
   - **Scopes**: Select `openid`, `profile`, `email`, and `public_metadata`
4. Copy the **Client ID** and **Client Secret**

### 3. Environment Configuration
Update your `.env` file:
```env
# OAuth Application Credentials (from step 2)
CLERK_CLIENT_ID=clerk_oauth_xxxxxxxxxxxxx
CLERK_CLIENT_SECRET=clerk_oauth_secret_xxxxxxxxxxxxx

# Your Clerk Domain (from step 1, without https://)
CLERK_DOMAIN=your-app.clerk.accounts.dev

# Redirect URI (must match OAuth app configuration)
REDIRECT_URI=http://localhost:8501

# Optional: API endpoint for testing authenticated requests
API_BASE_URL=https://api.yourdomain.com/v1
```

## 🔄 OAuth2/OIDC Flow

This implementation follows the standard **Authorization Code Flow**:

```mermaid
sequenceDiagram
    participant User
    participant Streamlit as Streamlit App
    participant Clerk
    participant API as Protected API

    User->>Streamlit: Click "Log in"
    Streamlit->>User: Redirect to Clerk
    User->>Clerk: Enter credentials
    Clerk->>User: Redirect with auth code
    User->>Streamlit: Return with code
    Streamlit->>Clerk: Exchange code for tokens
    Clerk->>Streamlit: Return access & ID tokens
    Streamlit->>Clerk: Fetch user profile
    Clerk->>Streamlit: Return user info
    Streamlit->>User: Show authenticated app
    Streamlit->>API: Make authenticated request
    API->>Streamlit: Return protected data
```

### Key Security Features
- **CSRF Protection**: State parameter validation prevents cross-site request forgery
- **Secure Token Storage**: Tokens stored in Streamlit session state (server-side)
- **Proper Token Handling**: Separate access tokens for API calls and ID tokens for user info
- **Session Management**: Clean logout with complete state cleanup

## 📁 Project Structure

```
streamlit-test/
├── 📄 app.py              # Main application entry point
├── 🔐 auth.py             # ClerkAuth class - complete authentication logic
├── 🎨 ui_components.py    # Reusable UI components and API testing
├── ⚙️ pyproject.toml      # Project dependencies and metadata
├── 🔧 .env                # Environment variables (create from .env.example)
├── 📋 .env.example        # Template for environment variables
├── 🚫 .gitignore          # Git ignore rules
├── 📖 README.md           # This documentation
└── 🔒 uv.lock            # Dependency lock file
```

### Code Architecture

#### `app.py` - Main Entry Point
- **Clean and minimal** - Only 30 lines of core logic
- **Separation of concerns** - Delegates to specialized modules
- **Streamlit configuration** - Page setup and layout configuration
- **Authentication flow coordination** - Handles OAuth callback and routing

#### `auth.py` - ClerkAuth Class
- **Complete OIDC implementation** with proper error handling
- **Security features**: CSRF protection, state validation, secure token storage
- **Token management**: Access, ID, and refresh token handling
- **Session state management** with proper initialization and cleanup
- **User profile fetching** and caching

#### `ui_components.py` - UI Components
- **Modular UI functions** for different app sections
- **User profile display** with avatar and metadata
- **JWT token management** with copy functionality
- **Live API testing** with comprehensive error handling
- **Responsive design** using Streamlit's column layouts

## 🧰 Dependencies

### Core Libraries
| Library | Version | Purpose |
|---------|---------|---------|
| `streamlit` | >=1.51.0 | Web application framework |
| `requests` | >=2.31.0 | HTTP client for OAuth token exchange |
| `python-dotenv` | >=1.0.0 | Environment variable management |

### Python Standard Library
- `os` - Environment variable access
- `secrets` - Cryptographically secure random generation
- `urllib.parse` - URL encoding for OAuth parameters  
- `json` - JSON parsing for API responses

## 🛡️ Security Considerations

### Authentication Security
- ✅ **CSRF Protection**: State parameter validation prevents request forgery
- ✅ **Secure Token Storage**: Server-side session storage (not browser localStorage)
- ✅ **Token Validation**: Proper OAuth2 code exchange flow
- ✅ **Session Management**: Clean logout with complete state cleanup

### Production Readiness
- ✅ **Error Handling**: Comprehensive error catching and user feedback
- ✅ **Environment Variables**: Sensitive data kept out of code
- ✅ **HTTPS Ready**: Easily configurable for production domains
- ✅ **Logging**: Clear error messages for debugging

## 🚀 Development & Deployment

### Local Development
```bash
# Install dependencies
uv sync

# Run in development mode
uv run streamlit run app.py

# Run with custom port
uv run streamlit run app.py --server.port 8502
```

### Adding Dependencies
```bash
# Add new package
uv add package-name

# Add development dependency
uv add --dev package-name

# Update all dependencies
uv sync --upgrade
```

### Production Deployment
1. **Update environment variables** for production domain
2. **Configure Clerk OAuth** with production redirect URI
3. **Set up HTTPS** (required for production OAuth)
4. **Deploy** using your preferred platform (Streamlit Cloud, Docker, etc.)

### Example Production .env
```env
CLERK_CLIENT_ID=clerk_oauth_live_xxxxxxxxxxxxx
CLERK_CLIENT_SECRET=clerk_oauth_secret_live_xxxxxxxxxxxxx
CLERK_DOMAIN=yourapp.clerk.accounts.dev
REDIRECT_URI=https://yourapp.streamlit.app
API_BASE_URL=https://api.yourapp.com/v1
```

## 🔧 Customization

### Adding New UI Components
Add functions to `ui_components.py`:
```python
def render_custom_section():
    """Your custom UI component"""
    st.subheader("Custom Feature")
    # Your implementation
```

### Extending Authentication
Modify the `ClerkAuth` class in `auth.py`:
```python
def get_user_roles(self):
    """Get user roles from metadata"""
    user = self.get_user_info()
    return user.get('public_metadata', {}).get('roles', [])
```

### API Integration
The app includes a complete example of making authenticated API calls with the JWT token. Modify the `test_api_call()` function in `ui_components.py` to integrate with your API.

## 📚 Additional Resources

- [Clerk Documentation](https://clerk.com/docs)
- [Streamlit Documentation](https://docs.streamlit.io)
- [OAuth 2.0 RFC](https://tools.ietf.org/html/rfc6749)
- [OpenID Connect Specification](https://openid.net/connect/)

## 📄 License

This project is provided as-is for educational and development purposes.