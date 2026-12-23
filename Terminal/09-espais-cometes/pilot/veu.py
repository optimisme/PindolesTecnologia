"""Locució catalana local amb StyleTTS2 del BSC, distribució ONNX de Phoonnx."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import espeakng_loader
import numpy as np
import onnxruntime as ort
from phonemizer.backend import EspeakBackend
from phonemizer.backend.espeak.wrapper import EspeakWrapper
from scipy.io.wavfile import write, read

base = Path(__file__).resolve().parent
os.chdir(base)
build = Path('build')
build.mkdir(exist_ok=True)
for f in ['model.onnx', 'config.json', 'pau.bin', 'ona.bin']:
    if not (build / f).exists():
        url = f'https://huggingface.co/Phoonnx/styletts2-ca-bsc_lt-espeak/resolve/main/{f}'
        subprocess.run(['curl', '-fsSL', '--retry', '2', url, '-o', str(build / (f+'.part'))], check=True)
        (build / (f+'.part')).replace(build / f)

# Evitem el límit de longitud dels camins de la biblioteca d'eSpeak.
temp = TemporaryDirectory()
EspeakWrapper.set_library(espeakng_loader.get_library_path())
EspeakWrapper.set_data_path(shutil.copytree(espeakng_loader.get_data_path(), temp.name+'/espeak-ng-data'))
ph = EspeakBackend('ca', preserve_punctuation=True, with_stress=True)
ids = json.loads((build/'config.json').read_text())['phoneme_id_map']
opts = ort.SessionOptions()
opts.intra_op_num_threads = 4
session = None
clips = []
for key, voice, speed, pause, text, *override in json.loads(Path('guio.json').read_text()):
    spoken = override[0] if override else text
    ipa = ph.phonemize([spoken.replace('’', "'")], strip=True)[0]
    sig = hashlib.sha256(f'{voice} {speed} {ipa}'.encode()).hexdigest()[:10]
    path = build / f'{key}-{sig}.wav'
    if not path.exists():
        print(key, ipa, flush=True)
        if session is None:
            session = ort.InferenceSession(str(build/'model.onnx'), opts, providers=['CPUExecutionProvider'])
        y, = session.run(None, {
            'tokens': np.array([[0]+[ids[x] for x in ipa if x in ids]+[0]], dtype=np.int64),
            'style': np.fromfile(build/(voice+'.bin'), np.float32).reshape(1,-1),
            'speed': np.array([speed], np.float32)})
        active = np.nonzero(abs(y) > abs(y).max()*.008)[0]
        y = y[max(0,active[0]-1800):active[-1]+2300]
        y[:240] *= np.linspace(0,1,240)
        y[-480:] *= np.linspace(1,0,480)
        write(path, 24000, (y * (29000/abs(y).max())).astype(np.int16))
    rate, y = read(path)
    clips.append(dict(key=key, voice=voice, text=text, file=str(path), length=len(y)/rate, pause=pause))
(build/'clips.json').write_text(json.dumps(clips, ensure_ascii=False, indent=2))
