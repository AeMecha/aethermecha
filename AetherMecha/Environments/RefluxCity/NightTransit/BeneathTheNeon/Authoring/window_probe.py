import unreal as u
m=u.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/SK_Jay_FlightBomber')
M=u.MaterialEditingLibrary
for s in m.materials:
 mat=s.material_interface
 print('SLOT',s.material_slot_name,mat.get_path_name() if mat else '',[(str(n),str(M.get_material_instance_texture_parameter_value(mat,n).get_path_name()) if M.get_material_instance_texture_parameter_value(mat,n) else '') for n in M.get_texture_parameter_names(mat)] if isinstance(mat,u.MaterialInstanceConstant) else [])
