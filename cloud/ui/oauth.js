"use strict";
(()=>{
const $=id=>document.getElementById(id),query=location.search.slice(1),isConsent=location.pathname==="/auth/consent";
const status=msg=>{$("status").textContent=msg;};
let busy=false;
async function call(action,extra={}){
 const res=await fetch("/api/account/oauth/"+action,{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json"},body:JSON.stringify({oauth_query:query,...extra})});
 const body=await res.json();if(!res.ok||!body.ok)throw Error(body.error||"AUTHORIZATION_FAILED");return body;
}
function navigate(result){if(typeof result.url!=="string")throw Error("AUTHORIZATION_FAILED");location.assign(result.url);}
async function run(fn){if(busy)return;busy=true;try{await fn();}catch(e){status(e.message==="LOGIN_REQUIRED"?"Sign in to continue. Restart the authorization from the client if your session expired.":"Authorization could not be completed. Check your account and restart the connection if needed.");}finally{busy=false;}}
if(!query||query.length>16000){status("Missing or invalid authorization request. Start again from the client.");return;}
if(isConsent){
 $("consent").hidden=false;
 run(async()=>{const r=await call("details");$("client").textContent=r.client_name;$("clientHost").textContent=r.client_host||"Not supplied";$("callback").textContent=r.redirect_uri;$("resource").textContent=r.resource;$("scopes").textContent=r.scopes.join(", ");$("loopback").hidden=!r.loopback;$("approve").disabled=false;$("deny").disabled=false;status("Review this request before continuing.");});
 for(const [id,accept] of [["approve",true],["deny",false]])$(id).addEventListener("click",()=>run(async()=>{ $("approve").disabled=$("deny").disabled=true;try{navigate(await call("consent",{accept}));}catch(e){$("approve").disabled=$("deny").disabled=false;throw e;} }));
}else{
 $("login").hidden=false;
 $("signin").addEventListener("submit",ev=>{ev.preventDefault();run(async()=>{const email=$("email").value,password=$("password").value;$("password").value="";const r=await call("sign-in",{email,password});navigate(r.continue?await call("continue"):r);});});
 run(async()=>{const r=await (await fetch("/api/account/session",{credentials:"same-origin"})).json();if(r.authenticated)navigate(await call("continue"));else status("Sign in to continue.");});
}
})();
