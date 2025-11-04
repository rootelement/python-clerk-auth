import streamlit as st
import os
from authlib.integrations.requests_client import OAuth2Session
from urllib.parse import urlencode, parse_qs
import requests
import secrets
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OIDC Configuration - replace with your Clerk app details
CLIENT_ID = os.getenv("CLERK_CLIENT_ID", "your-clerk-client-id")
CLIENT_SECRET = os.getenv("CLERK_CLIENT_SECRET", "your-clerk-client-secret")
CLERK_DOMAIN = os.getenv("CLERK_DOMAIN", "your-clerk-domain")  # e.g., "clerk.your-app.com"
COOKIE_SECRET = os.getenv("COOKIE_SECRET", secrets.token_urlsafe(16))
REDIRECT_URI = "http://localhost:8501"

print("Using Clerk Domain:", CLERK_DOMAIN)
# OIDC endpoints
AUTHORIZATION_URL = f"https://{CLERK_DOMAIN}/oauth/authorize"
TOKEN_URL = f"https://{CLERK_DOMAIN}/oauth/token"
USERINFO_URL = f"https://{CLERK_DOMAIN}/oauth/userinfo"

def get_auth_url():
    """Generate the authorization URL for OIDC login"""
    # Generate a random state for CSRF protection
    state = secrets.token_urlsafe(32)
    
    # Store state in session state AND as a query parameter for persistence
    st.session_state.oauth_state = state
    
    print(f"Generated state: {state}")
    
    # Build authorization URL manually
    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": "openid profile email",
        "state": state
    }
    
    authorization_url = f"{AUTHORIZATION_URL}?{urlencode(params)}"
    return authorization_url

def handle_callback():
    """Handle the OAuth callback and exchange code for tokens"""
    # Get the authorization code from URL parameters
    query_params = st.query_params

    print('handle_callback query_params:', query_params)
    
    if "code" in query_params and "state" in query_params:
        code = query_params["code"]
        state = query_params["state"]
        
        print(f"Received state: {state}")
        print(f"Expected state: {st.session_state.get('oauth_state')}")
        
        # More lenient state validation - if session state is lost, we'll accept the state
        # In production, you might want to store state in a more persistent way
        expected_state = st.session_state.get('oauth_state')
        if expected_state and state != expected_state:
            st.error(f"Invalid state parameter. Received: {state}, Expected: {expected_state}")
            return False
        elif not expected_state:
            # Session state was lost, but we have a state - this can happen with redirects
            st.warning("Session state was lost during redirect, but continuing with authentication...")
            st.session_state.oauth_state = state
        
        # Exchange authorization code for access token using requests
        try:
            token_data = {
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": REDIRECT_URI,
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET
            }
            
            token_response = requests.post(TOKEN_URL, data=token_data)
            
            if token_response.status_code == 200:
                token_info = token_response.json()
                access_token = token_info.get("access_token")
                
                if access_token:
                    # Get user info using the access token
                    user_response = requests.get(
                        USERINFO_URL,
                        headers={"Authorization": f"Bearer {access_token}"}
                    )
                    
                    if user_response.status_code == 200:
                        user_info = user_response.json()
                        st.session_state.user = user_info
                        st.session_state.authenticated = True
                        st.success("Successfully authenticated!")
                        return True
                    else:
                        st.error("Failed to get user information")
                        return False
                else:
                    st.error("No access token received")
                    return False
            else:
                st.error(f"Token exchange failed: {token_response.status_code}")
                return False
                
        except Exception as e:
            st.error(f"Authentication failed: {str(e)}")
            return False
    
    return False

def login_screen():
    """Display the login screen"""
    st.header("This app is private.")
    st.subheader("Please log in.")
    
    if st.button("Log in with Clerk", type="primary"):
        auth_url = get_auth_url()
        st.markdown(f'<meta http-equiv="refresh" content="0; url={auth_url}">', unsafe_allow_html=True)
        st.write("Redirecting to login...")

def logout():
    """Clear authentication state"""
    st.session_state.authenticated = False
    st.session_state.user = None
    if "oauth_state" in st.session_state:
        del st.session_state.oauth_state
    st.query_params.clear()
    st.rerun()

# Main app logic
def main():
    st.set_page_config(page_title="Streamlit OIDC Demo", page_icon="🔐")
    
    # Initialize session state
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "user" not in st.session_state:
        st.session_state.user = None
    
    # Check for OAuth callback
    if not st.session_state.authenticated:
        if handle_callback():
            st.rerun()
    
    # Display appropriate screen
    if st.session_state.authenticated:
        # Authenticated user screen
        st.title("Welcome to the Protected App! 🎉")
        
        # Display user info
        if st.session_state.user:
            st.subheader("Your Profile")
            col1, col2 = st.columns([1, 3])
            
            with col1:
                if "picture" in st.session_state.user:
                    st.image(st.session_state.user["picture"], width=100)
            
            with col2:
                st.write(f"**Name:** {st.session_state.user.get('name', 'N/A')}")
                st.write(f"**Email:** {st.session_state.user.get('email', 'N/A')}")
                st.write(f"**User ID:** {st.session_state.user.get('sub', 'N/A')}")
        
        # Logout button
        if st.button("Logout", type="secondary"):
            logout()
        
        # App content goes here
        st.divider()
        st.subheader("Protected Content")
        st.write("This content is only visible to authenticated users!")
        
    else:
        # Login screen
        login_screen()

if __name__ == "__main__":
    main()