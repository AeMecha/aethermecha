"""Keep her original planted stance and let the eyes, head and neck settle toward the water."""
from pathlib import Path
import gzip,struct,json,math,unreal as u
base='/Game/AetherMecha/Cinematics/DistantSoul'
folder=base+'/Reflections'
E=u.EditorAssetLibrary
factory=u.AnimSequenceFactory();factory.target_skeleton=E.load_asset('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira_Skeleton')
path=folder+'/A_Lhaeira_PondGaze'
clip=E.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset('A_Lhaeira_PondGaze',folder,u.AnimSequence,factory)
source=Path(__file__).resolve().parents[2]/'DistantSoulCounterpoint/Source/Lhaeira.motion.gz'
ctrl=clip.controller;ctrl.open_bracket('Follow the reflection',False)
ctrl.remove_all_bone_tracks(False)
N=152
ctrl.set_frame_rate(u.FrameRate(30,1),False);ctrl.set_number_of_frames(u.FrameNumber(N-1),False)
with gzip.open(source,'rb') as file:
    header=json.loads(file.read(struct.unpack('<I',file.read(4))[0]))
    for bone in header['bones']:
        raw=file.read(header['frames']*28)
        ctrl.add_bone_curve(bone,False)
        positions=[];rotations=[]
        for i in range(N):
            t=i/(N-1);u0=min(1.,max(0.,(t-.05)/.55));k=u0*u0*(3-2*u0)
            p,q,r,x,y,z,w=struct.unpack_from('<7f',raw,round(8+i*.32)*28)
            angle={'J_Bip_C_Neck':-7-10*k,'J_Bip_C_Head':-7-13*k,'J_Bip_C_UpperChest':-1-3*k}.get(bone,0)
            sn=math.sin(math.radians(angle)/2);cs=math.cos(math.radians(angle)/2)
            rotations.append(u.Quat(x*cs+w*sn,y*cs+z*sn,z*cs-y*sn,w*cs-x*sn))
            positions.append(u.Vector(p,q,r))
        assert ctrl.set_bone_track_keys(bone,positions,rotations,[u.Vector(1,1,1)]*N,False),bone
ctrl.close_bracket(False);assert E.save_loaded_asset(clip,False)
print('WATER_GAZE',clip.get_name())
