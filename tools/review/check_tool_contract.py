"""Freeze actual unified MCP discovery metadata, not the old deployed registry."""
from __future__ import annotations
import argparse
import asyncio
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'cloud'))
from mcp.types import ListToolsRequest
from unified_mcp import create_server, EDITOR_URI, TOOL_NAMES
import mcp_identity

SNAPSHOT=ROOT/'docs/contracts/openai_unified_oauth_candidate.json'
READ_ONLY={'get_capabilities','search_assets','plan_design','get_design','get_scene'}
DESTRUCTIVE={'edit_design','undo_design','delete_design'}

async def discover():
    server=create_server('https://interior.world2.co')
    response=await server._mcp_server.request_handlers[ListToolsRequest](ListToolsRequest(method='tools/list'))
    return [t.model_dump(by_alias=True,exclude_none=True,mode='json') for t in response.root.tools]

def extract():
    return {'schema_version':4,'status':'unified_mixed_oauth_candidate_not_submitted','tools':asyncio.run(discover())}

def validate_shape(snapshot):
    tools=snapshot['tools']
    assert [t['name'] for t in tools]==TOOL_NAMES
    for t in tools:
        n=t['name'];ann=t['annotations']
        assert t['title'] and t['description'] and len(t['description'])>=45,n
        assert ann['readOnlyHint'] is (n in READ_ONLY),n
        assert ann['destructiveHint'] is (n in DESTRUCTIVE),n
        assert ann['openWorldHint'] is False,n
        assert t['inputSchema']['type']=='object' and t['outputSchema']['type']=='object',n
        assert not set(t['inputSchema']['properties']) & {'project_key','owner_id','access_token','password','design_key'},n
        expected=[{'type':'noauth'}] if n in mcp_identity.PUBLIC_TOOLS else [{'type':'oauth2','scopes':['openid']}]
        assert t['securitySchemes']==expected and t['_meta']['securitySchemes']==expected,n
        if n in {'plan_design','create_design','get_scene'}:assert t['_meta']['ui']['resourceUri']==EDITOR_URI,n
    assert len({t['name'] for t in tools})==9

def main():
    p=argparse.ArgumentParser();p.add_argument('--update',action='store_true');p.add_argument('--submission-gate',action='store_true')
    args=p.parse_args();actual=extract();validate_shape(actual)
    if args.update:
        SNAPSHOT.write_text(json.dumps(actual,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    else:
        assert json.loads(SNAPSHOT.read_text('utf8'))==actual,'Unified contract drift: intentional changes require reviewed --update'
    print('PASS: actual unified tools/list, nine tools, annotations, input/output schemas, per-tool mixed auth, editor metadata')
    if args.submission_gate:
        print('BLOCKED: live provider OAuth, independent acceptance, production scan, domain challenge and publisher signoff not proven by static review')
        return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
