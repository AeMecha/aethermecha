"""Build the two performances with the audio and the matching aisle seat."""
from pathlib import Path
import struct, gzip, json, sys
import unreal as u

sys.path.insert(0,str(Path(__file__).resolve().parent))
from assets import B, cast, dream, imp, load, new, save, src


def build():
    for name in ('Jay_Recollection','LowerLine_Exchange','X999_NoirBed'):
        wave=imp(name+'.wav','SW_'+name)
        wave.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
        wave.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
        save(wave)
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    opt=u.FbxImportUI()
    for key,value in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():
        opt.set_editor_property(key,value)
    opt.static_mesh_import_data.combine_meshes=True
    opt.static_mesh_import_data.auto_generate_collision=False
    seat=imp('SM_NightCompanionSeat.fbx','SM_NightCompanionSeat',opt)
    slots=list(seat.static_materials)
    for slot in slots:
        slot.material_interface=load(dream+'/Materials/M_'+str(slot.get_editor_property('imported_material_slot_name')))
    seat.static_materials=slots
    save(seat)
    visemes=json.loads((src/'Carriage_Visemes.json').read_text())
    for who,model in [('Ryder','/Game/AetherMecha/Characters/Ryder/SK_Ryder'),('Jay',cast+'/SK_Jay_FlightBomber')]:
        mesh=load(model)
        fac=u.AnimSequenceFactory()
        fac.target_skeleton=mesh.skeleton
        anim=new('A_'+who+'_TrainExchange',u.AnimSequence,fac)
        c=anim.controller
        c.open_bracket('Train bench conversation',False)
        c.remove_all_bone_tracks(False)
        c.set_frame_rate(u.FrameRate(120,1),False)
        c.set_number_of_frames(u.FrameNumber(120),False)
        c.set_frame_rate(u.FrameRate(24,1),False)
        c.set_number_of_frames(u.FrameNumber(720),False)
        with gzip.open(src/(who+'_TrainExchange.motion.gz'),'rb') as fd:
            h=json.loads(fd.read(struct.unpack('<I',fd.read(4))[0]))
            for bone in h['bones']:
                keys=list(struct.iter_unpack('<7f',fd.read(28*h['frames'])))
                c.add_bone_curve(bone,False)
                assert c.set_bone_track_keys(bone,[u.Vector(*k[:3]) for k in keys],[u.Quat(*k[3:]) for k in keys],[u.Vector(1,1,1)]*len(keys),False)
        curves={'Fcl_EYE_Close':h['curves']['Blink'],'Fcl_BRW_Sorrow':h['curves']['Sorrow']}
        for i,vowel in enumerate('AIUEO'):
            curves['Fcl_MTH_'+vowel]=[(f/24,r[i]) for f,r in enumerate(visemes[who])]
        for suffix,keys in curves.items():
            name=next((str(n) for n in mesh.get_all_morph_target_names() if str(n).endswith(suffix)),None)
            if name is None:
                assert suffix=='Fcl_BRW_Sorrow',suffix
                continue
            mesh.skeleton.add_curve_meta_data(name)
            mesh.skeleton.set_curve_meta_data_morph_target(name,True)
            ident=u.AnimationCurveIdentifier()
            ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
            if not u.AnimationLibrary.does_curve_exist(anim,name,u.RawCurveTrackTypes.RCT_FLOAT):
                c.add_curve(ident,4,False)
            c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in keys],False)
        c.close_bracket(False)
        save(mesh.skeleton)
        save(anim)
    window_shadow()
    from lens_return import build as build_bulletin_glass
    build_bulletin_glass()
    print('BOTH NIGHT TRAIN PERFORMANCES READY')



def window_shadow():
    """The mullion shadow travels across the key light in coach space."""
    from assets import M
    mat=new('M_LowerLine_WindowShadow',u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    mat.set_editor_property('material_domain',u.MaterialDomain.MD_LIGHT_FUNCTION)
    node=M.create_material_expression(mat,u.MaterialExpressionCustom)
    node.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT1)
    node.set_editor_property('code',"""
        float x=P.x-(340.*Sec+37.*sin(.13*Sec));
        float offset=6.5*sin(Sec*.72)+3.*sin(Sec*.37);
        float h=P.z+.23*x+.13*P.y+offset;
        float shadow=1.-smoothstep(1.7,4.7,abs(h-210.));
        return 1.-.80*shadow;
    """)
    pins=[]
    for name in ('P','Sec'):
        pin=u.CustomInput();pin.set_editor_property('input_name',name);pins.append(pin)
    node.set_editor_property('inputs',pins)
    p=M.create_material_expression(mat,u.MaterialExpressionWorldPosition)
    clock=M.create_material_expression(mat,u.MaterialExpressionCollectionParameter)
    clock.set_editor_property('collection',load(B+'/MPC_NightBroadcast'))
    clock.set_editor_property('parameter_name','OnAirSeconds')
    assert M.connect_material_expressions(p,'',node,'P') and M.connect_material_expressions(clock,'',node,'Sec')
    assert M.connect_material_property(node,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    M.recompile_material(mat);save(mat)

if __name__=='__main__':
    build()
