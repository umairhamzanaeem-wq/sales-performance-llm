#!/usr/bin/env python3
"""
Start script for Sales Analysis API
"""

import os
import uvicorn
from dotenv import load_dotenv

def setup_environment():
    """Setup environment variables"""
    # Set Cohere API key
    os.environ["COHERE_API_KEY"] = "hvypPIVq5SwEREaokZPV5JjLbEhVCKpZtNyVvlrf"
    
    # Load any additional environment variables from .env file
    load_dotenv()
    
    print("✅ Environment configured")
    print("🤖 Using Cohere AI for LLM analysis")

def main():
    """Main function to start the server"""
    print("🚀 Starting Sales Analysis API Server")
    print("=" * 50)
    
    # Setup environment
    setup_environment()
    
    # Start the server
    print("\n🌐 Starting server on http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Interactive Testing: http://localhost:8000/redoc")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 50)
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()
