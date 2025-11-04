"""
UI Components for Streamlit Authentication App

This module contains reusable UI components for the authentication demo.
"""

import streamlit as st
import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
API_BASE_URL = os.getenv("API_BASE_URL", "https://api-dev.whattrivia.com/v1")


def render_login_screen(auth):
    """Render the login screen"""
    st.header("This app is private.")
    st.subheader("Please log in.")
    
    if st.button("Log in with Clerk", type="primary"):
        auth_url = auth.get_auth_url()
        st.markdown(f'<meta http-equiv="refresh" content="0; url={auth_url}">', unsafe_allow_html=True)
        st.write("Redirecting to login...")


def render_user_profile(user_info):
    """Render user profile information"""
    if not user_info:
        return
    
    st.subheader("Your Profile")
    col1, col2 = st.columns([1, 3])
    
    with col1:
        if "picture" in user_info:
            st.image(user_info["picture"], width=100)
    
    with col2:
        st.write(f"**Name:** {user_info.get('name', 'N/A')}")
        st.write(f"**Email:** {user_info.get('email', 'N/A')}")
        st.write(f"**User ID:** {user_info.get('sub', 'N/A')}")


def render_jwt_section(jwt_token):
    """Render the JWT token section"""
    st.divider()
    st.subheader("🔑 JWT Token for API Calls")
    
    if jwt_token:
        st.success("JWT ID Token (use this for API authentication):")
        st.code(jwt_token, language="text")
        
        if st.button("📋 Copy JWT to Clipboard", help="Copy JWT token to clipboard"):
            st.write("JWT copied! (Use browser dev tools to actually copy)")
    else:
        st.warning("No JWT ID token available")


def render_access_token_section(access_token):
    """Render the access token section"""
    if access_token:
        with st.expander("🔧 Access Token (for Clerk API calls)"):
            st.code(access_token, language="text")


def render_api_example():
    """Render the API usage example"""
    st.subheader("🌐 Example API Call")
    st.write("Use the JWT token above in your API requests like this:")
    st.code("""
# Example API call with JWT
import requests

headers = {
    "Authorization": f"Bearer {jwt_token}",
    "Content-Type": "application/json"
}

response = requests.get("https://your-api.com/protected-endpoint", headers=headers)
    """, language="python")


def test_api_call(jwt_token):
    """Test API call to the configured API base URL"""
    if not jwt_token:
        st.error("No JWT token available for API call")
        return
    
    st.subheader("🔌 Live API Test")
    st.write(f"Testing API call to: `{API_BASE_URL}/events?status[]=COMPLETE`")
    
    if st.button("🚀 Test API Call", type="primary"):
        with st.spinner("Making API request..."):
            try:
                headers = {
                    "Authorization": f"Bearer {jwt_token}",
                    "Content-Type": "application/json"
                }
                
                response = requests.get(f"{API_BASE_URL}/events?status[]=COMPLETE", headers=headers)
                
                st.write(f"**Status Code:** {response.status_code}")
                
                if response.status_code == 200:
                    st.success("✅ API call successful!")
                    
                    # Display response headers
                    with st.expander("📋 Response Headers"):
                        st.json(dict(response.headers))
                    
                    # Display response body
                    st.subheader("📄 Events:")
                    try:
                        response_json = response.json()
                        
                        # Check if we have events data
                        if isinstance(response_json, list):
                            events = response_json
                        elif isinstance(response_json, dict) and 'events' in response_json:
                            events = response_json['events']
                        elif isinstance(response_json, dict) and 'data' in response_json:
                            events = response_json['data']
                        else:
                            events = [response_json] if response_json else []
                        
                        if events:
                            # Create table data
                            table_data = []
                            for event in events:
                                table_data.append({
                                    'Name': event.get('name', 'N/A'),
                                    'Event Date Time': event.get('dateTimeStart', 'N/A'),
                                    'Status': event.get('status', 'N/A'),
                                    'Google Doc URL': event.get('googleDocURL', 'N/A')
                                })
                            
                            # Display as table
                            st.dataframe(table_data, use_container_width=True)
                            st.write(f"📊 **Total Events:** {len(events)}")
                        else:
                            st.info("No events found in response")
                        
                        # Show raw JSON in expandable section
                        with st.expander("🔍 Raw JSON Response"):
                            st.code(json.dumps(response_json, indent=2), language="json")
                    except json.JSONDecodeError:
                        st.text("Response is not JSON:")
                        st.code(response.text)
                        
                elif response.status_code == 401:
                    st.error("🚫 Unauthorized - JWT token may be invalid or expired")
                    st.code(response.text)
                elif response.status_code == 403:
                    st.error("🚫 Forbidden - You don't have permission to access this resource")
                    st.code(response.text)
                elif response.status_code == 404:
                    st.error("❓ Not Found - The endpoint doesn't exist")
                    st.code(response.text)
                else:
                    st.error(f"❌ API call failed with status {response.status_code}")
                    st.code(response.text)
                    
            except requests.exceptions.RequestException as e:
                st.error(f"🔥 Request failed: {str(e)}")
            except Exception as e:
                st.error(f"💥 Unexpected error: {str(e)}")


def render_user_metadata(user_info):
    """Render user metadata including public metadata"""
    if not user_info:
        return
    
    # Display public metadata if available
    if "public_metadata" in user_info:
        st.subheader("🏷️ Public Metadata")
        st.json(user_info["public_metadata"])
    
    # Display all user info in expandable section
    with st.expander("🔍 Full User Object"):
        st.json(user_info)


def render_protected_content():
    """Render the main protected content area"""
    st.divider()
    st.subheader("Protected Content")
    st.write("This content is only visible to authenticated users!")
    
    # Add your main app content here
    st.info("🎉 You can now add your main application content here!")


def render_authenticated_app(auth):
    """Render the full authenticated application"""
    st.title("Welcome to the Protected App! 🎉")
    
    # User profile
    user_info = auth.get_user_info()
    render_user_profile(user_info)
    
    # User metadata section
    render_user_metadata(user_info)
    
    # JWT token section
    jwt_token = auth.get_jwt_token()
    render_jwt_section(jwt_token)
    
    # Access token section
    access_token = auth.get_access_token()
    render_access_token_section(access_token)
    
    # Live API test
    test_api_call(jwt_token)
    
    # Logout button
    if st.button("Logout", type="secondary"):
        auth.logout()
    
    # Protected content
    render_protected_content()
    
    # API example
    render_api_example()