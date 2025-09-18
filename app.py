"""
Long Distance Couples Voice Assistant App
A minimal Streamlit app for voice conversations with AI partner
"""

import os
import streamlit as st
from dotenv import load_dotenv
from partner_rag import PartnerRAG, initialize_rag_system, load_chat_history
from vapi_mcp_client import VapiMCPClient, initialize_vapi_mcp_client, COUPLES_VOICE_PRESETS
import time

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(
    page_title="💕 Couples Voice Assistant",
    page_icon="💕",
    layout="centered",
    initial_sidebar_state="collapsed"
)


def main():
    # Main header
    st.title("💕 Long Distance Love")
    st.markdown("Stay connected with your partner through AI-powered voice conversations")
    
    # Initialize session state
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'partner_name' not in st.session_state:
        st.session_state.partner_name = ""
    if 'setup_complete' not in st.session_state:
        st.session_state.setup_complete = False
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Setup")
        
        # Debug info
        if st.session_state.get('setup_complete', False):
            st.success("✅ Setup Complete")
            if st.session_state.get('chat_loaded', False):
                st.success("✅ Chat History Loaded")
            else:
                st.warning("⚠️ Chat History Not Loaded")
        
        # API Keys section
        st.subheader("🔑 API Keys")
        openai_key = st.text_input("OpenAI API Key", type="password", value=os.getenv("OPENAI_API_KEY", ""))
        vapi_key = st.text_input("Vapi API Key", type="password", value=os.getenv("VAPI_API_KEY", ""))
        
        # Partner configuration
        st.subheader("💖 Partner Settings")
        partner_name = st.text_input("Partner's Name", value=st.session_state.partner_name)
        
        # Voice settings
        st.subheader("🎤 Voice Settings")
        selected_voice = st.selectbox("Choose Voice", list(COUPLES_VOICE_PRESETS.keys()))
        
        # Chat upload
        st.subheader("💬 Chat History")
        uploaded_files = st.file_uploader(
            "Upload WhatsApp Chat Files (.txt)",
            type=['txt'],
            accept_multiple_files=True
        )
        
        # Setup button
        if st.button("🚀 Setup Assistant", type="primary"):
            if not openai_key or not vapi_key or not partner_name:
                st.error("Please provide all required information!")
            else:
                setup_assistant(openai_key, vapi_key, partner_name, selected_voice, uploaded_files)
    
    # Main content area
    if not st.session_state.setup_complete:
        show_welcome_screen()
    else:
        show_chat_interface()

def setup_assistant(openai_key, vapi_key, partner_name, selected_voice, uploaded_files):
    """Set up the voice assistant and RAG system"""
    with st.spinner(f"Setting up {partner_name}'s voice assistant..."):
        try:
            # Set environment variables
            os.environ["OPENAI_API_KEY"] = openai_key
            
            # Save uploaded chat files
            if uploaded_files:
                for uploaded_file in uploaded_files:
                    with open(f"chats/{uploaded_file.name}", "wb") as f:
                        f.write(uploaded_file.getbuffer())
            
            # Initialize RAG system
            rag_system = initialize_rag_system(partner_name)
            chat_loaded = load_chat_history(rag_system, "chats")
            
            if chat_loaded:
                st.success("✅ Chat history loaded successfully!")
                
                # Initialize Vapi MCP client
                vapi_client = initialize_vapi_mcp_client(vapi_key)
                voice_settings = COUPLES_VOICE_PRESETS[selected_voice]
                
                if vapi_client.create_couples_assistant(partner_name, voice_settings):
                    st.success(f"✅ {partner_name}'s voice assistant created!")
                    
                    # Update session state
                    st.session_state.partner_name = partner_name
                    st.session_state.setup_complete = True
                    st.session_state.chat_loaded = True
                    st.rerun()
                else:
                    st.error("Failed to create voice assistant")
            else:
                st.error("Failed to load chat history. Please check your chat files.")
                
        except Exception as e:
            st.error(f"Setup failed: {str(e)}")

