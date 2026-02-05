#!/usr/bin/env python3
"""Test script to verify Code Review Flow setup."""

import os
import sys


def test_setup():
    """Test if the setup is correct."""
    print("🔍 Testing Code Review Flow Setup...\n")
    
    # Check API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY not set!")
        print("\nSet it with one of these methods:")
        print("  1. Create .env file: echo 'OPENAI_API_KEY=your-key' > .env")
        print("  2. Export: export OPENAI_API_KEY='your-key'")
        print("  3. Add to ~/.zshrc: echo 'export OPENAI_API_KEY=\"your-key\"' >> ~/.zshrc")
        return False
    else:
        print(f"✅ API Key found: {api_key[:10]}...{api_key[-4:]}")
    
    # Test CrewAI import
    try:
        import crewai
        version = getattr(crewai, '__version__', 'unknown')
        print(f"✅ CrewAI imported (version: {version})")
    except ImportError as e:
        print(f"❌ CrewAI not installed: {e}")
        print("\nInstall with: pip install -r requirements.txt")
        return False
    
    # Test project imports
    try:
        from code_review_flow.main import PRCodeReviewFlow
        print("✅ Project imports working")
    except ImportError as e:
        print(f"❌ Project import failed: {e}")
        print("Make sure you're in the code_review_flow directory")
        return False
    
    # Check PR file
    pr_file = "pr_file.diff"
    if os.path.exists(pr_file):
        print(f"✅ PR file found: {pr_file}")
    else:
        print(f"⚠️  PR file not found: {pr_file} (you can create one or update main.py)")
    
    print("\n" + "="*50)
    print("✅ Setup looks good!")
    print("\nNext steps:")
    print("  1. Visualize: crewai flow plot")
    print("  2. Run: crewai run")
    print("="*50)
    
    return True


if __name__ == "__main__":
    success = test_setup()
    sys.exit(0 if success else 1)
