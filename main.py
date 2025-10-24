from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import uuid
from pathlib import Path
import traceback

app = FastAPI()

# Get absolute paths
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
SCENES_DIR = STATIC_DIR / "scenes"
VIEWER_HTML = STATIC_DIR / "viewer.html"

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories
SCENES_DIR.mkdir(parents=True, exist_ok=True)

# Check if viewer.html exists
if not VIEWER_HTML.exists():
    print(f"ERROR: viewer.html not found at {VIEWER_HTML}")
else:
    print(f"✓ viewer.html found at {VIEWER_HTML}")

# Mount static files
try:
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
    print(f"✓ Static files mounted from {STATIC_DIR}")
except Exception as e:
    print(f"✗ Failed to mount static files: {e}")

@app.post("/api/upload")
async def upload_scene(file: UploadFile = File(...)):
    """Upload a GLB scene file"""
    try:
        print(f"📤 Receiving upload: {file.filename}, content_type: {file.content_type}")
        
        scene_id = str(uuid.uuid4())[:8]
        file_path = SCENES_DIR / f"{scene_id}.glb"
        
        # Save file
        content = await file.read()
        print(f"📦 Read {len(content)} bytes")
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        print(f"✓ Uploaded scene: {scene_id}, saved to {file_path}")
        
        # Get the current ngrok URL dynamically or use environment variable
        base_url = "https://undecayed-seminally-corrina.ngrok-free.dev"
        
        return {
            "id": scene_id,
            "url": f"{base_url}/viewer/{scene_id}",
            "message": "Upload successful",
            "file_size": len(content)
        }
    except Exception as e:
        error_msg = f"Upload error: {str(e)}\n{traceback.format_exc()}"
        print(f"✗ {error_msg}")
        raise HTTPException(status_code=500, detail=error_msg)

@app.get("/viewer/{scene_id}")
async def viewer(scene_id: str):
    """Serve the viewer HTML"""
    try:
        print(f"🖥️  Viewer requested for scene: {scene_id}")
        
        if not VIEWER_HTML.exists():
            error_msg = f"viewer.html not found at {VIEWER_HTML}"
            print(f"✗ {error_msg}")
            raise HTTPException(status_code=500, detail=error_msg)
        
        # Check if GLB file exists
        glb_path = SCENES_DIR / f"{scene_id}.glb"
        if not glb_path.exists():
            error_msg = f"Scene {scene_id}.glb not found"
            print(f"✗ {error_msg}")
            raise HTTPException(status_code=404, detail=error_msg)
        
        # Read viewer HTML
        with open(VIEWER_HTML, "r", encoding="utf-8") as f:
            html = f.read()
        
        # Replace scene ID placeholder
        html = html.replace("{{SCENE_ID}}", scene_id)
        
        print(f"✓ Serving viewer for scene: {scene_id}")
        return HTMLResponse(content=html)
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = f"Viewer error: {str(e)}\n{traceback.format_exc()}"
        print(f"✗ {error_msg}")
        raise HTTPException(status_code=500, detail=error_msg)

@app.get("/api/scenes/{scene_id}.glb")
async def get_scene(scene_id: str):
    """Serve GLB files"""
    try:
        print(f"📥 GLB requested: {scene_id}")
        file_path = SCENES_DIR / f"{scene_id}.glb"
        
        if file_path.exists():
            print(f"✓ Serving GLB: {file_path}")
            return FileResponse(
                str(file_path), 
                media_type="model/gltf-binary",
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Content-Disposition": f"inline; filename={scene_id}.glb"
                }
            )
        
        error_msg = f"Scene {scene_id}.glb not found"
        print(f"✗ {error_msg}")
        raise HTTPException(status_code=404, detail=error_msg)
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = f"Error serving GLB: {str(e)}\n{traceback.format_exc()}"
        print(f"✗ {error_msg}")
        raise HTTPException(status_code=500, detail=error_msg)

@app.get("/")
async def root():
    return {
        "status": "BlendView Backend Running", 
        "version": "1.0.0",
        "static_dir": str(STATIC_DIR),
        "viewer_exists": VIEWER_HTML.exists(),
        "scenes_dir": str(SCENES_DIR)
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.get("/docs")
async def docs():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    print(f"\n{'='*50}")
    print(f"🚀 Starting BlendView Backend Server")
    print(f"{'='*50}")
    print(f"📁 Base directory: {BASE_DIR}")
    print(f"📁 Static directory: {STATIC_DIR}")
    print(f"📁 Scenes directory: {SCENES_DIR}")
    print(f"📄 Viewer HTML: {VIEWER_HTML}")
    print(f"{'='*50}\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)