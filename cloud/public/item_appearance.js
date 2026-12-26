// The page loads the self-hosted Three.js bundle first; there is no import map.
const { THREE } = globalThis.InteriorThreeRuntime;

/**
 * Public, read-only material appearance renderer.
 *
 * Physical forms and baked GLB assets are immutable. These *verified* material
 * names are exported by the current QA-approved sofa/armchair GLBs; the server
 * additionally pins every supported appearance to an audited GLB SHA-256.
 * Only upholstery is replaced. Original wood/metal/trim materials stay intact.
 */
// Legacy upholstery adapters retained for older scene projections; all new
// per-form material channels are dynamically verified by the server against
// cloud/material_inventory.v1.json and signed into the read-only Viewer.
const LEGACY_UPHOLSTERY = new Map([
  ["sofa:two_seat", "Interior/sofa_fabric"],
  ["sofa:three_seat", "Interior/sofa_fabric"],
  ["sofa:L_corner", "Interior/sofa_fabric"],
  ["armchair:wood_frame", "Interior/linen_oat"],
]);
const SLOT = /^[a-z][a-z0-9_]*$/;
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

export function applyVerifiedMaterials(scene,row) {
  if(!row?.appearance)return {applied:0,materials:[],colors:{}};
  const requested=new Map();
  const legacyColor=row.appearance.upholstery_color;
  if(legacyColor!==undefined) {
    const expected=LEGACY_UPHOLSTERY.get(row.family+":"+row.form);
    if(!expected || row.appearance_material!==expected ||
        !COLOR.test(legacyColor)) {
      throw new Error("Legacy upholstery material override is not verified");
    }
    requested.set(expected,legacyColor);
  }
  const materialColors=row.appearance.material_colors;
  if(materialColors!==undefined) {
    if(!materialColors||typeof materialColors!=="object"||
       Array.isArray(materialColors)||!Object.keys(materialColors).length||
       Object.keys(materialColors).length>16)
      throw new Error("Invalid material_colors map");
    const audited=row.appearance_materials;
    if(!audited||typeof audited!=="object"||Array.isArray(audited))
      throw new Error("No audited material slot projection");
    for(const [name,color] of Object.entries(materialColors)) {
      const materialName=audited[name];
      if(!SLOT.test(name)||materialName!=="Interior/"+name||
         !COLOR.test(color)||!Object.hasOwn(audited,name)) {
        throw new Error("Requested material color slot is not verified");
      }
      if(requested.has(materialName)&&requested.get(materialName)!==color)
        throw new Error("Contradictory material color overrides");
      requested.set(materialName,color);
    }
  }
  if(requested.size===0)throw new Error("Unsupported scene appearance");
  // One material can be shared across multiple meshes. Clone it once and
  // use the colorway only for the *exact* audited slot; preserve all others.
  const clones=new Map();
  const hits=new Map([...requested.keys()].map(name=>[name,0]));
  scene.traverse(child=>{
    if(!child.isMesh)return;
    const previous=child.material;
    const parts=Array.isArray(previous)?previous:[previous];
    const changed=parts.map(original=>{
      if(!original||!requested.has(original.name))return original;
      if(!clones.has(original)) {
        const material=original.clone();
        material.color.set(requested.get(original.name));
        if(original.map)material.map=neutralizeColorTexture(original.map);
        material.needsUpdate=true;
        clones.set(original,material);
      }
      hits.set(original.name,hits.get(original.name)+1);
      return clones.get(original);
    });
    child.material=Array.isArray(previous)?changed:changed[0];
  });
  if([...hits.values()].some(count=>count===0))
    throw new Error("Published GLB is missing an audited requested material slot");
  const legacyMaterial=legacyColor===undefined?undefined:
    LEGACY_UPHOLSTERY.get(row.family+":"+row.form);
  return {
    applied:[...hits.values()].reduce((sum,n)=>sum+n,0),
    materials:[...requested.keys()],colors:Object.fromEntries(requested),
    ...(legacyColor!==undefined?{material:legacyMaterial,color:legacyColor}:{})
  };
}

// Preserve the historic function name for external QA imports; it now
// delegates to the general material-channel engine, not a sofa-only handler.
export const applyVerifiedUpholstery=applyVerifiedMaterials;
