"""Real ASGI MCP boundary with independently signed EdDSA tokens, no production auth/DB."""
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import sys,time,unittest,os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'cloud'))
import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi import FastAPI
from fastapi.testclient import TestClient
import main,unified_mcp,mcp_identity,unified_design

ISSUER='https://qa.neonauth.test.neon.tech/interior/auth'
BASE='http://localhost:8000'
KEY=Ed25519PrivateKey.generate()
OTHER=Ed25519PrivateKey.generate()


def token(**changes):
    claims={'iss':ISSUER,'aud':[BASE+'/mcp',ISSUER+'/oauth2/userinfo'],'sub':'qa-user-a','client_id':'test-client','scope':'openid','exp':int(time.time())+300,'iat':int(time.time())-1}
    key=changes.pop('_key',KEY);claims.update(changes)
    return jwt.encode(claims,key,algorithm='EdDSA',headers={'kid':'qa-key'})

class OAuthTransport(unittest.TestCase):
    def setUp(self):
        self.server=unified_mcp.create_server(BASE)
        @asynccontextmanager
        async def lifespan(_):
            async with self.server.session_manager.run():yield
        app=FastAPI(lifespan=lifespan)
        app.middleware('http')(main.bounds_and_rate)
        app.add_api_route('/.well-known/oauth-protected-resource/mcp',main.oauth_resource_metadata,methods=['GET'])
        app.mount('/',self.server.streamable_http_app())
        for p in [patch.object(main,'MCP_PROVIDER',unified_mcp),patch.object(main,'mcp',self.server),patch.object(main,'BASE_URL',BASE),patch.object(main.request_limit,'allow',return_value=True),patch.dict(os.environ,{'INTERIOR_NEON_AUTH_BASE_URL':ISSUER,'INTERIOR_WHOLEHOME_SOURCE_KEY':'qa-local-source-secret-'*4,'VERCEL_ENV':''}),patch.object(mcp_identity,'_keys',return_value=SimpleNamespace(get_signing_key_from_jwt=lambda _:SimpleNamespace(key=KEY.public_key())))]:
            p.start();self.addCleanup(p.stop)
        self.client=TestClient(app,base_url=BASE);self.client.__enter__();self.addCleanup(self.client.__exit__,None,None,None)
    def call(self,name,args=None,bearer=None,modern=False):
        params={'name':name,'arguments':args or {}}
        hdr={'Accept':'application/json,text/event-stream','Mcp-Protocol-Version':'2025-11-25'}
        if modern:
            hdr.update({'Mcp-Protocol-Version':'2026-07-28','Mcp-Method':'tools/call','Mcp-Name':name});params['_meta']={'io.modelcontextprotocol/protocolVersion':'2026-07-28','io.modelcontextprotocol/clientCapabilities':{}}
        if bearer is not None:hdr['Authorization']='Bearer '+bearer
        return self.client.post('/mcp',json={'jsonrpc':'2.0','id':1,'method':'tools/call','params':params},headers=hdr)
    def test_public_metadata_and_challenge_both_transports(self):
        m=self.client.get('/.well-known/oauth-protected-resource/mcp');self.assertEqual(m.status_code,200);self.assertEqual(m.json()['authorization_servers'],[ISSUER]);self.assertEqual(m.json()['resource'],BASE+'/mcp')
        for modern in (False,True):
            self.assertFalse(self.call('get_capabilities',modern=modern).json()['result'].get('isError'))
            with patch.object(unified_design,'get_design') as reader:
                r=self.call('get_design',{'project_id':'imp_'+'a'*32},modern=modern).json()['result'];self.assertTrue(r['isError']);self.assertEqual(r['structuredContent']['error']['code'],'AUTH_REQUIRED');self.assertIn('resource_metadata=',r['_meta']['mcp/www_authenticate'][0]);reader.assert_not_called()
    def test_valid_signed_tokens_pass_only_verified_owner(self):
        for modern in (False,True):
            with patch.object(unified_design,'get_design',return_value={'ok':True}) as reader:
                for sub in ('qa-user-a','qa-user-b'):
                    t=token(sub=sub);r=self.call('get_design',{'project_id':'imp_'+'a'*32},t,modern);self.assertEqual(r.status_code,200,r.text);self.assertTrue(r.json()['result']['structuredContent']['ok']);self.assertNotIn(t,r.text)
                    self.assertEqual(reader.call_args.args[1],mcp_identity.verify('Bearer '+t,BASE).owner)
                self.assertNotEqual(reader.call_args_list[0].args[1],reader.call_args_list[1].args[1]);self.assertIsNone(mcp_identity.current())
    def test_wrong_issuer_audience_expiry_signature_scope_and_subject_fail_closed(self):
        cases=[(token(iss=ISSUER+'/other'),401),(token(aud='https://unrelated.invalid/mcp'),401),(token(exp=int(time.time())-1),401),(token(nbf=int(time.time())+500),401),(token(_key=OTHER),401),(token(scope='profile'),403),(token(sub=''),401),(token(client_id=''),401),('not-a-jwt',401)]
        for bearer,code in cases:
            with self.subTest(code=code),patch.object(unified_design,'get_design') as reader:
                r=self.call('get_design',{'project_id':'imp_'+'a'*32},bearer,True);self.assertEqual(r.status_code,code,r.text);self.assertIn('Bearer resource_metadata=',r.headers['WWW-Authenticate']);reader.assert_not_called();self.assertNotIn(bearer,r.text)
    def test_ui_and_schema_no_project_key_and_no_owner_id(self):
        from asyncio import run
        tools=run(self.server.list_tools())
        for t in tools:
            self.assertNotIn('project_key',t.inputSchema['properties']);self.assertNotIn('owner_id',t.inputSchema['properties'])
        html=self.server._resource_manager._resources[unified_mcp.EDITOR_URI].fn();self.assertNotIn('project_key',html)
