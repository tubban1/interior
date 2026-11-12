#!/usr/bin/env python3
"""S6 private cross-host candidate relay: authenticated, TLS-only, SHA-pinned.

Usage:
  serve --bind <Mac LAN IP> --port <port> --cert <SAN cert> --key <key>
        --token-file <private secret> --inbox <Mac QA dir> --max-uploads 1
  send --url https://<Mac LAN IP>:<port> --ca-cert <public cert>
       --token-file <private secret> --glb <Windows candidate>
       --expected-sha <sha256> --run-id <run_id>
  send-batch --queue <04_visual_browser_queue.json> ... --receipt <json>

No public tunnel, cloud publishing, downloading or human approval.
Uses Python stdlib only. All transfer bytes SHA-verified on BOTH machines.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import hmac
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import re
import socket
import ssl
import sys
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

RUN_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,139}$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
MAX_SIZE = 50 * 1024 * 1024


def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def secret(path):
    text = Path(path).read_text(encoding="ascii").strip()
    if len(text) < 48 or len(text) > 512:
        raise ValueError("Invalid relay token length")
    return text


def send(args, run_id, path, expected):
    if not RUN_RE.fullmatch(run_id) or not SHA_RE.fullmatch(expected):
        raise ValueError("Bad task identity or hash")
    file=Path(path).resolve()
    if not file.is_file() or file.suffix.lower() != ".glb":
        raise ValueError("Missing GLB file")
    size=file.stat().st_size
    if not 0 < size <= MAX_SIZE:
        raise ValueError("Invalid GLB size")
    calculated=sha(file)
    if calculated!=expected:
        raise ValueError(f"Local GLB sha mismatch {run_id}")
    if not args.url.startswith("https://") or "@" in args.url:
        raise ValueError("Require HTTPS without URL credentials")
    ctx=ssl.create_default_context(cafile=args.ca_cert)
    # urllib requires explicit data; max 50 MiB, one model at a time.
    request=Request(args.url.rstrip("/")+"/candidate/"+run_id,
        data=file.read_bytes(),method="PUT",
        headers={"Authorization":"Bearer "+secret(args.token_file),
                 "X-Asset-SHA256":expected,
                 "Content-Type":"model/gltf-binary",
                 "X-Source-Host":"windows"})
    try:
        with urlopen(request,context=ctx,timeout=90) as response:
            obj=json.loads(response.read().decode("utf8"))
    except HTTPError as e:
        raise RuntimeError(f"Relay rejected {run_id} HTTP {e.code}") from e
    if obj.get("glb_sha256")!=expected or obj.get("bytes")!=size or obj.get("run_id")!=run_id:
        raise RuntimeError("Remote receipt inconsistent")
    return {"run_id":run_id,"glb_sha256":expected,"bytes":size,
            "local_glb":str(file),"remote_receipt":obj,"transferred_at":stamp()}


class Relay(HTTPServer):
    allow_reuse_address=False
    def __init__(self,addr,handler,inbox,token,max_uploads):
        super().__init__(addr,handler)
        self.inbox=inbox.resolve()
        self.token=token
        self.max_uploads=max_uploads
        self.accepted=0


class Receiver(BaseHTTPRequestHandler):
    def log_message(self,fmt,*args):
        # Suppress the authorization header and per-connection details.
        return

    def reply(self,status,obj):
        data=json.dumps(obj).encode("utf8")
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_PUT(self):
        match=re.fullmatch(r"/candidate/([a-zA-Z0-9][a-zA-Z0-9_-]{0,139})",self.path)
        if not match:
            return self.reply(404,{"error":"unknown route"})
        given=self.headers.get("Authorization","")
        if not hmac.compare_digest(given,"Bearer "+self.server.token):
            return self.reply(401,{"error":"unauthorized"})
        digest=self.headers.get("X-Asset-SHA256","")
        if not SHA_RE.fullmatch(digest):
            return self.reply(400,{"error":"invalid SHA"})
        try:
            length=int(self.headers.get("Content-Length","0"))
        except ValueError:
            length=0
        if not 0 < length <= MAX_SIZE:
            return self.reply(413,{"error":"invalid length"})
        run=match.group(1)
        outdir=self.server.inbox/run
        outdir.mkdir(parents=True,exist_ok=True)
        target=outdir/(digest+".glb")
        if target.exists():
            if target.stat().st_size==length and sha(target)==digest:
                self.server.accepted+=1
                return self.reply(200,{"run_id":run,"glb_sha256":digest,"bytes":length,"status":"already_present"})
            return self.reply(409,{"error":"existing SHA-named file mismatch"})
        tmp=outdir/(digest+".upload.part")
        hasher=hashlib.sha256()
        remaining=length
        try:
            with tmp.open("xb") as out:
                while remaining:
                    chunk=self.rfile.read(min(1<<20,remaining))
                    if not chunk:
                        raise ConnectionError("Incomplete upload")
                    remaining-=len(chunk)
                    hasher.update(chunk)
                    out.write(chunk)
            if hasher.hexdigest()!=digest:
                tmp.unlink(missing_ok=True)
                return self.reply(422,{"error":"GLB sha mismatch after transfer"})
            tmp.replace(target)
            obj={"run_id":run,"glb_sha256":digest,"bytes":length,"status":"qa_candidate_not_published",
                 "received_at":stamp(),"local_path":str(target)}
            (outdir/"relay_receipt.json").write_text(json.dumps(obj,indent=2)+"\n",encoding="utf8")
            self.server.accepted+=1
            self.reply(201,obj)
        except Exception:
            tmp.unlink(missing_ok=True)
            self.reply(400,{"error":"failed to receive payload"})

    def do_GET(self):
        self.reply(404,{"error":"uploads only"})


def serve(args):
    inbox=Path(args.inbox).resolve()
    inbox.mkdir(parents=True,exist_ok=True)
    if args.max_uploads < 1 or args.max_uploads > 200:
        raise ValueError("Invalid max uploads")
    server=Relay((args.bind,args.port),Receiver,inbox,secret(args.token_file),args.max_uploads)
    context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version=ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(args.cert,args.key)
    server.socket=context.wrap_socket(server.socket,server_side=True)
    server.timeout=4
    deadline=time.monotonic()+max(20,min(args.idle_seconds,1200))
    print(json.dumps({"status":"listening","bind":args.bind,"port":args.port,"inbox":str(inbox),
                      "max_uploads":args.max_uploads}),flush=True)
    try:
        while server.accepted<args.max_uploads and time.monotonic()<deadline:
            server.handle_request()
    finally:
        server.server_close()
    print(json.dumps({"status":"closed","uploads":server.accepted}),flush=True)
    return 0 if server.accepted==args.max_uploads else 3


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="mode",required=True)
    s=sub.add_parser("serve")
    for k in ("bind","cert","key","inbox","token-file"):s.add_argument("--"+k,required=True)
    s.add_argument("--port",type=int,required=True)
    s.add_argument("--max-uploads",type=int,default=1)
    s.add_argument("--idle-seconds",type=int,default=180)
    for name in ("send","send-batch"):
        c=sub.add_parser(name)
        for k in ("url","ca-cert","token-file"):c.add_argument("--"+k,required=True)
        c.add_argument("--receipt")
        if name=="send":
            for k in ("run-id","glb","expected-sha"):c.add_argument("--"+k,required=True)
        else:
            c.add_argument("--queue",required=True)
    args=p.parse_args()
    if args.mode=="serve":return serve(args)
    if args.mode=="send":
        result=send(args,args.run_id,args.glb,args.expected_sha)
        print(json.dumps(result));return 0
    queue=json.loads(Path(args.queue).read_text(encoding="utf8"))
    if queue.get("status")!="pending_not_dispatched":
        raise ValueError("Invalid S6 queue")
    items=[]
    for task in queue["tasks"]:
        try:
            one=send(args,task["run_id"],task["evidence"]["glb"],task["glb_sha256"])
            items.append({"status":"transferred",**one})
            print(json.dumps({"run_id":one["run_id"],"status":"transferred"}),flush=True)
        except (OSError,ValueError,RuntimeError,URLError) as e:
            items.append({"status":"failed","run_id":task.get("run_id"),"error":str(e)})
            print(json.dumps({"run_id":task.get("run_id"),"status":"failed"}),flush=True)
    receipt={"batch_id":queue["batch_id"],"timestamp":stamp(),"items":items,
             "all_transferred":all(x["status"]=="transferred" for x in items)}
    if args.receipt:
        out=Path(args.receipt);out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf8")
    print(json.dumps({"batch_id":queue["batch_id"],"count":len(items),
                      "transferred":sum(x["status"]=="transferred" for x in items)}))
    return 0 if receipt["all_transferred"] else 2


if __name__=="__main__":
    try:raise SystemExit(main())
    except (OSError,ValueError,RuntimeError,ssl.SSLError) as e:
        print(json.dumps({"error":str(e)}),file=sys.stderr)
        raise SystemExit(2)
