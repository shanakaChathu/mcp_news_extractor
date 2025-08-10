import streamlit as st
import requests

# Base MCP Server URL
BASE_URL = "http://localhost:8000"

# Streamlit UI title
st.title("📰 MCP News Explorer with GPT-4 Summary")

# Health check
try:
    health = requests.get(f"{BASE_URL}/health").json()
    st.success(f"✅ Server Status: {health['message']}")
except Exception:
    st.error("❌ Cannot connect to MCP server. Make sure it's running.")
    st.stop()

# Tool list
tools_response = requests.get(f"{BASE_URL}/tools")
if tools_response.status_code == 200:
    tools = tools_response.json()["tools"]
    with st.expander("📋 Available Tools"):
        for tool in tools:
            st.write(f"**{tool['name']}**: {tool['description']}")
else:
    st.error("Could not fetch available tools from the server.")

# Topic input
topic = st.text_input("Enter topic:", value="artificial intelligence")
page_size = st.slider("Number of articles:", min_value=1, max_value=10, value=5)

# Fetch button
if st.button("🔍 Get News"):
    if not topic.strip():
        st.warning("Please enter a topic.")
    else:
        with st.spinner("Fetching headlines and summarizing with GPT-4..."):
            response = requests.post(
                f"{BASE_URL}/get_top_headlines_summary",
                json={"topic": topic, "page_size": page_size}
            )
            
            if response.status_code == 200:
                result = response.json()
                
                st.subheader(f"📰 Top Headlines for '{result['topic']}'")
                for i, headline in enumerate(result["headlines"], 1):
                    st.write(f"{i}. {headline}")
                
                st.subheader("📝 GPT-4 Summary")
                st.write(result["summary"])
            else:
                st.error(f"Error fetching news: {response.status_code} - {response.text}")
