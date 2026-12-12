"""The mixed night shift uses existing inhabitants of The Ruby."""
from relief_vroid_cast import RESIDENT,evac_mesh,D
roles={1:'Harlan',2:'Nia',3:'Rook',4:'Sable',5:'Ivo',6:'Tomas',10:'Bram',11:'Calder',12:'Lune',13:'Harlan',15:'Ivo',17:'Orin',19:'Vale',20:'Tomas',21:'Inez'}
miners={'Harlan','Tomas','Ivo'}
def cast_mesh(i):
 if i in (8,9):return D+('/SK_Refuge_Wren' if i==8 else '/SK_Refuge_Sera')
 if i not in roles:return evac_mesh(RESIDENT[i])
 n=roles[i];return '/Game/AetherMecha/Characters/TheRuby/AnimeCast/'+('Miners/SK_Ruby_Miner_' if n in miners else 'SK_Ruby_')+n
def cast_take(i):return D+('/A_ExchangeShift_' if i in roles else '/A_Resident_ShutterHands' if i==9 else '/A_VR_Resident')+(str(i) if i!=9 else '')
def miner_rig():
 from relief_vroid_motion import D as source
 import json
 ref=json.loads((source/'Harlan.json').read_text())
 names={'Bip01':'Root'}
 for a,b in zip(('Pelvis','Spine','Spine1','Spine2','Neck','Head'),('Hips','Spine','Chest','UpperChest','Neck','Head')):names['Bip01-'+a]='J_Bip_C_'+b
 for side in 'LR':
  old='Bip01-'+side+'-';new='J_Bip_'+side+'_'
  for a,b in zip(('Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0'),('Shoulder','UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','ToeBase')):names[old+a]=new+b
  for digit,name in enumerate(('Thumb','Index','Middle','Ring','Little')):
   for j,tail in enumerate(('','1','2'),1):names[old+'Finger'+str(digit)+tail]=new+name+str(j)
 rig={names.get(n,n):[names.get(row[0],row[0]),*row[1:]] for n,row in ref.items()}
 return rig,{v:k for k,v in names.items()}
