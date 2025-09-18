"""
Setup script for Long Distance Couples Voice Assistant App
"""

import os
import sys
import subprocess

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def create_env_file():
    """Create .env file if it doesn't exist"""
    if not os.path.exists(".env"):
        print("Creating .env file...")
        with open(".env", "w") as f:
            f.write("""# API Keys for Long Distance Couples App
OPENAI_API_KEY=your_openai_api_key_here
LANGCHAIN_API_KEY=your_langchain_api_key_here
VAPI_API_KEY=your_vapi_api_key_here
LANGCHAIN_TRACING_V2=true
""")
        print("✅ Created .env file. Please add your API keys!")
    else:
        print("✅ .env file already exists")

def check_directories():
    """Ensure required directories exist"""
    directories = ["chats"]
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created {directory} directory")
        else:
            print(f"✅ {directory} directory exists")

def main():
    """Main setup function"""
    print("🚀 Setting up Long Distance Couples Voice Assistant App...")
    print("=" * 60)
    
    # Check and create directories
    check_directories()
    
    # Create .env file
    create_env_file()
    
    # Install requirements
    if install_requirements():
        print("\n" + "=" * 60)
        print("🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Add your API keys to the .env file")
        print("2. Add your WhatsApp chat exports to the 'chats' directory")
        print("3. Run the app with: streamlit run app.py")
        print("\n💕 Enjoy staying connected with your partner!")
    else:
        print("\n❌ Setup failed. Please check the error messages above.")

if __name__ == "__main__":
    main()
