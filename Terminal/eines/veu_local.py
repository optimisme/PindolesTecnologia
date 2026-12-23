"""Locució catalana local (StyleTTS2 del BSC, distribució ONNX de Phoonnx) per a eines/dialeg.py.

S’executa amb el Python de `eines/build/veu/venv` (vegeu requirements-dialeg.txt), a part del de
la resta del projecte. Llegeix una petició JSON per línia i respon amb una altra línia:

    {"text": "Què sortirà?", "qui": "pau", "velocitat": 1.0, "wav": "/camí/frase.wav"}
    {"durada": 1.42}

Un tros entre ‹ › ja són fonemes, i es diu tal qual: "Obro el ‹sˈerβər›."
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import espeakng_loader
import numpy as np
import onnxruntime as ort
from phonemizer.backend import EspeakBackend
from phonemizer.backend.espeak.wrapper import EspeakWrapper
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt

SR = 24000
MODEL = Path(__file__).resolve().parent/'build/veu'
ORIGEN = 'https://huggingface.co/Phoonnx/styletts2-ca-bsc_lt-espeak/resolve/main/'


def a_fonemes(text, motor):
    ipa = ''
    for k, tros in enumerate(re.split(r'‹([^›]+)›', text.replace('’', "'"))):
        if k % 2 == 0:
            if not tros.strip():
                continue
            enganxat = tros.lstrip()[0] in '.,;:!?'
            tros = motor.phonemize([tros], strip=True)[0]
            ipa += tros if enganxat else f' {tros}'
        else:
            ipa += f' {tros}'
    return ipa.strip()


def main():
    MODEL.mkdir(parents=True, exist_ok=True)
    for nom in ('model.onnx', 'config.json', 'ona.bin', 'pau.bin'):
        if not (MODEL/nom).exists():
            part = MODEL/f'{nom}.part'
            subprocess.run(['curl', '-fsSL', '--retry', '2', ORIGEN + nom, '-o', part], check=True)
            part.replace(MODEL/nom)
    with TemporaryDirectory() as temp:
        # eSpeak limita la longitud dels camins: les dades es copien a una carpeta de nom curt.
        EspeakWrapper.set_library(espeakng_loader.get_library_path())
        EspeakWrapper.set_data_path(shutil.copytree(espeakng_loader.get_data_path(), f'{temp}/espeak-ng-data'))
        fonemes = EspeakBackend('ca', preserve_punctuation=True, with_stress=True)
        ids = json.loads((MODEL/'config.json').read_text())['phoneme_id_map']
        opcions = ort.SessionOptions()
        opcions.intra_op_num_threads = 4
        sessio = ort.InferenceSession(str(MODEL/'model.onnx'), opcions, providers=['CPUExecutionProvider'])
        filtre = butter(2, 72, 'highpass', fs=SR, output='sos')
        for linia in sys.stdin:
            p = json.loads(linia)
            ipa = a_fonemes(p['text'], fonemes)
            y, = sessio.run(['waveform'], {
                'tokens': np.array([[0] + [ids[x] for x in ipa if x in ids] + [0]], dtype=np.int64),
                'style': np.fromfile(MODEL/f'{p["qui"]}.bin', np.float32).reshape(1, -1),
                'speed': np.array([p['velocitat']], np.float32)})
            y = y.ravel().astype(float)
            # Sense el silenci dels extrems, amb entrada i sortida suaus i el mateix nivell a cada frase.
            actiu = np.nonzero(abs(y) > abs(y).max() * .008)[0]
            y = sosfilt(filtre, y[max(0, actiu[0] - 1200):actiu[-1] + 2300])
            y[:240] *= np.linspace(0, 1, 240)
            y[-480:] *= np.linspace(1, 0, 480)
            y = np.tanh(y * .11 / np.sqrt(np.mean(y * y))) * .85
            write(p['wav'], SR, (y * 32767).astype(np.int16))
            print(json.dumps({'durada': len(y) / SR, 'ipa': ipa}), flush=True)


if __name__ == '__main__':
    main()
