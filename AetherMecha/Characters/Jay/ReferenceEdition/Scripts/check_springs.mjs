// Headless humanoid/spring evaluation. Raster materials are checked separately in Blender and Unreal.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
const resolve = createRequire(new URL('package.json', pathToFileURL(process.cwd() + '/'))).resolve;
const { GLTFLoader } = await import(pathToFileURL(resolve('three/examples/jsm/loaders/GLTFLoader.js')));
const manifest=resolve('@pixiv/three-vrm/package.json');
const spec=JSON.parse(fs.readFileSync(manifest));
const { VRMLoaderPlugin } = await import(new URL(spec.exports['.'].import,pathToFileURL(manifest)));
globalThis.self = globalThis;
globalThis.ProgressEvent ??= class { constructor(kind, data) { Object.assign(this, data); } };
globalThis.createImageBitmap = async blob => {
    const png = Buffer.from(await blob.arrayBuffer());
    assert.equal(png.readUInt32BE(0), 0x89504e47);
    return { width: png.readUInt32BE(16), height: png.readUInt32BE(20), close() {} };
};
const loader = new GLTFLoader();
loader.register(parser => new VRMLoaderPlugin(parser));
const raw = fs.readFileSync(process.argv[2]);
const result = await loader.parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength), '');
const avatar = result.userData.vrm;
const joints = [...avatar.springBoneManager.joints];
assert(joints.length>=10);
const head = avatar.humanoid.getNormalizedBoneNode('head');
const spine = avatar.humanoid.getNormalizedBoneNode('spine');
for(let i=0;i<75;i++) avatar.update(1/60);
const reference = joints.map(j=>j.bone.quaternion.clone());
const ranges = { hair:0, scarf:0 };
for(let i=0;i<180;i++) {
    const t=i/60;
    head.rotation.y=.20*Math.sin(2.8*t);
    spine.rotation.z=.043*Math.sin(2.5*t);
    avatar.scene.position.x=.040*Math.sin(2.65*t);
    avatar.scene.updateMatrixWorld(true);
    avatar.update(1/60);
    for(const [index,joint] of joints.entries()){
        const group=joint.bone.name.includes('Hair') ? 'hair' : joint.bone.name.includes('HoodString') ? 'scarf' : undefined;
        if(!group)continue;
        const radians=joint.bone.quaternion.angleTo(reference[index]);
        assert(Number.isFinite(radians));
        ranges[group]=Math.max(ranges[group],radians*180/Math.PI);
    }
}
assert(ranges.hair>.1&&ranges.scarf>.1,JSON.stringify(ranges));
const report={runtime:'@pixiv/three-vrm '+spec.version,joints:joints.length,sampled_frames:180,update_hz:60,peak_relative_rotation_degrees:ranges};
fs.writeFileSync(process.argv[3],JSON.stringify(report,null,2));
console.log(report);
