(async () => {
  const $ = id => document.getElementById(id);
  const kind = document.body.dataset.page;
  const report = (msg,failed=false) => {
    $("message").textContent=msg;
    $("message").style.color=failed?"#9c493c":"#496d55";
  };
  let cfg;
  try {
    const r=await fetch("/auth/config",{credentials:"omit",cache:"no-store"});
    if(!r.ok)throw Error("Authentication is not configured");
    cfg=await r.json();
    if(!cfg.base_url || !new URL(cfg.base_url).hostname.endsWith(".neon.tech"))throw Error("Invalid authentication server");
  }catch(err){report("Authorization unavailable: "+String(err.message||err),true);return}
  // Use only Neon Auth's documented managed endpoints. Keep the signed
  // oauth_query intact; Neon verifies it before advancing to the Agent.
  async function post(endpoint,body) {
    const url=cfg.base_url+"/"+endpoint;
    const response=await fetch(url,{
      method:"POST",credentials:"include",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify(body)
    });
    const data=await response.json().catch(()=>({}));
    if(!response.ok)return {error:{message:data.message||data.error||"Authentication failed"}};
    return {data};
  }
  const auth={
    signIn:{email:body=>post("sign-in/email",body)},
    signUp:{email:body=>post("sign-up/email",body)},
    oauth2:{consent:body=>post("oauth2/consent",body)}
  };
  const params=new URLSearchParams(location.search);
  // Managed Neon Auth redirects with a *signed parameter set* in the URL:
  // exp, ba_iat, repeated ba_param and sig. Preserve the original byte
  // order and duplicate keys; rebuilding URLSearchParams can invalidate
  // the signature. Some clients may instead wrap this in oauth_query.
  const signed=params.get("oauth_query") ||
    (params.has("sig")&&params.has("exp")&&params.has("client_id")
      ?location.search.slice(1):null);
  if(!signed){report("Open this page from your Agent's OAuth connect flow, not directly.",true);return}
  const client=params.get("client_id")||"Agent";
  const redirect=params.get("redirect_uri");
  if($("client"))$("client").textContent=client.slice(0,200);
  if($("scope"))$("scope").textContent=(params.get("scope")||"Read and edit your Interior designs").slice(0,450);
  if($("redirect"))$("redirect").textContent=redirect?(()=>{try{return new URL(redirect).hostname}catch{return "Unknown destination"}})():"";
  const onResult=(result,success)=>{
    if(result.error){report(result.error.message||"Authentication failed",true);return false}
    if(result.data?.url){location.assign(result.data.url);return true}
    if(result.data?.redirect && result.data?.url){location.assign(result.data.url);return true}
    report(success);
    return true;
  };
  if(kind==="login"){
    const form=$("authForm");
    const action=$("action"),name=$("name"),swap=$("switchMode");
    let signup=false;
    swap.addEventListener("click",()=>{
      signup=!signup; name.hidden=!signup;action.textContent=signup?"Create account":"Sign in";
      swap.textContent=signup?"Already have an account? Sign in":"New to Interior? Create an account";
      report("");
    });
    form.addEventListener("submit",async (ev)=>{
      ev.preventDefault();
      action.disabled=true;report("Verifying account…");
      try{
        const email=$("email").value.trim(),password=$("password").value;
        let result;
        if(signup){
          result=await auth.signUp.email({
            name:$("fullname").value.trim(),email,password,
            oauth_query:signed
          });
        }else{
          result=await auth.signIn.email({email,password,oauth_query:signed});
        }
        if(onResult(result,"Signed in. Continue the approval in your Agent.")){
          // The OAuth plugin advances automatically when oauth_query is valid.
          // Never invent a redirect_url from untrusted query params.
        }
      }catch(err){report(String(err.message||err),true)}
      finally{action.disabled=false}
    });
  }
  if(kind==="consent"){
    for(const [id,accept] of [["approve",true],["deny",false]]){
      $(id).addEventListener("click",async()=>{
        $("approve").disabled=true;$("deny").disabled=true;
        report(accept?"Granting requested access…":"Declining…");
        try{
          const result=await auth.oauth2.consent({accept,oauth_query:signed});
          onResult(result,accept?"Authorization accepted. Return to your Agent.":"Access denied.");
        }catch(err){report(String(err.message||err),true)}
        finally{$("approve").disabled=false;$("deny").disabled=false}
      });
    }
  }
})();