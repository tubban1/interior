"""Unified MCP resource-server authentication; credentials stay in transport only."""
from __future__ import annotations
from contextvars import ContextVar
from functools import lru_cache
from hashlib import sha256
from dataclasses import dataclass
import re
import jwt
import account_portal

SCOPES = ['openid']
PUBLIC_TOOLS = frozenset({'get_capabilities','search_assets','plan_design'})

@dataclass(frozen=True)
class Identity:
    owner: str

class AuthFailure(Exception):
    def __init__(self, error='invalid_token'):
        self.error=error
        super().__init__(error)

_identity: ContextVar[Identity|None] = ContextVar('interior_mcp_identity',default=None)

def resource_url(base):return base.rstrip('/')+'/mcp'
def metadata_url(base):return base.rstrip('/')+'/.well-known/oauth-protected-resource/mcp'
def metadata(base):
    issuer=account_portal.auth_base()
    if not issuer:raise AuthFailure('authorization_server_unavailable')
    return {'resource':resource_url(base),'authorization_servers':[issuer],
            'scopes_supported':SCOPES,'bearer_methods_supported':['header'],
            'resource_name':'Interior'}

def challenge(base,error='invalid_token'):
    return 'Bearer resource_metadata="'+metadata_url(base)+'", error="'+error+'", scope="openid"'

@lru_cache(maxsize=4)
def _keys(issuer):
    return jwt.PyJWKClient(issuer+'/.well-known/jwks.json',cache_jwk_set=True,lifespan=300,timeout=5)

def verify(header,base):
    if not isinstance(header,str) or not re.fullmatch(r'Bearer [A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+',header,re.I) or len(header)>16000:
        raise AuthFailure()
    issuer=account_portal.auth_base()
    if not issuer:raise AuthFailure('authorization_server_unavailable')
    token=header.split(' ',1)[1]
    try:
        h=jwt.get_unverified_header(token)
        if h.get('alg')!='EdDSA' or not isinstance(h.get('kid'),str) or not 1<=len(h['kid'])<=256:
            raise AuthFailure()
        key=_keys(issuer).get_signing_key_from_jwt(token).key
        claims=jwt.decode(token,key,algorithms=['EdDSA'],issuer=issuer,audience=resource_url(base),
                          options={'require':['exp','iss','aud','sub','client_id','scope']})
        subject=claims['sub']; client=claims['client_id']; scope=claims['scope']
        if not isinstance(subject,str) or not subject or len(subject)>512 or not isinstance(client,str) or not client or len(client)>2048 or not isinstance(scope,str):
            raise AuthFailure()
        if 'openid' not in scope.split():raise AuthFailure('insufficient_scope')
        return Identity('mcp-oauth:'+sha256((issuer+'\0'+subject).encode('utf-8')).hexdigest())
    except AuthFailure:raise
    except jwt.PyJWKClientConnectionError:raise AuthFailure('authorization_server_unavailable') from None
    except (jwt.PyJWTError,ValueError,TypeError,KeyError,OSError):raise AuthFailure() from None

def current():return _identity.get()
def bind(value):return _identity.set(value)
def reset(token):_identity.reset(token)
def require_owner():
    ident=current()
    if ident is None:raise AuthFailure()
    return ident.owner
