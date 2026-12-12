"""Surface-locked, tapered vascular cords for the Lock Nine creature materials."""
import unreal as u
import relief_visual_refinements as r
from relief_vessels import FOLDER

M=u.MaterialEditingLibrary
E=r.E
P=u.MaterialProperty

# Trunk, two orders of branches and paired fibrils. The height field has no screen-space
# derivatives, so the same rounded profile can displace vertices and shade fine branches.
ROOTS="""
float3 p = Q-.5;
float z=p.z, y=p.y, x=p.x;
float bed=4.4*x+2.2*y+1.08*sin(4.7*y-2.3*z+S);
bed+=.22*sin(8.3*z+3.*y+S)+.087*sin(20.2*z-2.4*x+.83*S)+.031*sin(42.*z+5.*y);
float cell=floor(bed+.5), u=bed-cell;
float runs=3.35*z+.38*cell+.18*sin(4.8*y)+.12*S;
float v=frac(runs), id=floor(runs);
float side=sin(72.*id+2.98*cell+S)>.0?1.:-1.;
float grow=smoothstep(.03,.96,v);
float fork=side*(.425*grow+.037*sin(10.*v+cell)*grow);
float branch=u-fork;
float r0=.064*(1.+.25*sin(12.*z+cell+S)+.13*sin(31.*z+3.*y));
float r1=.048*(1.-.76*grow);
float d0=u/r0, d1=branch/r1;
float tw=smoothstep(.38,.91,v);
float d2=(branch+side*(.19*tw+.023*tw*sin(17.*v)))/(.024*(1.-.65*tw));
float ends=smoothstep(.025,.14,v)*(1.-smoothstep(.80,.98,v));
float sideEnd=smoothstep(.41,.50,v)*(1.-smoothstep(.81,.94,v));
float h0=exp(-1.26*d0*d0), h1=exp(-1.35*d1*d1)*ends, h2=exp(-1.45*d2*d2)*sideEnd;
float sheath=max(h0,max(.86*h1,.62*h2));
float rib=.5+.5*sin(103.*z+7.*y+8.*x+3.1*sin(22.*z+S)+d0*.63);
float fiber=.5+.5*sin(12.*u/max(r0,.01)+1.9*sin(19.*z+S)+3.*y);
float thickness=max(h0,max(.66*h1,.36*h2));
float height=thickness*(.80+.15*rib+.05*fiber);
float lumen=max(exp(-pow((d0-.19*sin(z*21.+S))/.39,2.)),
                max(.77*exp(-pow((d1+.15)/.47,2.))*ends,.51*exp(-d2*d2*4.)*sideEnd));
float filament=exp(-pow((abs(d0)-.78)/.13,2.))*(.26+.74*smoothstep(.15,.8,rib));
float patina=.66+.34*smoothstep(-.8,.55,sin(8.*y+10.*z+S)+.44*cos(17.*x-11.*y));
return float4(height,sheath,lumen*patina,filament*patina);
"""
# pow of a negative input is implementation dependent on some shader targets.
ROOTS=ROOTS.replace('pow((d0-.19*sin(z*21.+S))/.39,2.)','pow(abs((d0-.19*sin(z*21.+S))/.39),2.)').replace('pow((d1+.15)/.47,2.)','pow(abs((d1+.15)/.47),2.)').replace('pow((abs(d0)-.78)/.13,2.)','pow(abs((abs(d0)-.78)/.13),2.)')

