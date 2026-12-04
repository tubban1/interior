"""OAuth login/consent UI for the existing Managed Better Auth issuer.

The provider alone verifies oauth_query and issues authorization codes. This
origin proxies only fixed operations and never returns a session token.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit
import httpx
from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, HTMLResponse
import account_portal as account

router=APIRouter()
HERE=Path(__file__).resolve().parent
CSP="default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
HEADERS={'Cache-Control':'no-store','Referrer-Policy':'no-referrer','Content-Security-Policy':CSP,'X-Robots-Tag':'noindex','X-Content-Type-Options':'nosniff'}


def public_base():
    return 'https://interior.world2.co' if os.getenv('VERCEL_ENV')=='production' else os.getenv('INTERIOR_PUBLIC_BASE_URL','https://interior.world2.co').rstrip('/')


def safe_uri(value):
    if not isinstance(value,str) or len(value)>4096 or any(ord(c)<=32 or ord(c)==127 or c=='\\' for c in value):raise ValueError('invalid URI')
    p=urlsplit(value)
    if p.username or p.password or p.fragment or not p.hostname:raise ValueError('invalid URI')
    if p.scheme!='https' and not(p.scheme=='http' and p.hostname in {'localhost','127.0.0.1','::1'}):raise ValueError('invalid URI scheme')
    # Force validation of the port; do not allow an ambiguous malformed URI.
    _=p.port
    return p


def parse_query(raw):
    if not isinstance(raw,str) or not 1<=len(raw)<=16000 or any(ord(c)<32 or ord(c)==127 for c in raw):raise ValueError('invalid authorization request')
    q=parse_qs(raw,keep_blank_values=True,strict_parsing=True,max_num_fields=64)
    for k in ('client_id','redirect_uri','resource','scope'):
        if len(q.get(k,[]))!=1 or not q[k][0]:raise ValueError('missing or duplicate authorization field')
    if len(q.get('state',[]))>1 or len(q['client_id'][0])>2048:raise ValueError('invalid authorization request')
    if q['resource'][0]!=public_base()+'/mcp' or 'openid' not in q['scope'][0].split():raise ValueError('unexpected resource or scope')
    safe_uri(q['redirect_uri'][0]);return q


def verified_redirect(value, query):
    """Provider response may go to same-origin consent or exact client callback.

    Never follow a URL from caller JSON, query alone or a provider error body.
    """
    p=safe_uri(value); own=urlsplit(public_base()); callback=safe_uri(query['redirect_uri'][0]);
    if (p.scheme,p.netloc)==(own.scheme,own.netloc) and p.path in {'/auth/login','/auth/consent'}:
        # Provider sends a fresh signed continuation query; the receiving page
        # and provider independently revalidate it. Keep it byte-for-byte.
        parse_query(p.query)
        return value
    if (p.scheme,p.netloc,p.path)!=(callback.scheme,callback.netloc,callback.path):raise ValueError('unexpected callback')
    actual=parse_qs(p.query,keep_blank_values=True,max_num_fields=64)
    registered=parse_qs(callback.query,keep_blank_values=True,max_num_fields=64)
    if any(actual.get(k)!=v for k,v in registered.items()):raise ValueError('callback parameters changed')
    if 'state' in query and actual.get('state')!=query['state']:raise ValueError('callback state mismatch')
    if not (len(actual.get('code',[]))==1 or len(actual.get('error',[]))==1):raise ValueError('no authorization response')
    if ('code' in actual and 'error' in actual) or len(actual.get('state',[]))>1:raise ValueError('ambiguous callback')
    return value


@router.get('/auth/login',include_in_schema=False)
@router.get('/auth/consent',include_in_schema=False)
def page():
    return HTMLResponse((HERE/'ui'/'oauth.html').read_text('utf8'),headers=HEADERS)

@router.get('/auth/app.js',include_in_schema=False)
def script():return FileResponse(HERE/'ui'/'oauth.js',media_type='application/javascript',headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})

@router.post('/api/account/oauth/{action}',include_in_schema=False)
async def action(request:Request,action:str):
    if action not in {'sign-in','continue','details','consent'}:return account._reply({'ok':False,'error':'ACTION_NOT_ALLOWED'},404)
    if not account._same_origin(request):return account._reply({'ok':False,'error':'ORIGIN_DENIED'},403)
    try:
        raw=bytearray()
        async for chunk in request.stream():
            if len(raw)+len(chunk)>22000:return account._reply({'ok':False,'error':'INVALID_INPUT'},413)
            raw.extend(chunk)
        obj=json.loads(raw)
        if not isinstance(obj,dict):raise ValueError()
        query=parse_query(obj.get('oauth_query'))
        allowed={'oauth_query'}|({'email','password'} if action=='sign-in' else {'accept'} if action=='consent' else set())
        if set(obj)!=allowed:raise ValueError()
        payload={'oauth_query':obj['oauth_query']}
        if action=='sign-in':
            email,password=obj['email'],obj['password']
            if not isinstance(email,str) or len(email)>200 or not account.EMAIL_RE.fullmatch(email) or not isinstance(password,str) or not 1<=len(password)<=200:raise ValueError()
            payload.update(email=email,password=password)
            path='sign-in/email'
        elif action=='continue':payload['selected']=True;path='oauth2/continue'
        elif action=='consent':
            if type(obj['accept']) is not bool:raise ValueError()
            payload['accept']=obj['accept'];path='oauth2/consent'
        else:path='oauth2/public-client?'+urlencode({'client_id':query['client_id'][0]})
    except (ValueError,TypeError,KeyError,UnicodeError):return account._reply({'ok':False,'error':'INVALID_AUTHORIZATION_REQUEST'},400)
    try:
        if action!='sign-in' and await account.verified_user(request) is None:return account._reply({'ok':False,'error':'LOGIN_REQUIRED'},401)
        upstream=await account._upstream(request,'GET' if action=='details' else 'POST',path,None if action=='details' else payload)
        if upstream.status_code not in (200,201):return account._reply({'ok':False,'error':'AUTHORIZATION_FAILED'},401 if upstream.status_code in (400,401,403) else 503)
        data=upstream.json()
        if not isinstance(data,dict):raise ValueError()
        if action=='details':
            if data.get('client_id')!=query['client_id'][0] or not isinstance(data.get('client_name'),str):raise ValueError()
            host=None
            try:host=safe_uri(data.get('client_uri') or data['client_id']).hostname
            except ValueError:pass
            redirect=safe_uri(query['redirect_uri'][0]);
            result={'ok':True,'client_name':data['client_name'][:160],'client_host':host,'redirect_host':redirect.netloc,'redirect_uri':query['redirect_uri'][0],'scopes':query['scope'][0].split(),'resource':query['resource'][0],'loopback':redirect.hostname in {'localhost','127.0.0.1','::1'}}
        elif action=='sign-in' and not data.get('url'):
            # Provider may establish the session without returning a continuation.
            # JS must perform a fresh provider-verified /oauth2/continue.
            result={'ok':True,'continue':True}
        else:
            result={'ok':True,'url':verified_redirect(data.get('url'),query)}
        out=account._reply(result);account._set_cookies(out,upstream,request);return out
    except (RuntimeError,httpx.HTTPError,ValueError,TypeError,KeyError):return account._reply({'ok':False,'error':'AUTHORIZATION_UNAVAILABLE'},503)
