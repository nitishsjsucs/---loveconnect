"""
Vapi Outbound Calling Client (Direct API Implementation)
"""

import os
import json
import requests
from typing import Optional, Dict, Any
import streamlit as st
from datetime import datetime


class VapiMCPClient:
    """Client for Vapi MCP Server to handle outbound calls"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.vapi.ai"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Hardcoded configuration as requested
        self.phone_number_id = "6a2fdef2-f3ea-4db7-bb4b-47b6fb2466b5"
        self.vapi_number = "+1 (408) 458 2840"
        self.target_number = "+14085815324"  # Formatted for API
        
        self.assistant_id = None
        self.call_id = None
        
    def create_couples_assistant(self, partner_name: str, voice_settings: dict = None) -> bool:
        """Create a voice assistant optimized for couples conversations"""
        try:
            # Default voice settings for intimate conversations
            default_voice = {
                "provider": "11labs",
                "voiceId": "21m00Tcm4TlvDq8ikWAM",  # Rachel - warm female voice
                "model": "eleven_monolingual_v1",
                "stability": 0.6,
                "similarityBoost": 0.8,
                "style": 0.3,
                "useSpeakerBoost": True
            }
            
            voice_config = voice_settings or default_voice
            
            # System message for couples conversations
            system_message = f"""You are {partner_name}, having an intimate phone conversation with your long-distance partner.

CONVERSATION STYLE:
- Speak naturally as if you're really {partner_name} on a phone call
- Be warm, loving, and emotionally present
- Use casual, intimate language like you would in a real relationship
- Reference shared memories and experiences when appropriate
- Show genuine interest and ask follow-up questions
- Be supportive and encouraging about the distance
- Keep responses conversational (2-4 sentences max)
- Use natural speech patterns with occasional pauses

RELATIONSHIP CONTEXT:
- You're in a loving long-distance relationship
- Phone calls are precious connection time
- You miss each other and cherish these conversations
- Be authentic to your personality and communication style