def variant(original):
    path=original.get_path_name().split('.')[0]+'_Root'
    if E.does_asset_exist(path):return r.asset(path)
    mat=E.duplicate_asset(original.get_path_name().split('.')[0],path)
    def node(cls,**props):
        n=M.create_material_expression(mat,cls)
        for k,v in props.items():n.set_editor_property(k,v)
        return n
    def custom(code,args,dim):
        names=[]
        for name in args:
            i=u.CustomInput();i.set_editor_property('input_name',name);names.append(i)
        n=node(u.MaterialExpressionCustom,code=code,inputs=names,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)))
        for name,value in args.items():assert M.connect_material_expressions(value,'',n,name)
        return n
    def to(n,prop):assert M.connect_material_property(n,'',prop)
    def inputs(n):return M.get_inputs_for_material_expression(mat,n)
    def prop(p):return M.get_material_property_input_node(mat,p)
    def scalar(v):return node(u.MaterialExpressionConstant,r=v)
    add=prop(P.MP_EMISSIVE_COLOR)
    em=next(n for n in inputs(add) if isinstance(n,u.MaterialExpressionCustom) and 'V.x*float3' in n.get_editor_property('code'))
    field=next(n for n in inputs(em) if isinstance(n,u.MaterialExpressionCustom) and 'float3 p=P-.5' in n.get_editor_property('code'))
    children=inputs(field)
    coord=next(n for n in children if isinstance(n,u.MaterialExpressionCustom))
    seed=next(n for n in children if isinstance(n,u.MaterialExpressionScalarParameter))
    roots=custom(ROOTS,{'Q':coord,'S':seed},4)
    pins=list(field.get_editor_property('inputs'));i=u.CustomInput();i.set_editor_property('input_name','Bed');field.set_editor_property('inputs',pins+[i])
    assert M.connect_material_expressions(roots,'',field,'Bed')
    heart=original.get_name().endswith('Heartbeat')
    pulse="""
float p=frac((Seconds-.065*abs(P.z-.5)+.09*Phase)*1.2);
float a=p-.225,b=p-.495;
float heart=exp(-a*a/(a<0.?.0024:.0098))+.58*exp(-b*b/(b<0.?.0021:.0068));
pulse=lerp(pulse,1.48+5.85*heart,saturate(Enabled));
""" if heart else ''
    field.set_editor_property('code','float pulse=.87+.36*pow(.5+.5*cos(3.8*T-10.*P.z+Phase),4.);\n'+pulse+
        'return float3((Bed.z+.23*Bed.w+.071*Bed.y)*pulse,.39*Bed.y*pulse,Bed.y);')
    base=prop(P.MP_BASE_COLOR)
    if base:
        to(custom('float w=smoothstep(.06,.85,R.y); return lerp(B.rgb,B.rgb*.22+float3(.085,.018,.009)*(.35+.8*R.x)+float3(.021,.008,.002)*R.w,w*.85);',{'B':base,'R':roots},3),P.MP_BASE_COLOR)
    rough=prop(P.MP_ROUGHNESS) or scalar(.51)
    to(custom('return lerp(A,.21+.095*(1.-R.x)+.048*R.w,smoothstep(.05,.72,R.y));',{'A':rough,'R':roots},1),P.MP_ROUGHNESS)
    # Height derivatives in world centimetres, converted to the mesh's tangent axes.
    size=.45 if 'Window' in mat.get_name() or 'Portrait' in mat.get_name() or 'Cranium' in mat.get_name() else .86
    normal=prop(P.MP_NORMAL) or node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(0,0,1,1))
    bump=custom('''
float3 T0=normalize(Parameters.TangentToWorld[0]), B0=normalize(Parameters.TangentToWorld[1]);
float3 px=ddx(W), py=ddy(W);
float2 dx=float2(dot(px,T0),dot(px,B0)), dy=float2(dot(py,T0),dot(py,B0));
float det=dx.x*dy.y-dx.y*dy.x;
float h=R.x*H;
float2 slope=float2(ddx(h)*dy.y-ddy(h)*dx.y,dx.x*ddy(h)-dy.x*ddx(h))*sign(det)/max(abs(det),.0001);
return normalize(float3(N.xy-clamp(slope,-1.2,1.2)*N.z,N.z));
''',{'W':node(u.MaterialExpressionWorldPosition),'R':roots,'H':scalar(size),'N':normal},3)
    to(bump,P.MP_NORMAL)
    local=node(u.MaterialExpressionPreSkinnedPosition)
    rigid='_Rigid' in original.get_name()
    vertex=custom('return Q/'+('28.' if rigid else '143.')+'+.5;',{'Q':local},3)
    if not rigid:
        vertex=custom('return min(min(C.r,C.g),C.b)>.998?Q:C.rgb;',{'C':node(u.MaterialExpressionVertexColor),'Q':vertex},3)
    vertex_roots=custom(ROOTS,{'Q':vertex,'S':seed},4)
    offset=prop(P.MP_WORLD_POSITION_OFFSET) or node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(0,0,0,1))
    to(custom('return Old+N*(H*R.x);',{'Old':offset,'N':node(u.MaterialExpressionVertexNormalWS),'R':vertex_roots,'H':scalar(size*.7)},3),P.MP_WORLD_POSITION_OFFSET)
    M.recompile_material(mat);assert E.save_loaded_asset(mat,False)
    return mat

def install(seq):
    changed={};count=0
    for b in seq.get_possessables():
        for tr in b.find_tracks_by_type(u.MovieScenePrimitiveMaterialTrack):
            for s in tr.get_sections():
                for k in s.get_all_channels()[0].get_keys():
                    mat=k.get_value()
                    if not mat:continue
                    if not mat.get_name().endswith('_Root'):
                        name=mat.get_path_name()
                        if name not in changed:changed[name]=variant(mat)
                        k.set_value(changed[name])
                    count+=1
    assert count>=400,count
    assert E.save_loaded_asset(seq,False)
    print('ROOT SURFACES',count,len(changed))

