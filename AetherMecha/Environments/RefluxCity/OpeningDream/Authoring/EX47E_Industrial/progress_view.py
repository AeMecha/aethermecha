"""Orthographic studio turntable. All versions share frame, axes, scale and lighting."""
from pathlib import Path
import os,bpy
from mathutils import Vector
s=bpy.context.scene;s.frame_set(820)
s.render.engine='BLENDER_WORKBENCH';v=s.display.shading
v.light='STUDIO';v.color_type='MATERIAL';v.show_shadows=True;v.show_cavity=True
v.cavity_type='WORLD';v.show_specular_highlight=True;v.show_object_outline=False
s.display.render_aa='16';v.background_type='WORLD';s.world=bpy.data.worlds.new('Inspection backdrop');s.world.color=(.095,.109,.116)
cam=bpy.data.cameras.new('Turntable parallel projection');actor=bpy.data.objects.new('Inspection',cam);s.collection.objects.link(actor);s.camera=actor
root=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_Industrial/GeometryPasses')
s.render.resolution_x=850;s.render.resolution_y=900;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
cam.type='ORTHO'
for name,axis in [('Front',(0,1,0)),('Starboard',(1,0,0)),('Rear',(0,-1,0)),('Port',(-1,0,0)),('ThreeQuarter',(.60,1.,.16)),('CanopySide',(1,0,0))]:
    center=Vector((0,0,1.99));cam.ortho_scale=4.60
    if name=='CanopySide':
        center=bpy.data.objects['Carriage'].matrix_world@Vector((0,.48,.85));cam.ortho_scale=2.24
        for ob in s.objects:
            if ob.type=='MESH' and ob.name not in ('Canopy','Carriage','ShinGuard'):ob.hide_render=True
    actor.location=center+Vector(axis).normalized()*9;actor.rotation_euler=(center-actor.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(root/(os.environ['EX47_REVIEW']+'_'+name+'.jpg'));bpy.ops.render.render(write_still=True)
