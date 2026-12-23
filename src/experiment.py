import json
import random
import subprocess
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import torch

RUNS_DIR = Path(__file__).resolve().parents[1]/'runs'

def set_seed(seed: int =42) -> None:
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)

def git_commit() -> str:
    return subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, check=False).stdout.strip()

def start_run(name: str, config: dict, splits: dict[str, pd.DataFrame]) -> Path:
    run_dir = RUNS_DIR / f'{datetime.now():%Y%m%d-%H%M%S}_{name}'
    run_dir.mkdir(parents=True)
    record = {
        'name': name, 'metrics': None, 'commit': git_commit(), 'config': config, 'splits': {k: sorted(v['SampleIDHarm'].unique()) for k, v in splits.items()} 
    }
    (run_dir/ 'run.json').write_text(json.dumps(record, indent=2, default=str))
    return run_dir

def save_metrics(run_dir: Path, metrics: dict) -> None:
    path = run_dir / 'run.json'
    record = json.loads(path.read_text())
    record['metrics'] = metrics
    path.write_text(json.dumps(record, indent=2, default=str))

def collect_runs() -> pd.DataFrame:
    #Uma linha por run: depois vira uma tabela de resultados do README
    rows = []
    for p in sorted(RUNS_DIR.glob('*/run.json')):
        r = json.loads(p.read_text())
        rows.append({'run': p.parent.name, 'name': r['name'], **(r['metrics'] or {})})
    return pd.DataFrame(rows)
