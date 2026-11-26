"""Gaoxin H3 still-image client. One POST per invocation."""
import argparse
import io
import json
import os
from pathlib import Path
import sys
import uuid
from urllib.parse import urlsplit

import requests
from PIL import Image

GATES = {"main": "https://api.gaoxin.net.cn/v1", "sh": "https://api-sh.gaoxin.net.cn/v1"}
MODELS = ("MiniMax-H3-Image", "qwen-image-2.1")
PREF = Path.home() / ".minimax-h3-image" / "defaults.json"


def dump(path, value):
    temp = path.with_suffix("." + uuid.uuid4().hex + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    temp.replace(path)


def fetch(task):
    url = json.loads((task / "response.json").read_text(encoding="utf-8"))["url"]
    target = urlsplit(url)
    if target.scheme != "https" or not target.hostname or target.username or target.password:
        raise ValueError("invalid_download_url")
    with requests.Session() as storage:
        storage.trust_env = False
        resp = storage.get(url, timeout=(10, 120), allow_redirects=False)
        resp.raise_for_status()
    with Image.open(io.BytesIO(resp.content)) as image:
        image.verify()
    with Image.open(io.BytesIO(resp.content)) as image:
        image.load()
        ext = {"PNG": "png", "JPEG": "jpg", "WEBP": "webp"}[image.format]
        path = task / ("image." + ext)
        temp = task / (uuid.uuid4().hex + ".tmp")
        temp.write_bytes(resp.content)
        temp.replace(path)
        return {"status": "success", "path": str(path.resolve()), "size": list(image.size)}


def run(a):
    if a.command == "resume":
        return fetch(Path(a.task))
    if a.command == "forget":
        PREF.unlink(missing_ok=True)
        return {"status": "forgotten"}
    saved = json.loads(PREF.read_text(encoding="utf-8")) if PREF.exists() else {}
    job = json.loads(Path(a.job).read_text(encoding="utf-8-sig")) if a.command == "generate" else {}
    gate = a.gateway or job.get("gateway") or saved.get("gateway") or "main"
    base = GATES[gate]
    model = a.model or job.get("model") or (saved.get("model") if saved.get("gateway") == gate else None)
    key = os.environ.get("GAOXIN_API_KEY")
    if not key:
        raise ValueError("configure_GAOXIN_API_KEY_locally")
    with requests.Session() as session:
        session.trust_env = False
        session.headers["Authorization"] = "Bearer " + key
        if a.command in ("models", "remember") or not model:
            r = session.get(base + "/models", timeout=(5, 25), allow_redirects=False)
            r.raise_for_status()
            listed = {item.get("id") for item in r.json()["data"]}
            options = [m for m in MODELS if m in listed]
            if a.command == "models" or not model:
                return {"status": "listed" if a.command == "models" else "selection_required", "models": options}
            if model not in options:
                raise ValueError("model_unavailable")
            PREF.parent.mkdir(parents=True, exist_ok=True)
            dump(PREF, {"gateway": gate, "model": model})
            return {"status": "remembered"}
        if model not in MODELS or not isinstance(job.get("prompt"), str) or not job["prompt"].strip():
            raise ValueError("invalid_model_or_prompt")
        task = (Path(job.get("output_dir", "outputs/minimax-h3-image")) / uuid.uuid4().hex).resolve()
        task.mkdir(parents=True)
        payload = {"model": model, "prompt": job["prompt"], "size": job.get("size", "1024x1024"), "n": 1}
        record = {"task": str(task), "model": model, "gateway": gate, "status": "result_unknown"}
        dump(task / "record.json", record)
        try:
            r = session.post(base + "/images/generations", json=payload, timeout=(10, 360), allow_redirects=False)
            record["http_status"] = r.status_code
            if r.status_code == 200:
                dump(task / "response.json", {"url": r.json()["data"][0]["url"]})
                record["status"] = "download_pending"
                record.update(fetch(task))
            elif 400 <= r.status_code < 500:
                record["status"] = "rejected"
        except (requests.RequestException, ValueError, KeyError, IndexError, OSError) as exc:
            record["error_type"] = type(exc).__name__
        dump(task / "record.json", record)
        return record


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("models", "remember", "generate"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--gateway", choices=GATES)
        if name != "models":
            cmd.add_argument("--model", choices=MODELS, required=name == "remember")
        if name == "generate":
            cmd.add_argument("--job", required=True)
    sub.add_parser("resume").add_argument("--task", required=True)
    sub.add_parser("forget")
    try:
        result = run(p.parse_args())
    except Exception as exc:
        result = {"status": "failed", "error_type": type(exc).__name__}
        if isinstance(exc, requests.HTTPError) and exc.response is not None:
            result["http_status"] = exc.response.status_code
        if type(exc) is ValueError and str(exc) in ("configure_GAOXIN_API_KEY_locally","model_unavailable","invalid_model_or_prompt"):
            result["reason"] = str(exc)
    print(json.dumps(result, ensure_ascii=True))
    return int(result["status"] not in ("success","listed","forgotten","remembered"))


if __name__ == "__main__":
    sys.exit(main())
