"""The product console's backend: what this software was built to do, and its releases."""
import json
import os
import pathlib

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

ROOT = pathlib.Path(os.environ.get("PRODUCT_ROOT") or pathlib.Path(__file__).resolve().parents[2])
app = FastAPI(title="Product console")
app.add_middleware(CORSMiddleware, allow_origins=os.environ.get("ALLOWED_ORIGINS", "*").split(","),
                   allow_methods=["GET"], allow_headers=["*"])


def _read(rel: str):
    path = ROOT / rel
    if not path.exists():
        raise HTTPException(404, f"{rel} is not in this release")
    return json.loads(path.read_text())


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "product": _read("product.json").get("product_id")}


@app.get("/api/product")
def product() -> dict:
    """Everything the console shows, in one document."""
    return _read("product.json")


@app.get("/api/rules")
def rules() -> list:
    return _read("mold/mold.json").get("rules", [])


@app.get("/api/releases")
def releases() -> list:
    return _read("product.json").get("releases", [])
