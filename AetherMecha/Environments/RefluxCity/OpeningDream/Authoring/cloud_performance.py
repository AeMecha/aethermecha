"""The shuttle crossing in Jay's uncovered eye, at the end of the cloud close-up."""
import math
from pathlib import Path
import unreal as u

EYE_BONES=('J_Adj_L_FaceEye','J_Adj_R_FaceEye')
CUE_BONES=(*EYE_BONES,'J_Bip_C_Head','J_Bip_C_Neck')

def ease(value):
    q=max(0.,min(1.,value))
    return q*q*(3.-2.*q)

def axis_rotation(axis,degrees):
    half=math.radians(degrees)*.5
    s=math.sin(half)
    return u.Quat(axis.x*s,axis.y*s,axis.z*s,math.cos(half))

def follow_shuttle(bone,rows):
    if bone not in CUE_BONES:
        return
    eye=bone in EYE_BONES
    neck=bone=='J_Bip_C_Neck'
    start=18.87 if eye else (19.20 if neck else 19.16)
    duration=.30 if eye else (.91 if neck else .78)
    # Local axes from Jay's bind pose. His upright axis is Z at the eyes
    # and close to -Y at the neck and head.
    up=u.Vector(0,0,1) if eye else (u.Vector(0,-.987,-.160) if neck else u.Vector(0,-1,0))
    for i in range(math.floor(start*24),min(len(rows),601)):
        t=i/24.
        follow=ease((t-start)/duration)*(1.-ease((t-22.50)/2.34))
        if follow<=0.:continue
        # Relax the pursuit slightly as the head catches up.
        degrees=(-6.1+2.0*ease((t-19.16)/.78)) if eye else (-.88 if neck else -2.4)
        yaw=axis_rotation(up,degrees*follow)
        pitch=(2.70 if eye else (-.36 if neck else -.94))*follow
        tilt=axis_rotation(u.Vector(1,0,0),pitch)
        row=rows[i];q=u.Quat(*row[3:7])*yaw*tilt
        rows[i]=[*row[:3],q.x,q.y,q.z,q.w,*row[7:]]

def build_iris(base):
    editor=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary
    original=editor.load_asset(base+'/Performance/JayCinema_v2/MI_DreamJay_Iris')
    folder=base+'/Materials/';master=folder+'M_DreamIris_Tram';instance=folder+'MI_DreamIris_Tram'
    mat=editor.load_asset(master) if editor.does_asset_exist(master) else editor.duplicate_asset(original.parent.get_path_name().split('.')[0],master)
    previous=lib.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
    candidates=[previous] if previous else []
    if isinstance(previous,u.MaterialExpressionAdd):
        candidates.extend(lib.get_inputs_for_material_expression(mat,previous))
    node=next((e for e in candidates if isinstance(e,u.MaterialExpressionCustom) and str(e.get_editor_property('desc'))=='Lower line tram in cornea'),None)
    if node is None:
        node=lib.create_material_expression(mat,u.MaterialExpressionCustom);node.set_editor_property('desc','Lower line tram in cornea')
        node.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
        pins=[]
        for key in ('UV','T'):
            pin=u.CustomInput();pin.set_editor_property('input_name',key);pins.append(pin)
        node.set_editor_property('inputs',pins)
        uv=lib.create_material_expression(mat,u.MaterialExpressionTextureCoordinate)
        time=lib.create_material_expression(mat,u.MaterialExpressionCollectionParameter)
        time.set_editor_property('collection',editor.load_asset(folder+'MPC_Opening'));time.set_editor_property('parameter_name','Seconds')
        assert lib.connect_material_expressions(uv,'',node,'UV')
        assert lib.connect_material_expressions(time,'',node,'T')
        result=node
        if previous is not None:
            result=lib.create_material_expression(mat,u.MaterialExpressionAdd)
            assert lib.connect_material_expressions(previous,'',result,'A')
            assert lib.connect_material_expressions(node,'',result,'B')
        assert lib.connect_material_property(result,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    node.set_editor_property('code',Path(__file__).with_name('tram_catchlight.ush').read_text())
    lib.layout_material_expressions(mat);lib.recompile_material(mat);assert editor.save_loaded_asset(mat,False)
    mi=editor.load_asset(instance) if editor.does_asset_exist(instance) else editor.duplicate_asset(original.get_path_name().split('.')[0],instance)
    lib.set_material_instance_parent(mi,mat);lib.update_material_instance(mi);assert editor.save_loaded_asset(mi,False)
    return mi

def assign_iris(component,base):
    material=u.EditorAssetLibrary.load_asset(base+'/Materials/MI_DreamIris_Tram')
    assert material
    index=component.get_material_index('JayPre_Iris')
    assert index>=0
    component.set_material(index,material)

# Right temple, main fringe, and the thin layer outside the temple. The offsets
# are centimetres in the upright bind pose (the imported skeleton is scaled 100).
FRINGE_CUES={
    'HairJoint-82c4c5e8-c368-4b6e-a504-480e4f60cb69':(-2.50,-4.39,-36.57,0.00),
    'HairJoint-b527190d-90df-4e57-9a86-3b3808e32454':(.32,-.37,-9.39,.12),
    'HairJoint-49aba0e8-6a83-47ea-9815-8f6a5c5011f4':(2.10,.07,-16.8,.19),
}

def settle_fringe(bone,rows):
    """Let the front layers fall over Jay's right eye as his head rises off the cloud."""
    if bone not in FRINGE_CUES:
        return
    import json
    bind=json.loads((Path(__file__).resolve().parents[1]/'Source/Jay_bind.json').read_text())
    parent,_,rest=bind[bone]
    parent_rest=bind[parent][2]
    sideways,downward,roll,delay=FRINGE_CUES[bone]
    def local_direction(bind,vector):
        x,y,z,w=bind[3:7]
        v=u.Quat(-x,-y,-z,w)*u.Quat(*vector,0.)*u.Quat(x,y,z,w)
        return u.Vector(v.x,v.y,v.z)
    shift=local_direction(parent_rest,(sideways,0.,downward))
    axis=local_direction(rest,(0.,1.,0.))
    for i in range(213,min(605,len(rows))):
        t=i/24.
        weight=ease((t-8.93-delay)/2.96)*(1.-ease((t-21.60-delay)/3.26))
        if weight<=0.:continue
        # The tips pick up a small, delayed movement as his gaze turns.
        settle=.50*math.sin((t-13.)*1.38-delay)*weight
        r=rows[i]
        q=u.Quat(*r[3:7])*axis_rotation(axis,roll*weight+settle)
        rows[i]=[r[0]+weight*shift.x/parent_rest[7],r[1]+weight*shift.y/parent_rest[8],
                 r[2]+weight*shift.z/parent_rest[9],q.x,q.y,q.z,q.w,*r[7:]]
