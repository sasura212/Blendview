import bpy
import os
import tempfile
import webbrowser
from bpy.types import Operator

# Try to import requests
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    import urllib.request
    import json
    HAS_REQUESTS = False


class BLENDVIEW_OT_publish(Operator):
    """Export scene and publish to BlendView"""
    bl_idname = "blendview.publish"
    bl_label = "Publish to BlendView"
    bl_options = {'REGISTER'}

    def execute(self, context):
        settings = context.scene.blendview_settings
        backend_url = settings.backend_url.rstrip('/')
        
        # Create temporary file for GLB export
        with tempfile.NamedTemporaryFile(delete=False, suffix='.glb') as tmp_file:
            glb_path = tmp_file.name
        
        try:
            # Export scene as GLB
            self.report({'INFO'}, "Exporting scene as GLB...")
            bpy.ops.export_scene.gltf(
                filepath=glb_path,
                export_format='GLB',
                export_apply=True,
                export_lights=True,
                export_cameras=True,
                use_selection=False
            )
            
            # Upload to backend
            self.report({'INFO'}, "Uploading to BlendView backend...")
            
            if HAS_REQUESTS:
                response = self._upload_with_requests(backend_url, glb_path)
            else:
                response = self._upload_with_urllib(backend_url, glb_path)
            
            if response and isinstance(response, dict):
                scene_id = response.get('id')
                viewer_url = response.get('url')
                
                if not viewer_url:
                    viewer_url = f"{backend_url}/viewer/{scene_id}"
                
                # Create embed code
                embed_code = (
                    f'<iframe src="{viewer_url}" '
                    'width="100%" height="600" '
                    'style="border:none;" '
                    'allowfullscreen></iframe>'
                )
                
                # Store embed code
                settings.last_embed_url = embed_code
                
                # Copy to clipboard
                context.window_manager.clipboard = embed_code
                
                # Open in browser
                webbrowser.open(viewer_url)
                
                self.report(
                    {'INFO'}, 
                    f"Scene published! Scene ID: {scene_id}"
                )
                return {'FINISHED'}
            else:
                self.report({'ERROR'}, "Failed to upload scene")
                return {'CANCELLED'}
                
        except Exception as e:
            self.report({'ERROR'}, f"Error: {str(e)}")
            return {'CANCELLED'}
        finally:
            if os.path.exists(glb_path):
                os.remove(glb_path)

    def _upload_with_requests(self, backend_url, glb_path):
        """Upload using requests library"""
        try:
            with open(glb_path, 'rb') as f:
                files = {'file': ('scene.glb', f, 'model/gltf-binary')}
                response = requests.post(
                    f"{backend_url}/api/upload",
                    files=files,
                    timeout=30
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"Upload error: {e}")
            return None

    def _upload_with_urllib(self, backend_url, glb_path):
        """Upload using urllib as fallback"""
        try:
            with open(glb_path, 'rb') as f:
                data = f.read()
            
            url = f"{backend_url}/api/upload"
            req = urllib.request.Request(url, data=data)
            req.add_header('Content-Type', 'model/gltf-binary')
            
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read())
        except Exception as e:
            print(f"Upload error: {e}")
            return None


class BLENDVIEW_OT_copy_embed(Operator):
    """Copy embed code to clipboard"""
    bl_idname = "blendview.copy_embed"
    bl_label = "Copy Embed Code"
    bl_options = {'REGISTER'}
    
    def execute(self, context):
        settings = context.scene.blendview_settings
        if settings.last_embed_url:
            context.window_manager.clipboard = settings.last_embed_url
            self.report({'INFO'}, "Embed code copied to clipboard!")
            return {'FINISHED'}
        self.report({'WARNING'}, "No embed code to copy. Publish a scene first.")
        return {'CANCELLED'}


class BLENDVIEW_OT_open_viewer(Operator):
    """Open the last published scene in browser"""
    bl_idname = "blendview.open_viewer"
    bl_label = "Open in Browser"
    bl_options = {'REGISTER'}
    
    def execute(self, context):
        settings = context.scene.blendview_settings
        if settings.last_embed_url:
            # Extract URL from iframe
            start = settings.last_embed_url.find('src="') + 5
            end = settings.last_embed_url.find('"', start)
            url = settings.last_embed_url[start:end]
            webbrowser.open(url)
            self.report({'INFO'}, "Opening viewer in browser...")
            return {'FINISHED'}
        self.report({'WARNING'}, "No viewer URL available. Publish a scene first.")
        return {'CANCELLED'}


class BLENDVIEW_OT_test_connection(Operator):
    """Test connection to BlendView backend"""
    bl_idname = "blendview.test_connection"
    bl_label = "Test Connection"
    bl_options = {'REGISTER'}
    
    def execute(self, context):
        settings = context.scene.blendview_settings
        backend_url = settings.backend_url.rstrip('/')
        
        try:
            if HAS_REQUESTS:
                response = requests.get(f"{backend_url}/docs", timeout=5)
            else:
                response = urllib.request.urlopen(f"{backend_url}/docs", timeout=5)
            
            self.report({'INFO'}, f"Connection successful!")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Connection failed: {str(e)}")
            return {'CANCELLED'}


# Registration
classes = (
    BLENDVIEW_OT_publish,
    BLENDVIEW_OT_copy_embed,
    BLENDVIEW_OT_open_viewer,
    BLENDVIEW_OT_test_connection,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()