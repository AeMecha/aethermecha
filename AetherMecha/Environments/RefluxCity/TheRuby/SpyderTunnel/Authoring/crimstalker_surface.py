"""Blender look-dev materials for the editable Crimstalker assembly."""
import bpy
def apply(only=None):
    surfaces={
        'Ash':((.245,.185,.16),.81,.035),'Hide':((.13,.104,.09),.70,.09),
        'Suture':((.075,.032,.028),.43,.19),'Tendon':((.23,.08,.061),.34,.13),
        'Plate':((.115,.105,.098),.39,.86),'Cable':((.033,.028,.033),.37,.51),
        'Ferrule':((.44,.39,.33),.24,.86),'Gum':((.108,.017,.023),.125,.04),
        'Throat':((.017,.004,.007),.24,.02),'Tongue':((.16,.041,.047),.20,.04),
        'Tooth':((.61,.45,.31),.32,.32),'Socket':((.012,.008,.01),.12,.29),
        'WornTooth':((.39,.24,.13),.51,.08),'ScarEmber':((.9,.0001,.0002),.90,0.),'Ember':((.86,.002,.001),.19,.07),'EyeCore':((.99,.036,.009),.11,.04),
        'LidWet':((.065,.006,.013),.12,.09),'Gingiva':((.23,.038,.057),.22,.035),'Spit':((.77,.69,.65),.075,.03),'Quicksilver':((.74,.73,.74),.125,.96)}
    for name,(rgb,rough,metal) in surfaces.items():
        if only is not None and name not in only:continue
        m=bpy.data.materials.get(name)
        if m is None:continue
        m.diffuse_color=(*rgb,1);m.use_nodes=True
        tree=m.node_tree;n=tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*rgb,1)
        n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
        if name in ('Ember','ScarEmber'):
            em=tree.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(1.,0.00006,.0002,1);em.inputs['Strength'].default_value=1.60
            uv=tree.nodes.new('ShaderNodeTexCoord')
            dist=tree.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE'
            dist.inputs[1].default_value=(.5,.5,0);tree.links.new(uv.outputs['UV'],dist.inputs[0])
            ramp=tree.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='EASE'
            lo,hi=ramp.color_ramp.elements;lo.position=.22;lo.color=(.96,.009,.018,1)
            hi.position=.50;hi.color=(.044,.00025,.001,1)
            tree.links.new(dist.outputs['Value'],ramp.inputs[0]);tree.links.new(ramp.outputs[0],em.inputs['Color'])
            tree.links.new(em.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
        if name=='Spit':
            n.inputs['Transmission Weight'].default_value=.76;n.inputs['IOR'].default_value=1.333
            n.inputs['Coat Weight'].default_value=.48
        if name in ('Ash','Hide','Tendon','Plate'):
            noise=tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=87.
            bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.003
            tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs['Normal'],n.inputs['Normal'])

