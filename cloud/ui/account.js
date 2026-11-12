"use strict";
const $ = id => document.getElementById(id);
const message = (text, bad = false) => { $("message").textContent = text; $("message").style.color = bad ? "#a33c30" : "#426e56"; };
let signup = false;
async function request(path, method = "GET", body) {
  const r = await fetch(path, {
    method, credentials: "same-origin", cache: "no-store",
    headers: body ? {"Content-Type":"application/json"} : {},
    body: body ? JSON.stringify(body) : undefined
  });
  const data = await r.json().catch(() => ({}));
  if (!r.ok || !data.ok) throw new Error(data.error || "REQUEST_FAILED");
  return data;
}
function setMode(next) {
  signup = next;
  $("signupName").hidden = !signup;
  $("formTitle").textContent = signup ? "Create Interior account" : "Sign in";
  $("submit").textContent = signup ? "Create account" : "Sign in";
  $("toggle").textContent = signup ? "Already have an account?" : "Create account";
  $("password").autocomplete = signup ? "new-password" : "current-password";
}
async function loadDesigns() {
  const list = $("designs"); list.replaceChildren();
  try {
    const response = await request("/api/account/designs");
    const designs = response.designs;
    $("listHint").textContent = designs.length ? "Your latest designs (up to 12)" : "No claimed designs yet.";
    for (const d of designs) {
      const li = document.createElement("li");
      const label = document.createElement("span");
      label.textContent = (d.title || "Untitled") + " · revision " + d.revision + " · ";
      li.append(label);
      if (d.viewer_url) {
        const a = document.createElement("a");
        const url = new URL(d.viewer_url, location.origin);
        if (url.origin === location.origin && url.pathname.startsWith("/view/")) {
          a.href = url.href; a.target = "_blank"; a.rel = "noreferrer noopener"; a.textContent = "Read-only Viewer";
          li.append(a);
        }
      }
      const del = document.createElement("button");
      del.className = "secondary"; del.textContent = "Delete"; del.style.marginLeft = "10px";
      del.addEventListener("click", async () => {
        if (!confirm("Permanently delete this design and its revision history?")) return;
        try { await request("/api/account/designs/" + encodeURIComponent(d.design_id), "DELETE"); await loadDesigns(); }
        catch { message("Unable to delete this design.", true); }
      });
      li.append(del); list.append(li);
    }
  } catch { $("listHint").textContent = "Unable to load account designs."; }
}
async function session() {
  try {
    const r = await request("/api/account/session");
    $("authPanel").hidden = r.authenticated;
    $("signedPanel").hidden = !r.authenticated;
    $("claimPanel").hidden = !r.authenticated;
    if (r.authenticated) { $("signedName").textContent = r.user?.email || "Signed in"; await loadDesigns(); }
  } catch { message("Account service unavailable.", true); }
}
$("toggle").addEventListener("click", () => setMode(!signup));
$("accountForm").addEventListener("submit", async e => {
  e.preventDefault(); $("submit").disabled = true; message("Signing in…");
  const body = {email: $("email").value.trim(), password: $("password").value};
  if (signup) body.name = $("name").value.trim();
  try {
    await request("/api/account/auth/" + (signup ? "sign-up" : "sign-in"), "POST", body);
    message("Account session established."); $("password").value = ""; await session();
  } catch { message("Sign-in failed. Check your details or contact support.", true); }
  finally { $("submit").disabled = false; }
});
$("logout").addEventListener("click", async () => {
  try { await request("/api/account/auth/sign-out", "POST"); message("Signed out."); await session(); }
  catch { message("Sign-out failed.", true); }
});
$("claimForm").addEventListener("submit", async e => {
  e.preventDefault();
  const design_id = $("designId").value.trim(), design_key = $("designKey").value.trim();
  $("designKey").value = "";
  try {
    await request("/api/account/claim", "POST", {design_id, design_key});
    $("designId").value = ""; message("Design saved to your account."); await loadDesigns();
  } catch { message("Cannot claim this design. Check ID and key.", true); }
});
session();
