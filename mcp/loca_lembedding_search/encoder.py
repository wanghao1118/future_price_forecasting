"""Run on yitianyi in wh/forecast. Only SSH and a private Unix socket are used."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

WEIGHTS = "b5e0ce3470abf5ef3831aa1bd5553b486803e83251590ab7ff35a117cf6aad38"
MODEL = "BAAI/bge-m3@" + WEIGHTS
SOCKET = "encoder.sock"
DIM = 1024


def load():
    import torch
    from transformers import AutoTokenizer, XLMRobertaModel

    for name, expected in (
        ("pytorch_model.bin", WEIGHTS),
        ("config.json", "26159e7ad065073448460117eb24b7a4572f6f4e78eadff65dc0a11c052449fa"),
        ("tokenizer.json", "21106b6d7dab2952c1d496fb21d5dc9db75c28ed361a05f5020bbba27810dd08"),
        ("tokenizer_config.json", "a62b2b6784f990259fddef5f16388693a8043be4f69179e6a5257eeb3f9abac4"),
        ("special_tokens_map.json", "8c785abebea9ae3257b61681b4e6fd8365ceafde980c21970d001e834cf10835"),
        ("sentencepiece.bpe.model", "cfc8146abe2a0488e9e2a0c56de7952f7c11ab059eca145a0a727afce0db2865"),
    ):
        h = hashlib.sha256()
        with open(Path("model") / name, "rb") as source:
            for block in iter(lambda: source.read(1024 * 1024), b""):
                h.update(block)
        if h.hexdigest() != expected:
            raise RuntimeError("model file checksum mismatch: " + name)

    torch.set_num_threads(4)
    tokenizer = AutoTokenizer.from_pretrained("model", local_files_only=True)
    model = XLMRobertaModel.from_pretrained("model", local_files_only=True, dtype=torch.float16,
                                           add_pooling_layer=False).to("cuda").eval()

    @torch.inference_mode()
    def encode(texts):
        tokens = tokenizer(texts, padding=True, truncation=False, return_tensors="pt")
        if tokens["input_ids"].size(1) > 8192:
            raise ValueError("chunk too long")
        cls = model(**tokens.to("cuda")).last_hidden_state[:, 0].float()
        normalized = torch.nn.functional.normalize(cls, dim=1)
        if normalized.shape != (len(texts), DIM) or not torch.isfinite(normalized).all():
            raise ValueError("invalid model output")
        return normalized.cpu().numpy().astype("<f4", copy=False)
    return encode


def build(path):
    import gzip
    import numpy as np
    with gzip.open(path, "rt", encoding="utf-8") as src:
        data = [json.loads(line) for line in src]
    encode = load()
    out = np.memmap(path + ".part", dtype="<f4", mode="w+", shape=(len(data), DIM))
    order = sorted(range(len(data)), key=lambda n: len(data[n]))
    start = time.monotonic()
    for i in range(0, len(order), 64):
        indexes = order[i:i + 64]
        out[indexes] = encode([data[n] for n in indexes])
        if i % 2048 == 0 or i + 64 >= len(order):
            print(min(i + 64, len(order)), len(order), round(time.monotonic() - start, 1), flush=True)
    out.flush()
    os.replace(path + ".part", path + ".f32")
    print("sha256", hashlib.sha256(out).hexdigest(), flush=True)


def serve():
    # One model per host, even when multiple independent experiments start together.
    with open("encoder.lock", "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        Path(SOCKET).unlink(missing_ok=True)
        with socket.socket(socket.AF_UNIX) as server:
            server.bind(SOCKET)
            server.listen(32)
            server.settimeout(3600)
            encode = load()
            while True:
                try:
                    client, _ = server.accept()
                except socket.timeout:
                    return
                with client:
                    client.settimeout(15)
                    try:
                        line = client.makefile("rb").readline(4096)
                        text = json.loads(line)
                        if not isinstance(text, str) or not 1 <= len(text) <= 256:
                            raise ValueError("invalid query")
                        vector = encode([text])[0]
                        client.sendall(json.dumps(dict(model=MODEL, vector=vector.tolist())).encode() + b"\n")
                    except (ValueError, OSError):
                        continue


def query():
    line = sys.stdin.buffer.readline(4096)
    for attempt in range(50):
        with socket.socket(socket.AF_UNIX) as client:
            client.settimeout(90)
            try:
                client.connect(SOCKET)
            except (FileNotFoundError, ConnectionRefusedError):
                if not attempt:
                    with open("encoder.log", "ab") as log:
                        subprocess.Popen([sys.executable, __file__, "serve"], stdin=subprocess.DEVNULL,
                                         stdout=log, stderr=log, start_new_session=True)
                time.sleep(0.2)
                continue
            client.sendall(line)
            reply = client.makefile("rb").readline()
            if not reply:
                raise RuntimeError("encoder unavailable")
            sys.stdout.buffer.write(reply)
            return
    raise RuntimeError("encoder startup timed out")


if __name__ == "__main__":
    os.umask(0o077)
    if sys.argv[1] == "build":
        build(sys.argv[2])
    elif sys.argv[1] == "serve":
        serve()
    elif sys.argv[1] == "query":
        query()
