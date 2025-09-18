"""
Test script to verify the setup is working correctly
"""

import os
import sys
from dotenv import load_dotenv

def test_imports():
    """Test that all required packages can be imported"""
    print("🧪 Testing imports...")
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        from langchain_openai import ChatOpenAI, OpenAIEmbeddings
        print("✅ LangChain OpenAI imported successfully")
    except ImportError as e:
        print(f"❌ LangChain OpenAI import failed: {e}")
        return False
    
    try:
        from langchain_chroma import Chroma
        print("✅ LangChain Chroma imported successfully")
    except ImportError as e:
        print(f"❌ LangChain Chroma import failed: {e}")
        return False
    
    try:
        from partner_rag import PartnerRAG
        print("✅ Partner RAG module imported successfully")
    except ImportError as e:
        print(f"❌ Partner RAG import failed: {e}")
        return False
    
    try:
        from vapi_integration import VapiVoiceAgent
        print("✅ Vapi integration imported successfully")
    except ImportError as e:
        print(f"❌ Vapi integration import failed: {e}")
        return False
    
    return True

def test_env_setup():
    """Test environment variable setup"""
    print("\n🔧 Testing environment setup...")
    
    load_dotenv()
    
    if os.path.exists(".env"):
        print("✅ .env file found")
        
        # Check for API keys (don't print actual values for security)
        openai_key = os.getenv("OPENAI_API_KEY")
        vapi_key = os.getenv("VAPI_API_KEY")
        
        if openai_key and openai_key != "your_openai_api_key_here":
            print("✅ OpenAI API key configured")
        else:
            print("⚠️  OpenAI API key not configured - add it to .env file")
        
        if vapi_key and vapi_key != "your_vapi_api_key_here":
            print("✅ Vapi API key configured")
        else:
            print("⚠️  Vapi API key not configured - add it to .env file")
    
    else:
        print("⚠️  .env file not found - copy .env.example to .env and add your API keys")
    
    return True

def test_rag_initialization():
    """Test RAG system initialization"""
    print("\n🤖 Testing RAG system...")
    
    try:
        # Set a dummy API key for testing (won't make actual API calls)
        os.environ["OPENAI_API_KEY"] = "test-key-for-initialization"
        
        from partner_rag import PartnerRAG
        rag = PartnerRAG("TestPartner")
        print("✅ RAG system initialized successfully")
        return True
    except Exception as e:
        print(f"❌ RAG system initialization failed: {e}")
        return False

def test_chat_directory():
    """Test chat directory setup"""
    print("\n📁 Testing chat directory...")
    
    if os.path.exists("chats"):
        print("✅ Chats directory exists")
        
        chat_files = [f for f in os.listdir("chats") if f.endswith(".txt")]
        if chat_files:
            print(f"✅ Found {len(chat_files)} chat file(s): {', '.join(chat_files)}")
        else:
            print("⚠️  No chat files found - add your WhatsApp exports to the chats/ directory")
    else:
        print("❌ Chats directory not found")
        return False
    
    return True

def main():
    """Run all tests"""
    print("🚀 Running setup verification tests...")
    print("=" * 50)
    
    all_passed = True
    
    # Run tests
    all_passed &= test_imports()
    all_passed &= test_env_setup()
    all_passed &= test_rag_initialization()
    all_passed &= test_chat_directory()
    
    print("\n" + "=" * 50)
    
    if all_passed:
        print("🎉 All tests passed! Setup is working correctly.")
        print("\nNext steps:")
        print("1. Add your API keys to the .env file")
        print("2. Add WhatsApp chat exports to the chats/ directory")
        print("3. Run the app: streamlit run app.py")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
