#!/usr/bin/env python3
"""Install the current-user macOS launchd night factory (no sudo)."""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import plistlib
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
LABEL="co.world2.interior.nightfactory.mac"
PLIST=Path.home()/"Library"/"LaunchAgents"/(LABEL+".plist")
PYTHON=Path("/opt/homebrew/bin/python3")
LOGDIR=ROOT/"output"/"night_factory"


def call(*args):
    return subprocess.run(["launchctl",*args],capture_output=True,text=True)


def spec():
    if not PYTHON.is_file() or not (ROOT/"tools"/"night_factory"/"worker.py").is_file():
        raise RuntimeError("Missing Python or Night Factory")
    events=[{"Hour":0,"Minute":30}]
    for h in range(1,9):
        events.extend(({"Hour":h,"Minute":0},{"Hour":h,"Minute":30}))
    return {
        "Label":LABEL,
        "ProgramArguments":[str(PYTHON),str(ROOT/"tools"/"night_factory"/"worker.py"),
                            "tick","--host","mac","--timeout-seconds","7200",
                            "--max-per-night","12"],
        "WorkingDirectory":str(ROOT),
        "StartCalendarInterval":events,
        "RunAtLoad":True,
        "KeepAlive":False,
        "ProcessType":"Background",
        "Nice":10,
        "StandardOutPath":str(LOGDIR/"launchd.stdout.log"),
        "StandardErrorPath":str(LOGDIR/"launchd.stderr.log"),
        "EnvironmentVariables":{"PYTHONUNBUFFERED":"1"},
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("install","status","remove"))
    args=p.parse_args()
    domain="gui/"+str(os.getuid())
    target=domain+"/"+LABEL
    if args.command=="status":
        result=call("print",target)
        print("PLIST",PLIST,"EXISTS",PLIST.is_file())
        print(result.stdout[-2000:] or result.stderr[-2000:])
        return 0 if result.returncode==0 else 2
    if args.command=="remove":
        call("bootout",target)
        if PLIST.exists():
            PLIST.unlink()
        print("REMOVED",PLIST)
        return 0
    config=spec()
    LOGDIR.mkdir(parents=True,exist_ok=True)
    PLIST.parent.mkdir(parents=True,exist_ok=True)
    if PLIST.is_file():
        current=plistlib.loads(PLIST.read_bytes())
        if current.get("Label")!=LABEL:
            raise RuntimeError("Unexpected existing plist label")
        call("bootout",target)
    with PLIST.open("wb") as f:
        plistlib.dump(config,f)
    lint=subprocess.run(["plutil","-lint",str(PLIST)],capture_output=True,text=True)
    if lint.returncode:
        raise RuntimeError("Invalid plist: "+lint.stdout+lint.stderr)
    result=call("bootstrap",domain,str(PLIST))
    if result.returncode:
        raise RuntimeError("bootstrap failed: "+result.stderr)
    print("INSTALLED",PLIST)
    print("LABEL",LABEL,"TRIGGERS",len(config["StartCalendarInterval"]))
    print("ACTIVE",call("print",target).returncode==0)
    return 0


if __name__=="__main__":
    try:
        sys.exit(main())
    except (OSError,RuntimeError) as exc:
        print("INSTALL_FAILED",exc,file=sys.stderr)
        sys.exit(2)
