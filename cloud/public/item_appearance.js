import * as THREE from "three";

/**
 * Public, read-only material appearance renderer.
 *
 * Physical forms and baked GLB assets are immutable. These *verified* material
 * names are exported by the current QA-approved sofa/armchair GLBs; the server
 * additionally pins every supported appearance to an audited GLB SHA-256.
 * Only upholstery is replaced. Original wood/metal/trim materials stay intact.
 */
const ALLOWED_MATERIALS = new Map([
  ["sofa:two_seat", "Interior/sofa_fabric"],
  ["sofa:three_seat", "Interior/sofa_fabric"],
  ["sofa:L_corner", "Interior/sofa_fabric"],
  ["armchair:wood_frame", "Interior/linen_oat"],
]);
const COLOR = /^#[0-9A-Fa-f]{6}$/;
const CLAMP = (n,low,high) => Math.max(low,Math.min(high,n));

function neutralizeColorTexture(source) {
  // The actual GLB carries *colored* fabric albedo. Setting material.color
  // to white alone MULTIPLIES that olive fabric texture and stays olive.
  // Make a neutral woven albedo in-memory, preserving high-frequency weave,
  // transparent texels and original normal/roughness maps.
  if (!source) return null;
  const image = source.image;
  const width = Number(image?.width || image?.naturalWidth);
  const height = Number(image?.height || image?.naturalHeight);
  if (!image || !Number.isInteger(width) || !Number.isInteger(height) ||
      width<1 || height<1 || width>4096 || height>4096) {
    throw new Error("Unsupported upholstery texture; not applying a fake colour change");
  }
  const canvas = document.createElement("canvas");
  canvas.width = width; canvas.height = height;
  const context = canvas.getContext("2d",{willReadFrequently:true});
  if (!context) throw new Error("Unable to neutralize upholstery texture");
  context.drawImage(image,0,0,width,height);
  const pixels = context.getImageData(0,0,width,height);
  const rgba = pixels.data;
  let total = 0, count = 0;
  for (let i=0;i<rgba.length;i+=4*16) {
    if (rgba[i+3]<20) continue;
    total += .2126*rgba[i] + .7152*rgba[i+1] + .0722*rgba[i+2];
    count++;
  }
  const average = count ? total/count : 128;
  for(let i=0;i<rgba.length;i+=4) {
    const luma=.2126*rgba[i] + .7152*rgba[i+1] + .0722*rgba[i+2];
    // 237 is a neutral albedo, not unlit #FFF; fine weave variation and
    // physically-based scene lights still shade the requested fabric.
    const neutral=CLAMP(Math.round(237+(luma-average)*0.78),150,255);
    rgba[i]=neutral;rgba[i+1]=neutral;rgba[i+2]=neutral;
  }
  context.putImageData(pixels,0,0);
  const texture=new THREE.CanvasTexture(canvas);
  texture.name="Interior/neutral_upholstery_albedo";
  texture.colorSpace=THREE.SRGBColorSpace;
  texture.flipY=source.flipY;
  texture.wrapS=source.wrapS;
  texture.wrapT=source.wrapT;
  texture.magFilter=source.magFilter;
  texture.minFilter=source.minFilter;
  texture.anisotropy=source.anisotropy;
  texture.repeat.copy(source.repeat);
  texture.offset.copy(source.offset);
  texture.center.copy(source.center);
  texture.rotation=source.rotation;
  texture.channel=source.channel;
  texture.needsUpdate=true;
  return texture;
}

export function applyVerifiedUpholstery(scene, row) {
  if (!row?.appearance) return {applied:0};
  const color = row.appearance.upholstery_color;
  const expected=ALLOWED_MATERIALS.get(row.family+":"+row.form);
  if (!expected || expected!==row.appearance_material ||
      !COLOR.test(color||"") ||
      Object.keys(row.appearance).length!==1) {
    throw new Error("Requested furniture material override is not verified");
  }
  // All sofa cushion meshes share the exact audited glTF material name.
  // Cloning once per material avoids touching the glTF source cache.
  const clones=new Map();
  let applied=0;
  scene.traverse(child=>{
    if(!child.isMesh) return;
    const original=child.material;
    const materials=Array.isArray(original)?original:[original];
    const mapped=materials.map(source=>{
      if(!source || source.name!==expected)return source;
      if(!clones.has(source)) {
        const material=source.clone();
        material.color.set(color);
        // Keep normalMap, roughnessMap, metalness, transparency & UVs;
        // remove only baked pigment from baseColorTexture.
        if(source.map)material.map=neutralizeColorTexture(source.map);
        material.needsUpdate=true;
        clones.set(source,material);
      }
      applied++;
      return clones.get(source);
    });
    child.material=Array.isArray(original)?mapped:mapped[0];
  });
  if(applied===0)throw new Error("Published GLB has no verified upholstery material slot");
  return {applied,material:expected,color};
}
