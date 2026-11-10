import subprocess,pathlib,hashlib,sys,time
base=pathlib.Path(__file__).resolve().parents[1]
blend=r"C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
for fam,form in [('armchair','lounge'),('cabinet','tv_console'),('bed','platform')]:
    hashes=[]
    for i in range(3):
        out=base/'output'/'task11'/'thread_probe'/('run'+str(i+1))
        cmd=[blend,'-b','-t','1','--python',str(base/'tools'/'task11_one.py'),'--','--family',fam,'--form',form,'--dest',str(out)]
        r=subprocess.run(cmd,cwd=base,capture_output=True,timeout=100)
        files=list(out.glob(f'{fam}_{form}_*/item.glb'))
        hashes.append(hashlib.sha256(files[0].read_bytes()).hexdigest()[:16] if r.returncode==0 and files else 'FAIL:'+str(r.returncode))
        print(fam,form,i+1,hashes[-1],flush=True)
    print('RESULT',fam,form,len(set(hashes))==1,flush=True)