def show_welcome_screen():
    """Show welcome screen when not set up"""
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    
    st.markdown("""
    ## Welcome to Long Distance Love! 💕
    
    This app helps you stay connected with your partner through AI-powered voice conversations that understand your relationship context.
    
    ### How it works:
    1. **Upload your chat history** - Add WhatsApp chat exports (.txt files)
    2. **Configure your partner** - Set their name and voice preferences  
    3. **Add API keys** - OpenAI for intelligence, Vapi for voice
    4. **Start talking!** - Have natural conversations with context from your real chats
    
    ### Features:
    - 🎤 **Natural voice conversations** with your partner's AI
    - 💭 **Context-aware responses** based on your actual chat history
    - 💕 **Relationship-specific** replies that understand your dynamic
    - 🌍 **Long-distance friendly** - bridge the gap with technology
    
    **Get started by configuring your settings in the sidebar! →**
    """)
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_chat_interface():
    """Show the main chat interface"""
    partner_name = st.session_state.partner_name
    
    # Status indicator
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.success(f"🟢 Connected to {partner_name}")
    
    # Voice call controls
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("📞 Call Partner", type="primary", use_container_width=True):
            start_outbound_call()
    
    with col2:
        if st.button("💬 Text Chat", use_container_width=True):
            st.session_state.show_text_chat = not st.session_state.get('show_text_chat', False)
    
    with col3:
        if st.button("🔚 End Call", use_container_width=True):
            end_outbound_call()
    
    # Text chat interface (optional)
    if st.session_state.get('show_text_chat', False):
        show_text_chat_interface()
    
    # Call status and history
    show_call_status()
    
    # Conversation history
    show_conversation_history()

def start_outbound_call():
    """Start an outbound call to the partner"""
    if 'vapi_mcp_client' in st.session_state:
        vapi_client = st.session_state.vapi_mcp_client
        if vapi_client.start_outbound_call():
            st.success(f"📞 Calling your partner now!")
            st.balloons()
            st.info("💕 Your phone should ring shortly with a call from your AI partner!")
        else:
            st.error("❌ Failed to start outbound call")
    else:
        st.error("❌ Vapi client not initialized. Please run setup first.")

def end_outbound_call():
    """End the current outbound call"""
    if 'vapi_mcp_client' in st.session_state:
        vapi_client = st.session_state.vapi_mcp_client
        if vapi_client.end_call():
            st.success("✅ Call ended. Miss you already! 💕")
        else:
            st.warning("⚠️ No active call to end")
    else:
        st.error("❌ Vapi client not initialized")

def show_text_chat_interface():
    """Show text chat interface for testing"""
    st.subheader("💬 Text Chat (Testing)")
    
    # Chat input
    user_message = st.text_input("Type a message:", key="text_input", placeholder="Say hello to your partner...")
    
    if st.button("Send", type="primary") and user_message:
        # Add user message to history
        st.session_state.conversation_history.append({
            "role": "user",
            "message": user_message,
            "timestamp": time.time()
        })
        
        # Generate partner response using RAG
        if 'rag_system' in st.session_state and st.session_state.get('chat_loaded', False):
            rag_system = st.session_state.rag_system
            partner_response = rag_system.get_response(user_message)
            
            # Add partner response to history
            st.session_state.conversation_history.append({
                "role": "partner",
                "message": partner_response,
                "timestamp": time.time()
            })
        else:
            # Fallback response if RAG not loaded
            st.session_state.conversation_history.append({
                "role": "partner",
                "message": "I'm sorry, I need the chat history to be loaded first to respond authentically. Please set up the assistant properly.",
                "timestamp": time.time()
            })
        
        st.rerun()

def show_conversation_history():
    """Display conversation history"""
    if st.session_state.conversation_history:
        st.subheader("💕 Recent Conversations")
        
        for msg in st.session_state.conversation_history[-10:]:  # Show last 10 messages
            if msg["role"] == "user":
                st.info(f"**You:** {msg['message']}")
            else:
                st.success(f"**{st.session_state.partner_name}:** {msg['message']}")

def show_call_status():
    """Show call status and history"""
    if 'vapi_mcp_client' in st.session_state:
        vapi_client = st.session_state.vapi_mcp_client
        
        # Show current call status
        if vapi_client.call_id:
            st.markdown("### 📞 Active Call")
            st.success("✅ Call in progress")
            st.info(f"📱 Calling: +1 (408) 581 5324")
            st.info(f"🎤 Assistant: {st.session_state.partner_name}")
        
        # Show call history button
        if st.button("📋 View Call History"):
            call_history = vapi_client.get_call_history()
            if call_history:
                st.markdown("### 📞 Recent Calls")
                for call in call_history[:5]:  # Show last 5 calls
                    status = call.get('status', 'unknown')
                    created_at = call.get('createdAt', 'unknown')
                    st.markdown(f"- **{status.title()}** call at {created_at}")
            else:
                st.info("No call history available")

if __name__ == "__main__":
    main()