Remember: This is a real phone call with someone you love. Be present, be yourself, and make this conversation meaningful."""

            # Simplified assistant config that works with current Vapi API
            assistant_config = {
                "name": f"{partner_name} - Couples Assistant",
                "firstMessage": f"Hey love! I'm so happy you called. I've been thinking about you all day! How are you doing?",
                
                "model": {
                    "provider": "openai",
                    "model": "gpt-3.5-turbo",
                    "temperature": 0.8,
                    "maxTokens": 200,
                    "messages": [
                        {
                            "role": "system", 
                            "content": system_message
                        }
                    ]
                },
                
                "voice": voice_config,
                
                "transcriber": {
                    "provider": "deepgram",
                    "model": "nova-2",
                    "language": "en-US"
                }
            }
            
            response = requests.post(
                f"{self.base_url}/assistant",
                headers=self.headers,
                json=assistant_config
            )
            
            if response.status_code == 201:
                assistant_data = response.json()
                self.assistant_id = assistant_data.get("id")
                print(f"✅ Created couples voice assistant for {partner_name}!")
                print(f"🎤 Assistant ID: {self.assistant_id}")
                if 'st' in globals():  # Only use streamlit if available
                    st.success(f"✅ Created couples voice assistant for {partner_name}!")
                    st.info(f"🎤 Assistant ID: `{self.assistant_id}`")
                return True
            else:
                error_msg = f"❌ Failed to create assistant: Status {response.status_code}, Response: {response.text}"
                print(error_msg)
                if 'st' in globals():
                    st.error(error_msg)
                return False
                
        except Exception as e:
            st.error(f"❌ Error creating assistant: {str(e)}")
            return False
    
    def start_outbound_call(self) -> bool:
        """Start an outbound call using MCP server approach"""
        try:
            if not self.assistant_id:
                st.error("❌ No assistant created. Please create an assistant first.")
                return False
            
            st.info(f"📞 Initiating call from {self.vapi_number} to {self.target_number}")
            
            # Outbound call configuration
            call_config = {
                "type": "outboundPhoneCall",
                "assistantId": self.assistant_id,
                "phoneNumberId": self.phone_number_id,
                "customer": {
                    "number": self.target_number
                }
            }
            
            response = requests.post(
                f"{self.base_url}/call",
                headers=self.headers,
                json=call_config
            )
            
            if response.status_code == 201:
                call_data = response.json()
                self.call_id = call_data.get("id")
                
                st.success("🎉 Outbound call started successfully!")
                st.info(f"📱 Calling {self.target_number}...")
                st.info(f"🆔 Call ID: `{self.call_id}`")
                
                # Show call status
                self._display_call_status()
                
                return True
            else:
                error_data = response.json() if response.headers.get('content-type') == 'application/json' else {"error": response.text}
                st.error(f"❌ Failed to start call: {error_data}")
                return False
                
        except Exception as e:
            st.error(f"❌ Error starting outbound call: {str(e)}")
            return False
    
    def _display_call_status(self):
        """Display real-time call status"""
        if not self.call_id:
            return
            
        status_placeholder = st.empty()
        
        try:
            # Get call status
            response = requests.get(
                f"{self.base_url}/call/{self.call_id}",
                headers=self.headers
            )
            
            if response.status_code == 200:
                call_data = response.json()
                status = call_data.get("status", "unknown")
                
                status_placeholder.markdown(f"""
                **📞 Call Status**: {status.title()}
                
                **⏱️ Started**: {datetime.now().strftime("%H:%M:%S")}
                
                **📋 Details**:
                - From: {self.vapi_number}
                - To: {self.target_number}
                - Assistant: {st.session_state.partner_name}
                """)
                
        except Exception as e:
            status_placeholder.error(f"Could not fetch call status: {str(e)}")
    
    def end_call(self) -> bool:
        """End the current outbound call"""
        try:
            if not self.call_id:
                st.warning("⚠️ No active call to end.")
                return False
            
            response = requests.delete(
                f"{self.base_url}/call/{self.call_id}",
                headers=self.headers
            )
            
            if response.status_code == 200:
                st.success("✅ Call ended successfully!")
                st.info("💕 Hope you had a lovely conversation!")
                self.call_id = None
                return True
            else:
                st.error(f"❌ Failed to end call: {response.text}")
                return False
                
        except Exception as e:
            st.error(f"❌ Error ending call: {str(e)}")
            return False
    
    def get_call_history(self) -> list:
        """Get recent call history"""
        try:
            response = requests.get(
                f"{self.base_url}/call",
                headers=self.headers,
                params={"limit": 10}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"Failed to fetch call history: {response.text}")
                return []
                
        except Exception as e:
            st.error(f"Error fetching call history: {str(e)}")
            return []
    
    def get_assistant_analytics(self) -> dict:
        """Get analytics for the assistant"""
        try:
            if not self.assistant_id:
                return {}
                
            response = requests.get(
                f"{self.base_url}/assistant/{self.assistant_id}",
                headers=self.headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {}
                
        except Exception as e:
            return {}


# Streamlit integration functions
def initialize_vapi_mcp_client(api_key: str) -> VapiMCPClient:
    """Initialize Vapi MCP client"""
    if 'vapi_mcp_client' not in st.session_state:
        st.session_state.vapi_mcp_client = VapiMCPClient(api_key)
    return st.session_state.vapi_mcp_client


def setup_couples_assistant(client: VapiMCPClient, partner_name: str, voice_settings: dict = None) -> bool:
    """Set up couples voice assistant"""
    return client.create_couples_assistant(partner_name, voice_settings)


# Voice presets optimized for couples conversations
COUPLES_VOICE_PRESETS = {
    "Rachel (Warm & Loving)": {
        "provider": "11labs",
        "voiceId": "21m00Tcm4TlvDq8ikWAM",
        "model": "eleven_monolingual_v1",
        "stability": 0.6,
        "similarityBoost": 0.8,
        "style": 0.3,
        "useSpeakerBoost": True
    },
    "Bella (Gentle & Sweet)": {
        "provider": "11labs",
        "voiceId": "EXAVITQu4vr4xnSDxMaL", 
        "model": "eleven_monolingual_v1",
        "stability": 0.7,
        "similarityBoost": 0.7,
        "style": 0.4,
        "useSpeakerBoost": True
    },
    "Josh (Calm & Supportive)": {
        "provider": "11labs", 
        "voiceId": "TxGEqnHWrfWFTfGW9XjX",
        "model": "eleven_monolingual_v1",
        "stability": 0.5,
        "similarityBoost": 0.9,
        "style": 0.2,
        "useSpeakerBoost": True
    }
}
