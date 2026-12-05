"""P7 (batch 3): the checker's files, copied unchanged from <book dir>/checker/ to the site's checker/ folder.

<book dir>/checker/ holds, as downloaded:
  zipformer_p_arabic_v3.1.int8.onnx, tokens.txt, LICENSE   from huggingface.co/Quran-Lab/zipformer_p-arabic-v3 (NPL-1.3)
  ort/ort.wasm.min.js, ort/ort-wasm-simd-threaded.mjs, ort/ort-wasm-simd-threaded.wasm, ort/LICENSE
                                                           from npm onnxruntime-web@1.31.1 dist/ (MIT)
zf-manifest.json is written here from the model's own inputs and metadata (onnxruntime-web cannot read them);
it needs `pip install onnx`.
"""
import hashlib
import json
import os
import shutil

MODEL = 'zipformer_p_arabic_v3.1.int8.onnx'
MODEL_SHA256 = '31755836528da336a6192121cd7bc82cb41752dddb65566fd000b89c8686da6b'
ORT = ['ort.wasm.min.js', 'ort-wasm-simd-threaded.mjs', 'ort-wasm-simd-threaded.wasm', 'LICENSE']


def manifest(model_path, tokens_path):
    import onnx
    m = onnx.load(model_path, load_external_data=False)
    meta = {p.key: p.value for p in m.metadata_props}
    types = {1: 'float32', 7: 'int64'}
    inputs = [{'name': i.name, 'shape': [d.dim_value or 1 for d in i.type.tensor_type.shape.dim], 'type': types[i.type.tensor_type.elem_type]}
              for i in m.graph.input]
    blank = next(int(l.split()[-1]) for l in open(tokens_path, encoding='utf-8') if l.startswith('<blank>'))
    return {'model': MODEL, 'tokens': 'tokens.txt', 'T': int(meta['T']), 'step': int(meta['decode_chunk_len']), 'blank': blank,
            'inputs': inputs, 'meta': {k: meta[k] for k in ('model_type', 'comment', 'version')}}


def copy(src, dst):
    sha = hashlib.sha256(open(os.path.join(src, MODEL), 'rb').read()).hexdigest()
    assert sha == MODEL_SHA256, 'the checker model changed: ' + sha
    os.makedirs(os.path.join(dst, 'ort'), exist_ok=True)
    for f in (MODEL, 'tokens.txt', 'LICENSE'):
        shutil.copy(os.path.join(src, f), os.path.join(dst, f))
    for f in ORT:
        shutil.copy(os.path.join(src, 'ort', f), os.path.join(dst, 'ort', f))
    json.dump(manifest(os.path.join(src, MODEL), os.path.join(src, 'tokens.txt')), open(os.path.join(dst, 'zf-manifest.json'), 'w'))
