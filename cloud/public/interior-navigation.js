/* Shared Room/Home/House first-person camera controller.
   Observes real wall and GLB triangles; never changes or persists house data. */
(function(root) {
  "use strict";
  function insidePolygon(point, polygon) {
    if (!Array.isArray(polygon) || polygon.length < 3) return false;
    let inside = false;
    for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
      const a = polygon[i], b = polygon[j];
      if ((a[1] > point[1]) !== (b[1] > point[1]) &&
          point[0] < (b[0] - a[0]) * (point[1] - a[1]) / (b[1] - a[1]) + a[0]) inside = !inside;
    }
    return inside;
  }
  function edgeDistanceCm(point, poly) {
    let best = Infinity;
    for (let i = 0; i < poly.length; i++) {
      const a = poly[i], b = poly[(i + 1) % poly.length],
        dx = b[0] - a[0], dy = b[1] - a[1];
      const t = Math.max(0, Math.min(1, ((point[0]-a[0])*dx+(point[1]-a[1])*dy)/
        (dx*dx+dy*dy || 1)));
      best = Math.min(best, Math.hypot(point[0]-a[0]-t*dx, point[1]-a[1]-t*dy));
    }
    return best;
  }
  function startPoint(polygons, valid = null) {
    const good = (polygons || []).filter(p => Array.isArray(p) && p.length >= 3);
    if (!good.length) return null;
    // Pick a real, roomy interior point, not an AABB midpoint in an L/U void.
    const poly = good.find(p => p.length >= 3) || good[0];
    const xs=poly.map(p=>p[0]),ys=poly.map(p=>p[1]);
    const minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);
    let best=null;
    for (let ix=1; ix<=15; ix++) for (let iy=1; iy<=15; iy++) {
      const xy=[minX+(maxX-minX)*ix/16,minY+(maxY-minY)*iy/16];
      if (!insidePolygon(xy,poly) || (valid && !valid(xy))) continue;
      const clear=edgeDistanceCm(xy,poly);
      if (!best || clear>best.clear) best={xy,clear};
    }
    return best?.xy || null;
  }
  function create(THREE, {
    camera, element, polygons = () => [], obstacles = () => [],
    isWalkable = null, floorHeightAt = null, onPosition = null,
    onExit = () => {}, eyeHeightM = 1.62, floorHeightM = 0,
  }) {
    const keys = new Set(), ray = new THREE.Raycaster();
    let active=false, yaw=0, pitch=0, touchStart=null, pad=null;
    let lastFrame=null, previousPosition=null, heightTrace=[];
    const radius=0.25;
    const forward = () => new THREE.Vector3(-Math.sin(yaw),0,-Math.cos(yaw));
    const strafe = () => new THREE.Vector3(Math.cos(yaw),0,-Math.sin(yaw));
    function isGrounded(x,z) {
      const p=[x*100,-z*100];
      if (isWalkable) return Boolean(isWalkable(p));
      return polygons().some(poly => insidePolygon(p,poly) || edgeDistanceCm(p,poly)<27);
    }
    function blocked(dx,dz,distance) {
      const travel = new THREE.Vector3(dx,0,dz).normalize();
      for (const h of [0.38, 1.05, Math.min(1.55, eyeHeightM)]) {
        // Real stair walking requires rays at CURRENT shoe height, not the
        // initial storey elevation (otherwise upper walls can be bypassed).
        ray.set(new THREE.Vector3(camera.position.x,
          camera.position.y-eyeHeightM+h,camera.position.z), travel);
        ray.near=0;ray.far=distance+radius;
        const hits = ray.intersectObjects(obstacles(), true);
        if (hits.some(hit => hit.distance < distance+radius)) return true;
      }
      return false;
    }
    function look() {
      camera.rotation.order="YXZ";
      camera.rotation.set(pitch,yaw,0,"YXZ");
    }
    function onPointerMove(ev) {
      if (!active) return;
      if (document.pointerLockElement === element) {
        yaw -= (ev.movementX || 0) * 0.0026;
        pitch = Math.max(-1.2, Math.min(1.2, pitch-(ev.movementY || 0)*0.0026));
        look();
      } else if (touchStart && ev.pointerId===touchStart.id) {
        yaw -= (ev.clientX-touchStart.x)*0.006;
        pitch=Math.max(-1.2,Math.min(1.2,pitch-(ev.clientY-touchStart.y)*0.006));
        touchStart.x=ev.clientX;touchStart.y=ev.clientY;look();
      }
    }
    function onPointerDown(ev) {
      if (!active || ev.target!==element) return;
      if (ev.pointerType==="mouse" && element.requestPointerLock) {
        const request=element.requestPointerLock();
        request?.catch?.(()=>{}); // Safari can return void, Chrome a Promise
      } else {
        touchStart={id:ev.pointerId,x:ev.clientX,y:ev.clientY};
        element.setPointerCapture?.(ev.pointerId);
      }
    }
    function pointerEnd(ev) {if(touchStart?.id===ev.pointerId)touchStart=null;}
    function onKeyDown(ev) {
      if (!active || /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName||"")) return;
      if (ev.code==="Escape") {exit(); return;}
      if (["KeyW","KeyS","KeyA","KeyD","ArrowUp","ArrowDown","ArrowLeft","ArrowRight","ShiftLeft"].includes(ev.code)) {
        keys.add(ev.code);ev.preventDefault();
      }
    }
    function onKeyUp(ev) {keys.delete(ev.code);}
    function makePad() {
      // Mobile has no keyboard or reliable pointer lock. Four touch buttons
      // move; dragging the 3D canvas rotates the viewpoint.
      pad=document.createElement("div");
      pad.className="interior-walk-pad";
      pad.setAttribute("aria-label","First-person movement");
      const buttons=[["▲","KeyW","Forward"],["◀","KeyA","Left"],
        ["▼","KeyS","Backward"],["▶","KeyD","Right"]];
      for (const [symbol,code,label] of buttons) {
        const b=document.createElement("button");
        b.type="button";b.textContent=symbol;b.setAttribute("aria-label",label);
        b.style.cssText="touch-action:none;width:41px;height:41px;border-radius:10px;border:1px solid #bac5ba;background:#ffffffdf;color:#27463b;font-size:18px;font-weight:bold;";
        b.addEventListener("pointerdown",ev=>{ev.preventDefault();keys.add(code);b.setPointerCapture(ev.pointerId);});
        for (const name of ["pointerup","pointercancel","lostpointercapture"])
          b.addEventListener(name,()=>keys.delete(code));
        pad.appendChild(b);
      }
      pad.style.cssText="position:absolute;left:14px;bottom:55px;z-index:5;display:grid;grid-template-columns:repeat(2,41px);gap:4px;pointer-events:auto;";
      const parent=element.parentElement;
      if (getComputedStyle(parent).position==="static") parent.style.position="relative";
      parent.appendChild(pad);
    }
    function reportPosition() {
      // View-only coordinates, also useful to accessibility/HUD and UI tests.
      element.dataset.interiorWalkXzCm=
        Math.round(camera.position.x*100)+","+Math.round(-camera.position.z*100);
      const shoeCm=Math.round((camera.position.y-eyeHeightM)*100);
      element.dataset.interiorWalkYcm=String(shoeCm);
      if(heightTrace[heightTrace.length-1]!==shoeCm){
        heightTrace.push(shoeCm);
        if(heightTrace.length>80)heightTrace.shift();
        // Inspect real collision-checked substeps rather than sampling
        // frame timestamps in slow headless/software WebGL browsers.
        element.dataset.interiorWalkHeightTraceCm=heightTrace.join(",");
      }
      if(typeof onPosition==="function"){
        onPosition([camera.position.x*100,-camera.position.z*100],
                   (camera.position.y-eyeHeightM)*100);
      }
    }
    function enter({start=null, yawDeg=0} = {}) {
      const floorPolygons = polygons();
      const point = start || startPoint(floorPolygons, isWalkable);
      if (!point || !Number.isFinite(point[0]) || !Number.isFinite(point[1]) ||
          !isGrounded(point[0]/100,-point[1]/100)) return false;
      previousPosition = camera.position.clone();
      const shoeHeight=typeof floorHeightAt==="function"?floorHeightAt(point):floorHeightM*100;
      if(!Number.isFinite(shoeHeight))return false;
      camera.position.set(point[0]/100, shoeHeight/100+eyeHeightM, -point[1]/100);
      yaw=yawDeg*Math.PI/180;pitch=0;look();
      active=true;keys.clear();lastFrame=null;heightTrace=[];makePad();
      element.style.touchAction="none";
      reportPosition();
      return true;
    }
    function update(dt) {
      if (!active) return;
      // Software-rendered WebGL / background mobile frames can exceed 1s.
      // A single 50ms cap made the person take ~1/10 actual speed,
      // even though real time had elapsed. Integrate bounded real time
      // in small collision-checked physics substeps, NEVER one giant jump.
      const delta = Math.min(.4,Math.max(0,Number(dt)||0));
      const steps=Math.max(1,Math.ceil(delta/.05));
      const speed=(keys.has("ShiftLeft")?2.7:1.6)*delta/steps;
      const move = new THREE.Vector3();
      if (keys.has("KeyW")||keys.has("ArrowUp"))move.add(forward());
      if (keys.has("KeyS")||keys.has("ArrowDown"))move.sub(forward());
      if (keys.has("KeyD")||keys.has("ArrowRight"))move.add(strafe());
      if (keys.has("KeyA")||keys.has("ArrowLeft"))move.sub(strafe());
      if (move.lengthSq()<1e-8)return;
      move.normalize().multiplyScalar(speed);
      // Slide along walls using short collision-checked physics substeps.
      // Recompute ground height at every step, so a valid stair inclines
      // continuously even if the browser renders only a few frames.
      for(let k=0;k<steps;k++){
        for (const [dx,dz] of [[move.x,0],[0,move.z]]) {
          const distance=Math.hypot(dx,dz);
          if (distance>0 && isGrounded(camera.position.x+dx,camera.position.z+dz) &&
              !blocked(dx,dz,distance)) {
            const target=[(camera.position.x+dx)*100,-(camera.position.z+dz)*100];
            const height=typeof floorHeightAt==="function"?floorHeightAt(target):floorHeightM*100;
            if(!Number.isFinite(height) ||
               Math.abs(height-(camera.position.y-eyeHeightM)*100)>50)continue;
            camera.position.x+=dx;camera.position.z+=dz;
            camera.position.y=height/100+eyeHeightM;
          }
        }
        reportPosition();
      }
    }
    function exit() {
      if (!active) return;
      active=false;keys.clear();touchStart=null;
      if (document.pointerLockElement===element)document.exitPointerLock?.();
      pad?.remove();pad=null;
      element.style.touchAction="";
      delete element.dataset.interiorWalkXzCm;
      delete element.dataset.interiorWalkYcm;
      delete element.dataset.interiorWalkHeightTraceCm;
      if (previousPosition)camera.position.copy(previousPosition);
      onExit();
    }
    function dispose() {
      exit();
      document.removeEventListener("keydown",onKeyDown);
      document.removeEventListener("keyup",onKeyUp);
      element.removeEventListener("pointerdown",onPointerDown);
      element.removeEventListener("pointermove",onPointerMove);
      element.removeEventListener("pointerup",pointerEnd);
      element.removeEventListener("pointercancel",pointerEnd);
    }
    document.addEventListener("keydown",onKeyDown);
    document.addEventListener("keyup",onKeyUp);
    element.addEventListener("pointerdown",onPointerDown);
    element.addEventListener("pointermove",onPointerMove);
    element.addEventListener("pointerup",pointerEnd);
    element.addEventListener("pointercancel",pointerEnd);
    return {enter,exit,update,dispose,get active(){return active;},startPoint};
  }
  root.InteriorNavigation = Object.freeze({create,insidePolygon,startPoint});
})(globalThis);
