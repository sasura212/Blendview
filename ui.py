import bpy
from bpy.types import Panel, Operator


class BLENDVIEW_PT_main_panel(Panel):
    """BlendView main panel in the 3D Viewport sidebar"""
    bl_label = "BlendView"
    bl_idname = "BLENDVIEW_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'BlendView'

    def draw(self, context):
        layout = self.layout
        settings = context.scene.blendview_settings

        # Backend Settings
        box = layout.box()
        box.label(text="Backend URL:")
        box.prop(settings, "backend_url", text="")

        # Publish Button
        layout.operator("blendview.publish", text="Publish Scene", icon='EXPORT')

        # Embed Code Display
        if settings.last_embed_url:
            box = layout.box()
            box.label(text="Embed Code:", icon='TEXT')
            row = box.row()
            row.scale_y = 0.6
            row.label(text=settings.last_embed_url[:60] + "...")
            row = box.row(align=True)
            row.operator("blendview.copy_embed", text="Copy Code", icon='COPYDOWN')
            row.operator("blendview.open_viewer", text="Preview", icon='URL')

        # Quick Guide
        guide_box = layout.box()
        guide_box.label(text="Quick Guide", icon='HELP')
        col = guide_box.column(align=True)
        col.scale_y = 0.7
        col.label(text="1. Configure backend URL")
        col.label(text="2. Click 'Publish Scene'")
        col.label(text="3. Copy embed code")
        col.label(text="4. Paste in website")

        # Export Options (simplified)
        box = layout.box()
        box.label(text="Export Options", icon='SETTINGS')
        col = box.column(align=True)
        col.scale_y = 0.7
        col.label(text="• GLB format (optimized)")
        col.label(text="• Includes lights & cameras")
        col.label(text="• Auto-applies modifiers")

        # Version Info
        layout.separator()
        layout.label(text="BlendView v1.0.0", icon='INFO')


# Registration
classes = (
    BLENDVIEW_PT_main_panel,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()