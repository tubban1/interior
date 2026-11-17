#!/usr/bin/env python3
"""Read real GLB/Blender work-slot evidence for an indoor-only S0 night shift."""
from __future__ import annotations
from datetime import datetime, timezone
import argparse, hashlib, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
TASKS=ROOT/'catalog/s0_indoor_priority_worklist.v1.json'
RUNS=ROOT/'output/component_factory/runs'
OUTPUT=ROOT/'output/night_20261117/status.json'

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for part in iter(lambda:f.read(1048576),b''):h.update(part)
    return h.hexdigest()

def scan():
    planned=json.loads(TASKS.read_text())['tasks']
    allowed={(t['family_id'],t['form']):t for t in planned}
    found={}
    if RUNS.exists():
        for folder in sorted(RUNS.iterdir()):
            if not folder.is_dir() or not (folder/'inspection.json').is_file():
                continue
            try:
                ins=json.loads((folder/'inspection.json').read_text())
                built=json.loads((folder/'build.json').read_text())
                imported=json.loads((folder/'import_check.json').read_text())
                key=(ins['family'],ins['form'])
                glb=Path(ins['file'])
                if (key not in allowed or not ins.get('ok') or
                    not ins.get('blender_reimport') or
                    built.get('status') not in ('built','candidate_verified') or
                    not imported.get('ok') or not glb.is_file() or
                    not ins['file_sha256']==imported.get('sha256')==sha(glb)):
                    continue
                qa=folder/'qa'
                images=sorted(qa.glob('*.png')) if qa.is_dir() else []
                report=qa/'reimport_report.json'
                qa_data=json.loads(report.read_text()) if report.is_file() else {}
                totals=qa_data.get('totals',{})
                machine_qa=bool(
                    qa_data.get('sha256')==ins['file_sha256']
                    and isinstance(qa_data.get('max_bbox_error_cm'),(int,float))
                    and qa_data['max_bbox_error_cm']<=1.0
                    and qa_data.get('all_meshes_have_uv') is True
                    and not qa_data.get('white_untextured_materials')
                    and len(images)>=2
                    and all(totals.get(metric)==0 for metric in (
                        'degenerate_triangles','duplicate_triangles',
                        'opposed_corner_normals','welded_nonmanifold_edges',
                        'welded_boundary_edges'))
                )
                found[key]={'family_id':key[0], 'form':key[1],
                            'stage2_status':'candidate_verified',
                            'glb_sha256':ins['file_sha256'],
                            'source_commit':built.get('source_commit'),
                            'glb_file':str(glb),
                            'machine_qa_passed':machine_qa,
                            'image_sha256':{p.name:sha(p) for p in images},
                            'stage3_independent_vision':'not_evidenced',
                            'stage4_published':False,
                            'run_id':folder.name}
            except (OSError,ValueError,KeyError,TypeError,json.JSONDecodeError):
                continue
    outstanding=[{'rank':t['rank'],'family_id':t['family_id'],
                  'form':t['form'],'source':t['source'],
                  'needs':t['form_authoring_status']}
                 for t in planned if (t['family_id'],t['form']) not in found]
    return {'schema_version':'interior.indoor_night_status.v1',
            'at_utc':datetime.now(timezone.utc).isoformat(),
            'source_queue_sha256':sha(TASKS),'planned_family_targets':len(planned),
            'S2_candidates_technically_verified':len(found),
            'S3_ready_verified_by_this_scan':0,'stage4_published_by_this_scan':0,
            'verified_candidates':list(found.values()),
            'next_missing_targets':outstanding[:30],
            'note':'Only S2 counts exact local GLB SHA, reimport and optional real QA images. No automatic S3 or Stage4 admission.'}

def main():
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,default=OUTPUT);o=a.parse_args()
    report=scan();o.out.parent.mkdir(parents=True,exist_ok=True)
    temp=o.out.with_suffix('.tmp');temp.write_text(json.dumps(report,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
    temp.replace(o.out)
    print(json.dumps({'S2':report['S2_candidates_technically_verified'],
      'first_missing':report['next_missing_targets'][:3],
      'sha':[t['glb_sha256'] for t in report['verified_candidates']]},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
