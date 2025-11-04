"""
Streamlit OIDC Authentication Demo

A clean example of implementing Clerk OIDC authentication in Streamlit.
"""

import streamlit as st
from auth import get_clerk_auth
from ui_components import render_login_screen, render_authenticated_app


def main():
    """Main application entry point"""
    st.set_page_config(
        page_title="Streamlit OIDC Demo", 
        page_icon="🔐",
        layout="wide"
    )
    
    # Initialize authentication
    auth = get_clerk_auth()
    
    # Handle OAuth callback
    if not auth.is_authenticated():
        if auth.handle_callback():
            st.rerun()
    
    # Render appropriate screen
    if auth.is_authenticated():
        render_authenticated_app(auth)
    else:
        render_login_screen(auth)


if __name__ == "__main__":
    main()