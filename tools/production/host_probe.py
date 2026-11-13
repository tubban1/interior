"""Portable, read-only resource probe for a local Mac/Windows production host."""
from __future__ import annotations
import argparse, json, os, platform, shutil, subprocess

def probe():
    total=available=cpu=None
    try:
        if os.name == "nt":
            out=subprocess.check_output(["powershell.exe","-NoProfile","-NonInteractive","-Command","$o=Get-CimInstance Win32_OperatingSystem;Write-Output ([string]$o.TotalVisibleMemorySize+','+[string]$o.FreePhysicalMemory)"],text=True,stderr=subprocess.DEVNULL,timeout=8).strip()
            total_kb,free_kb=out.splitlines()[-1].split(",")
            total=int(total_kb)*1024; available=int(free_kb)*1024
        else:
            import sys
            if sys.platform=="darwin":
                try: total=int(subprocess.check_output(["sysctl","-n","hw.memsize"],text=True,stderr=subprocess.DEVNULL).strip())
                except (OSError,ValueError,subprocess.SubprocessError):
                    info=subprocess.check_output(["system_profiler","SPHardwareDataType"],text=True,stderr=subprocess.DEVNULL)
                    line=next(x for x in info.splitlines() if "Memory:" in x)
                    amount,unit=line.split("Memory:",1)[1].strip().split()[:2]
                    total=int(float(amount)*({"GB":1024**3,"MB":1024**2,"TB":1024**4}[unit.upper()]))
                vm=subprocess.check_output(["vm_stat"],text=True)
                import re
                page=int(re.search(r"page size of (\d+) bytes",vm).group(1))
                available=sum(int(vm.split(label+":")[1].splitlines()[0].strip().strip("."))*page for label in ("Pages free","Pages inactive","Pages speculative"))
            else:
                fields={}
                with open("/proc/meminfo",encoding="ascii") as f:
                    for line in f:
                        k,v,*_=line.split(); fields[k.rstrip(":")]=int(v)*1024
                total=fields.get("MemTotal"); available=fields.get("MemAvailable")
        cpu=os.cpu_count()
    except (OSError,ValueError,IndexError,KeyError,subprocess.SubprocessError):
        pass
    cpu=cpu or os.cpu_count()
    try:
        if os.name=="nt": out=subprocess.check_output(["tasklist","/FO","CSV","/NH"],text=True,stderr=subprocess.DEVNULL); busy=any(x.lower().startswith('"blender') for x in out.splitlines())
        else: busy=subprocess.run(["pgrep","-i","-x","Blender"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
    except (OSError,subprocess.SubprocessError): busy=None
    cpu_load=None
    try:
        if os.name == "nt":
            raw=subprocess.check_output(["powershell.exe","-NoProfile","-NonInteractive",
                "-Command","Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average | Select-Object -ExpandProperty Average"],
                text=True,stderr=subprocess.DEVNULL,timeout=8).strip()
            cpu_load=float(raw.splitlines()[-1])
        else:
            cpu_load=min(100.0,100.0*os.getloadavg()[0]/max(1,cpu))
    except (OSError,ValueError,IndexError,subprocess.SubprocessError):
        cpu_load=None
    gpu=None
    if shutil.which("nvidia-smi"):
        try: gpu=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.free","--format=csv,noheader"],text=True,stderr=subprocess.DEVNULL).strip().splitlines()
        except subprocess.SubprocessError: pass
    return {"schema_version":"interior.host_probe.v1","host":platform.node(),"platform":platform.system().lower(),"physical_ram_bytes":total,"available_ram_bytes":available, "cpu_count":cpu,"cpu_load_pct":round(cpu_load,1) if cpu_load is not None else None,
            "blender_busy":busy,"gpu_optional":gpu}

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--out"); a=p.parse_args(); data=probe(); raw=json.dumps(data,sort_keys=True,indent=2)+"\n"
    if a.out: open(a.out,"w",encoding="utf8").write(raw)
    print(raw,end="")
