"""OAuth portal checks against a local mocked issuer boundary, never live credentials."""
import os
import sys
import unittest
from pathlib import Path
from urllib.parse import urlencode
from unittest.mock import AsyncMock,patch
import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'cloud'))
import oauth_portal as portal

BASE='https://interior.world2.co'
CLIENT='https://client.example/metadata.json'
CALLBACK='https://client.example/callback?tenant=test'
QUERY=urlencode({'client_id':CLIENT,'redirect_uri':CALLBACK,'scope':'openid offline_access','resource':BASE+'/mcp','state':'state-test','sig':'test-signed-query'})

class OAuthPortalTests(unittest.TestCase):
    def setUp(self):
        app=FastAPI();app.include_router(portal.router)
        self.client=TestClient(app,base_url=BASE)
        self.env=patch.dict(os.environ,{'INTERIOR_PUBLIC_BASE_URL':BASE,'VERCEL_ENV':''});self.env.start();self.addCleanup(self.env.stop)
        self.headers={'Origin':BASE,'Sec-Fetch-Site':'same-origin'}
    def call(self,action,body=None,headers=None):return self.client.post('/api/account/oauth/'+action,json=body or {'oauth_query':QUERY},headers=self.headers if headers is None else headers)
    def test_pages_have_strict_csp_and_no_tokens(self):
        for path in ('/auth/login','/auth/consent'):
            response=self.client.get(path);self.assertEqual(response.status_code,200);self.assertIn("frame-ancestors 'none'",response.headers['content-security-policy']);self.assertIn('/auth/app.js',response.text);self.assertNotIn('access_token',response.text)
    def test_signin_passes_exact_signed_query_and_sets_httponly_session(self):
        with patch.object(portal.account,'_upstream',AsyncMock(return_value=httpx.Response(200,json={'url':BASE+'/auth/consent?'+QUERY,'token':'not-for-browser'},headers={'set-cookie':'better-auth.session_token=fixture; Path=/; HttpOnly; Secure'}))) as upstream:
            res=self.call('sign-in',{'oauth_query':QUERY,'email':'fixture@example.com','password':'example-only'});self.assertEqual(res.status_code,200,res.text);self.assertEqual(res.json(),{'ok':True,'url':BASE+'/auth/consent?'+QUERY});self.assertIn('HttpOnly',res.headers['set-cookie']);self.assertNotIn('not-for-browser',res.text);self.assertEqual(upstream.call_args.args[2],'sign-in/email');self.assertEqual(upstream.call_args.args[3]['oauth_query'],QUERY)
    def test_details_consent_and_deny_require_session_and_provider_callback(self):
        with patch.object(portal.account,'verified_user',AsyncMock(return_value={'id':'test'})),patch.object(portal.account,'_upstream',AsyncMock(return_value=httpx.Response(200,json={'client_id':CLIENT,'client_name':'QA client','client_uri':'https://client.example'}))) as upstream:
            r=self.call('details');self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['client_host'],'client.example');self.assertEqual(r.json()['redirect_uri'],CALLBACK);self.assertEqual(r.json()['scopes'],['openid','offline_access']);self.assertTrue(upstream.call_args.args[2].startswith('oauth2/public-client?'))
            for allow,result in [(True,'code=approved'),(False,'error=access_denied')]:
                upstream.return_value=httpx.Response(200,json={'url':CALLBACK+'&state=state-test&'+result})
                r=self.call('consent',{'oauth_query':QUERY,'accept':allow});self.assertEqual(r.status_code,200,r.text);self.assertEqual(upstream.call_args.args[3],{'oauth_query':QUERY,'accept':allow})
    def test_cross_origin_missing_session_wrong_resource_and_bad_redirect_rejected(self):
        with patch.object(portal.account,'_upstream',AsyncMock()) as upstream:
            self.assertEqual(self.call('continue',headers={'Origin':'https://evil.invalid'}).status_code,403)
            self.assertEqual(self.call('continue',{'oauth_query':QUERY+'&resource=other'}).status_code,400)
            with patch.object(portal.account,'verified_user',AsyncMock(return_value=None)):
                self.assertEqual(self.call('consent',{'oauth_query':QUERY,'accept':True}).status_code,401)
            upstream.assert_not_awaited()
        with patch.object(portal.account,'verified_user',AsyncMock(return_value={'id':'test'})),patch.object(portal.account,'_upstream',AsyncMock()) as upstream:
            for url in ('https://evil.invalid/callback?code=abc&state=state-test',CALLBACK+'&code=abc&state=wrong','javascript:alert(1)',CALLBACK+'&code=abc&error=bad&state=state-test'):
                upstream.return_value=httpx.Response(200,json={'url':url});r=self.call('consent',{'oauth_query':QUERY,'accept':True});self.assertEqual(r.status_code,503);self.assertNotIn(url,r.text)
