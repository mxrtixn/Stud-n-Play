"""Download the optional model weights explicitly, before serving requests."""
import argparse
import os
from pathlib import Path

from portable import load_dotenv


def whisper():
    from faster_whisper.utils import download_model

    model = os.getenv('HF_WHISPER_MODEL', 'small.en').strip()
    if not Path(model).is_dir():
        download_model(model)


def minilm():
    from huggingface_hub import snapshot_download

    snapshot_download('sentence-transformers/all-MiniLM-L6-v2', allow_patterns=[
        '*.json', '*.txt', 'model.safetensors',
    ])


def kokoro():
    import subprocess
    import sys
    from importlib.util import find_spec
    from huggingface_hub import hf_hub_download

    if find_spec('en_core_web_sm') is None:
        subprocess.run([sys.executable, '-m', 'spacy', 'download', 'en_core_web_sm'], check=True)
    for filename in ('config.json', 'kokoro-v1_0.pth', 'voices/af_heart.pt'):
        hf_hub_download('hexgrad/Kokoro-82M', filename)


def main():
    load_dotenv(Path(__file__).resolve().parents[1] / '.env')
    tasks = {'whisper': whisper, 'minilm': minilm, 'kokoro': kokoro}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('models', nargs='*', metavar='MODEL',
                        help='whisper, minilm or kokoro. Omit to prepare all three.')
    selected = parser.parse_args().models or list(tasks)
    if any(name not in tasks for name in selected):
        parser.error('Choose whisper, minilm or kokoro.')
    failures = False
    for name in selected:
        try:
            tasks[name]()
            print(f'{name}: model files are ready.', flush=True)
        except Exception as exc:
            failures = True
            print(f'{name}: preparation failed ({type(exc).__name__}).', flush=True)
    return int(failures)


if __name__ == '__main__':
    raise SystemExit(main())
