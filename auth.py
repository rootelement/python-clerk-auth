"""
Clerk OIDC Authentication Library for Streamlit

This module provides authentication functions for integrating Clerk OIDC
with Streamlit applications.
"""

import streamlit as st
import os
import requests
import secrets
from urllib.parse import urlencode
from dotenv import load_dotenv


class ClerkAuth:
    """Handles Clerk OIDC authentication for Streamlit apps"""
    
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # OIDC Configuration
        self.client_id = os.getenv("CLERK_CLIENT_ID", "your-clerk-client-id")
        self.client_secret = os.getenv("CLERK_CLIENT_SECRET", "your-clerk-client-secret")
        self.clerk_domain = os.getenv("CLERK_DOMAIN", "your-clerk-domain")
        self.redirect_uri = os.getenv("REDIRECT_URI", "http://localhost:8501")
        
        # OIDC endpoints
        self.authorization_url = f"https://{self.clerk_domain}/oauth/authorize"
        self.token_url = f"https://{self.clerk_domain}/oauth/token"
        self.userinfo_url = f"https://{self.clerk_domain}/oauth/userinfo"
        
        # Initialize session state
        self._init_session_state()
    
    def _init_session_state(self):
        """Initialize all required session state variables"""
        session_vars = [
            "authenticated", "user", "access_token", 
            "id_token", "refresh_token"
        ]
        
        for var in session_vars:
            if var not in st.session_state:
                st.session_state[var] = None if var != "authenticated" else False
    
    def get_auth_url(self):
        """Generate the authorization URL for OIDC login"""
        # Generate a random state for CSRF protection
        state = secrets.token_urlsafe(32)
        st.session_state.oauth_state = state
        
        # Build authorization URL
        params = {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": "openid profile email public_metadata",
            "state": state
        }
        
        return f"{self.authorization_url}?{urlencode(params)}"
    
    def handle_callback(self):
        """Handle the OAuth callback and exchange code for tokens"""
        query_params = st.query_params
        
        if "code" not in query_params or "state" not in query_params:
            return False
        
        code = query_params["code"]
        state = query_params["state"]
        
        # Validate state for CSRF protection
        if not self._validate_state(state):
            return False
        
        # Exchange authorization code for tokens
        return self._exchange_code_for_tokens(code)
    
    def _validate_state(self, received_state):
        """Validate the OAuth state parameter"""
        expected_state = st.session_state.get('oauth_state')
        
        if expected_state and received_state != expected_state:
            st.error(f"Invalid state parameter. Possible CSRF attack.")
            return False
        elif not expected_state:
            # Session state was lost during redirect
            st.warning("Session state was lost during redirect, but continuing with authentication...")
            st.session_state.oauth_state = received_state
        
        return True
    
    def _exchange_code_for_tokens(self, code):
        """Exchange authorization code for access tokens"""
        try:
            token_data = {
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": self.redirect_uri,
                "client_id": self.client_id,
                "client_secret": self.client_secret
            }
            
            token_response = requests.post(self.token_url, data=token_data)
            
            if token_response.status_code != 200:
                st.error(f"Token exchange failed: {token_response.status_code}")
                st.error(f"Response: {token_response.text}")
                return False
            
            token_info = token_response.json()
            access_token = token_info.get("access_token")
            
            if not access_token:
                st.error("No access token received")
                return False
            
            # Get user info and store tokens
            return self._fetch_user_info_and_store_tokens(token_info, access_token)
            
        except Exception as e:
            st.error(f"Authentication failed: {str(e)}")
            return False
    
    def _fetch_user_info_and_store_tokens(self, token_info, access_token):
        """Fetch user info and store all authentication data"""
        try:
            user_response = requests.get(
                self.userinfo_url,
                headers={"Authorization": f"Bearer {access_token}"}
            )
            
            if user_response.status_code != 200:
                st.error(f"Failed to get user information: {user_response.status_code}")
                return False
            
            user_info = user_response.json()
            
            # Store all authentication data in session state
            st.session_state.user = user_info
            st.session_state.access_token = access_token
            st.session_state.id_token = token_info.get("id_token")
            st.session_state.refresh_token = token_info.get("refresh_token")
            st.session_state.authenticated = True
            
            # Clear OAuth state
            if "oauth_state" in st.session_state:
                del st.session_state.oauth_state
            
            st.success("Successfully authenticated!")
            return True
            
        except Exception as e:
            st.error(f"Failed to fetch user info: {str(e)}")
            return False
    
    def is_authenticated(self):
        """Check if user is authenticated and has valid tokens"""
        return (
            st.session_state.get("authenticated", False) and
            st.session_state.get("access_token") is not None and
            st.session_state.get("user") is not None
        )
    
    def logout(self):
        """Clear authentication state"""
        auth_vars = [
            "authenticated", "user", "access_token", 
            "id_token", "refresh_token", "oauth_state"
        ]
        
        for var in auth_vars:
            if var in st.session_state:
                del st.session_state[var]
        
        # Reset to default values
        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.access_token = None
        st.session_state.id_token = None
        st.session_state.refresh_token = None
        
        st.query_params.clear()
        st.rerun()
    
    def get_user_info(self):
        """Get current user information"""
        return st.session_state.get("user")
    
    def get_jwt_token(self):
        """Get the JWT ID token for API calls"""
        return st.session_state.get("id_token")
    
    def get_access_token(self):
        """Get the access token"""
        return st.session_state.get("access_token")
    
    def get_refresh_token(self):
        """Get the refresh token"""
        return st.session_state.get("refresh_token")


# Convenience function for easy import
def get_clerk_auth():
    """Get a ClerkAuth instance"""
    return ClerkAuth()