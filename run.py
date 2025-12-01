try:
    import uvicorn
except ModuleNotFoundError:
    import sys
    sys.stderr.write(
        "Error: 'uvicorn' is not installed in the active Python environment.\n"
        "-> Activate your virtualenv (e.g. `source venv/bin/activate`) or install deps:\n"
        "   pip install -r requirements.txt\n"
        "-> Or run with the project's venv python: `./venv/bin/python run.py`\n"
    )
    raise

from app.main import app

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )