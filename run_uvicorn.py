import uvicorn
import os
if __name__ == "__main__":

    
    # Get the port from Render's environment variable, default to 8000 for local development
    port = int(os.environ.get("PORT", 8000))
    
    uvicorn.run("app.main:app", host="127.0.0.1", port=port)
    