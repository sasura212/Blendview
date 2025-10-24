bl_info = {
    "name": "BlendView Exporter",
    "author": "BlendView Team",
    "version": (1, 0, 0),
    "blender": (4, 5, 0),
    "location": "View3D > Sidebar > BlendView",
    "description": "Export and publish 3D scenes to the web with shareable embed URLs",
    "warning": "",
    "doc_url": "https://github.com/yourusername/blendview",
    "category": "Import-Export",
}

import bpy
from bpy.props import StringProperty, PointerProperty
import importlib
import sys

# Import modules
from . import ui
from . import blendview_exporter

# Reload logic for development
if "ui" in locals():
    importlib.reload(ui)
if "blendview_exporter" in locals():
    importlib.reload(blendview_exporter)


# Property Group for settings
class BlendViewSettings(bpy.types.PropertyGroup):
    backend_url: StringProperty(
        name="Backend URL",
        description="BlendView backend server URL",
        default="http://localhost:8000"
    )
    last_embed_url: StringProperty(
        name="Last Embed URL",
        description="Most recently generated embed URL",
        default=""
    )


# Import operator classes from blendview_exporter
from .blendview_exporter import (
    BLENDVIEW_OT_publish,
    BLENDVIEW_OT_copy_embed,
    BLENDVIEW_OT_open_viewer,
    BLENDVIEW_OT_test_connection,
)

# Registration
classes = (
    BlendViewSettings,
    BLENDVIEW_OT_publish,
    BLENDVIEW_OT_copy_embed,
    BLENDVIEW_OT_open_viewer,
    BLENDVIEW_OT_test_connection,
)

def register():
    try:
        # Register all classes
        for cls in classes:
            bpy.utils.register_class(cls)
        
        # Register UI
        ui.register()
        
        # Add settings to scene
        bpy.types.Scene.blendview_settings = PointerProperty(type=BlendViewSettings)
        
        print("BlendView: Registered successfully")
    except Exception as e:
        print(f"BlendView: Registration failed - {str(e)}")
        raise


def unregister():
    try:
        # Unregister UI
        ui.unregister()
        
        # Remove settings from scene
        del bpy.types.Scene.blendview_settings
        
        # Unregister all classes
        for cls in reversed(classes):
            bpy.utils.unregister_class(cls)
        
        print("BlendView: Unregistered successfully")
    except Exception as e:
        print(f"BlendView: Unregistration failed - {str(e)}")
        raise


if __name__ == "__main__":
    register()