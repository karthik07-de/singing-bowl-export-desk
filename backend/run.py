"""Convenience launcher for the Singing Bowl Export Desk API.

Usage:
    python run.py

Equivalent to:
    uvicorn app.main:app --reload --port 8000
"""
import os

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
        reload=True,
    )
