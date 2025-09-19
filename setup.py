"""
Setup script for Financial Document Q&A Assistant
"""

import subprocess
import sys
import os


def install_requirements():
    """Install required packages."""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False


def check_ollama():
    """Check if Ollama is installed and running."""
    print("Checking Ollama installation...")
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama is running!")
            models = response.json().get('models', [])
            if models:
                print(f"Available models: {[m['name'] for m in models]}")
            else:
                print("⚠️ No models found. Please run: ollama pull llama2")
            return True
        else:
            print("❌ Ollama is not responding properly")
            return False
    except Exception as e:
        print(f"❌ Ollama is not running or not installed: {e}")
        print("Please install Ollama from https://ollama.ai/ and run: ollama serve")
        return False


def main():
    """Main setup function."""
    print("🚀 Setting up Financial Document Q&A Assistant...")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python version: {sys.version}")
    
    # Install requirements
    if not install_requirements():
        sys.exit(1)
    
    # Check Ollama
    ollama_ok = check_ollama()
    
    print("\n" + "=" * 50)
    print("🎉 Setup completed!")
    
    if ollama_ok:
        print("\n✅ Everything is ready! Run the application with:")
        print("   streamlit run app.py")
    else:
        print("\n⚠️ Setup completed but Ollama needs attention:")
        print("   1. Install Ollama: https://ollama.ai/")
        print("   2. Start Ollama: ollama serve")
        print("   3. Pull a model: ollama pull llama2")
        print("   4. Run the app: streamlit run app.py")


if __name__ == "__main__":
    main()
