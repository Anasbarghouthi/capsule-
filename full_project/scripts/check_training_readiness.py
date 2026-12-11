"""Verify prepared data and report training blockers without loading or training YOLO."""
import csv
import hashlib
import importlib.metadata
import json
import sys
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent))
from project_data_paths import image_path


def validate_label(path: Path) -> list[str]:
    problems=[]
    for line_number,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
        parts=line.split()
        if len(parts)!=5 or parts[0]!='0':
            problems.append(f'{path.name}:{line_number}: invalid YOLO columns/class')
            continue
        try:
            values=[float(value) for value in parts[1:]]
        except ValueError:
            problems.append(f'{path.name}:{line_number}: nonnumeric box')
            continue
        x,y,w,h=values
        if (not all(math.isfinite(value) for value in values) or w<=0 or h<=0 or
                min(x-w/2,y-h/2)<-1e-5 or max(x+w/2,y+h/2)>1.00001):
            problems.append(f'{path.name}:{line_number}: invalid box geometry')
    return problems


def main():
    dataset = image_path('full_project/datasets/polyp_v3')
    with (dataset/'manifest.csv').open(encoding='utf-8',newline='') as stream:
        rows=list(csv.DictReader(stream))
    errors=[]
    groups=defaultdict(set)
    pixels=defaultdict(set)
    accepted=[r for r in rows if r['status']=='accepted']
    for row in accepted:
        image=dataset/row['image']
        label=dataset/row['label']
        if not image.exists() or not label.exists():
            errors.append(row['id']+': missing image/label')
            continue
        if hashlib.sha256(image.read_bytes()).hexdigest()!=row['file_sha256']:
            errors.append(row['id']+': image checksum mismatch')
        errors.extend(row['id']+': '+problem for problem in validate_label(label))
        groups[row['group']].add(row['split'])
        pixels[row['pixel_sha256']].add(row['split'])
    if any(len(s)>1 for s in groups.values()):
        errors.append('Similarity group crosses splits')
    if any(len(s)>1 for s in pixels.values()):
        errors.append('Exact duplicate crosses splits')
    for split in ('train','val','test'):
        images={p.stem for p in (dataset/'images'/split).iterdir()}
        labels={p.stem for p in (dataset/'labels'/split).glob('*.txt')}
        expected={Path(r['image']).stem for r in accepted if r['split']==split}
        if images!=labels or images!=expected:
            errors.append(split+': materialized files do not match manifest')
    packages={}
    for name in ('Pillow','numpy','torch','torchvision','ultralytics'):
        try:
            packages[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name]=None
    cuda=False
    try:
        import torch
        cuda=torch.cuda.is_available()
    except ImportError:
        pass
    technical_blockers=[]
    if not cuda:
        technical_blockers.append('CUDA-enabled training environment is not ready.')
    if packages['ultralytics'] is None:
        technical_blockers.append('Ultralytics is not installed in this Python environment.')
    training_dirs=[ROOT/'runs'/'training'/'polyp_yolo26s_v1',
                   image_path('full_project/runs/training/polyp_yolo26s_v1')]
    report=dict(data_integrity_passed=not errors,errors=errors,verified_images=len(accepted),
                python=sys.executable,packages=packages,cuda_available=cuda,training_started=any(p.exists() for p in training_dirs),
                training_authorized=True,training_scope='exploratory conventional-endoscopy polyp detection',
                technical_training_ready=not errors and not technical_blockers,
                technical_blockers=technical_blockers,clinical_readiness=False,
                clinical_limitations=[
                    'Capsule data has not been incorporated; local data is conventional endoscopy.',
                    'Patient/video independence is unverified; current splits are provisional.',
                    'Medical label review and independent external evaluation remain outstanding.',
                    'The target is polyp, not pathology-confirmed cancer.'])
    (dataset/'reports'/'readiness.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
    if errors:
        raise SystemExit(1)


if __name__=='__main__':
    main()
