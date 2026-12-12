"""Smooth the exposed hands of the standalone cast on their original UVs and rig."""
from collections import defaultdict
import numpy as np

def refine(verts,uvs,weights,faces,materials,slots=frozenset({22})):
    # The cuff is a fixed boundary. Coincident UV seam vertices share the same
    # geometric stencil while each side retains its own texture coordinates.
    for level in range(2):
        selected=[f for f,m in zip(faces,materials) if m in slots and len(f)==3]
        xyz=np.asarray(verts,float); canon={}; node={}; members=defaultdict(list)
        for f in selected:
            for v in f:
                if v in node:continue
                k=tuple(np.round(xyz[v],6));i=canon.setdefault(k,len(canon))
                node[v]=i;members[i].append(v)
        neighbors=defaultdict(set);opposite=defaultdict(set)
        for f in selected:
            for j in range(3):
                a,b,c=[node[f[(j+t)%3]] for t in range(3)]
                if len({a,b,c})!=3:continue
                neighbors[a].add(b);neighbors[b].add(a);opposite[tuple(sorted((a,b)))].add(c)
        fixed={i for e,adj in opposite.items() if len(adj)!=2 for i in e}
        old=np.array([xyz[vs[0]] for vs in members.values()])
        # Members are inserted in the same order as node IDs.
        for i,ns in neighbors.items():
            if i in fixed:continue
            n=len(ns);beta=(5/8-(3/8+.25*np.cos(2*np.pi/n))**2)/n
            pos=(1-n*beta)*old[i]+beta*old[list(ns)].sum(axis=0)
            for v in members[i]:verts[v]=pos
        mids={};new_faces=[];new_mats=[]
        def half(a,b):
            k=tuple(sorted((a,b)))
            if k in mids:return mids[k]
            na,nb=node[a],node[b];adj=opposite.get(tuple(sorted((na,nb))),set())
            pos=(old[na]+old[nb])*.5
            if len(adj)==2:pos=.375*(old[na]+old[nb])+.125*old[list(adj)].sum(0)
            vals=defaultdict(float)
            for v in (a,b):
                for bone,weight in weights[v]:vals[bone]+=.5*weight
            row=sorted(vals.items(),key=lambda item:-item[1])[:4];total=sum(v for _,v in row)
            ix=len(verts);verts.append(pos);uvs.append((np.asarray(uvs[a])+uvs[b])*.5);weights.append([(j,v/total) for j,v in row])
            mids[k]=ix;return ix
        for f,m in zip(faces,materials):
            if m not in slots or len(f)!=3:new_faces.append(f);new_mats.append(m);continue
            a,b,c=f;ab,bc,ca=half(a,b),half(b,c),half(c,a)
            new_faces.extend(((a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)));new_mats.extend([m]*4)
        faces[:]=new_faces;materials[:]=new_mats

