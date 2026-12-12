"""Studio geometry plates with fixed lenses and an open hatch for the seating review."""
from pathlib import Path
import os,bpy
from mathutils import Vector
s=bpy.context.scene;s.frame_set(735 if os.environ['EX47_REVIEW']=='01_Seat' else 820)
s.render.engine='BLENDER_WORKBENCH';v=s.display.shading;v.light='STUDIO';v.color_type='MATERIAL'
v.show_shadows=True;v.show_cavity=True;v.cavity_type='WORLD';v.show_specular_highlight=True
s.display.render_aa='8';v.background_type='WORLD';s.world=bpy.data.worlds.new('Inspection background');s.world.color=(.085,.10,.11)
cam=bpy.data.cameras.new('Fixed inspection lens');actor=bpy.data.objects.new('Inspection',cam);s.collection.objects.link(actor);s.camera=actor
root=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_Cockpit/GeometryPasses')
for name,position,target,lens in [('Exterior',(3.4,6.8,2.88),(0,0,2.02),42),('Cab',(1.12,4.39,3.34),(0,.33,3.13),58)]:
 actor.location=position;actor.rotation_euler=(Vector(target)-Vector(position)).to_track_quat('-Z','Y').to_euler();cam.lens=lens
 # Glass is drawn in wire for the geometry plates; the native material is shown in the final review.
 door=bpy.data.objects['Canopy']
 if name=='Cab' and os.environ['EX47_REVIEW']!='01_Seat':door.hide_render=True
 s.render.resolution_x=800;s.render.resolution_y=840;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.filepath=str(root/(os.environ['EX47_REVIEW']+'_'+name+'.jpg'));bpy.ops.render.render(write_still=True)
 door.hide_render=False
