"""Preserve existing runs and application with verified checksums, without training."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from project_data_paths import image_path


def inventory(folder):
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob('*')) if p.is_file()}


def main():
    source = image_path('old_data_trash/old model/runs').resolve()
    archive = image_path('old_data_trash/old model/old model').resolve()
    if archive.exists() or not source.exists():
        raise SystemExit('Archive already exists or source runs are missing; nothing moved.')
    archive.mkdir(parents=True)
    before = inventory(source)
    shutil.copy2(ROOT/'model_web_app.py',archive/'model_web_app.py')
    shutil.copytree(ROOT/'web_interface',archive/'web_interface')
    shutil.copytree(ROOT/'scripts',archive/'scripts',ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(ROOT/'docs',archive/'docs')
    shutil.move(str(source),str(archive/'runs'))
    after = inventory(archive/'runs')
    if before != after:
        raise RuntimeError('Archive checksum verification failed. Inspect preserved archive.')
    (archive/'checksums.json').write_text(json.dumps(after,indent=2),encoding='utf-8')
    (archive/'README.md').write_text(
        '# Archived models\n\nAll existing runs were moved here with SHA-256 verification. '
        'The existing application, scripts and documentation were copied before changes. '
        'Dataset folders remain at the project root. Historical reports/configs retain their original paths.\n\n'
        'From the project root, launch the archived application with:\n\n'
        '```powershell\n& C:/Users/TUF/radioconda/python.exe "old model/model_web_app.py"\n```\n\n'
        'Requires a Python environment with Ultralytics installed.\n',encoding='utf-8')
    print(f'Archived and verified {len(after)} files; application snapshot preserved.')


if __name__=='__main__':
    main()
