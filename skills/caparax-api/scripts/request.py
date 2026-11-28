#!/usr/bin/env python3
"""Call an operation relative to the configured Caparax v1 origin."""
import argparse
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from urllib.parse import unquote, urlencode, urlsplit
from uuid import uuid4


def target(path):
    base = urlsplit(os.environ.get("CAPARAX_API_BASE", "https://api.caparax.app/v1"))
    local = base.hostname in {"localhost", "127.0.0.1", "::1"}
    if not base.hostname or base.username or base.password or base.query or base.fragment:
        raise ValueError("Invalid CAPARAX_API_BASE")
    if base.scheme != "https" and not (local and base.scheme == "http"):
        raise ValueError("Use HTTPS or a local loopback address")
    if base.path.rstrip("/") != "/v1":
        raise ValueError("CAPARAX_API_BASE must end in /v1")
    parts = urlsplit(path)
    decoded = unquote(parts.path)
    if (parts.scheme or parts.netloc or parts.fragment or not path.startswith("/")
            or path.startswith("//") or "\\" in decoded or ".." in decoded.split("/")):
        raise ValueError("Use a path relative to /v1, e.g. /me")
    return base, path if path.startswith("/v1/") else "/v1" + path


def upload_parts(paths, boundary):
    pieces = []
    for path in paths:
        name = path.name
        if any(ord(c) < 32 or c in '"\\' for c in name):
            raise ValueError("Unsupported character in upload filename")
        pieces.extend([
            (f'--{boundary}\r\nContent-Disposition: form-data; name="files"; filename="{name}"\r\n'
             'Content-Type: application/pdf\r\n\r\n').encode(), path, b"\r\n",
        ])
    return [*pieces, f"--{boundary}--\r\n".encode()]


def store_response(response, path):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp_path = Path(tmp.name)
        try:
            shutil.copyfileobj(response, tmp)
            tmp.flush()
            if response.length not in (0, None):
                raise OSError("Incomplete response")
            os.link(tmp_path, path)
        finally:
            tmp_path.unlink(missing_ok=True)


def call(args):
    base, path = target(args.path)
    if args.query:
        separator = "&" if "?" in path else "?"
        path += separator + urlencode(args.query)
    key = os.environ.get("CAPARAX_API_KEY")
    if not key:
        raise ValueError("Set CAPARAX_API_KEY in the runner's secret environment")
    if not re.fullmatch(r"cpkx_(?:live|test)_[0-9a-f]{32}_[A-Za-z0-9_-]{43}", key):
        raise ValueError("Invalid CAPARAX_API_KEY format")
    headers = {"Authorization": "Bearer " + key, "Accept": "application/json"}
    parts = []
    if args.json_file:
        data = args.json_file.read_bytes()
        json.loads(data)
        parts = [data]
        headers["Content-Type"] = "application/json"
    elif args.pdf:
        boundary = uuid4().hex
        parts = upload_parts(args.pdf, boundary)
        headers["Content-Type"] = "multipart/form-data; boundary=" + boundary
    if args.idempotency_key:
        headers["Idempotency-Key"] = args.idempotency_key
    headers["Content-Length"] = str(sum(p.stat().st_size if isinstance(p, Path) else len(p) for p in parts))
    connection = http.client.HTTPSConnection if base.scheme == "https" else http.client.HTTPConnection
    client = connection(base.hostname, base.port, timeout=args.timeout)
    try:
        client.putrequest(args.method, path)
        for name, value in headers.items():
            client.putheader(name, value)
        client.endheaders()
        for part in parts:
            if isinstance(part, Path):
                with part.open("rb") as source:
                    client.send(source)
            else:
                client.send(part)
        response = client.getresponse()
        if not 200 <= response.status < 300:
            print(f"HTTP {response.status}, request ID {response.getheader('X-Request-ID', '?')}, "
                  f"Retry-After {response.getheader('Retry-After', '-')}", file=sys.stderr)
            print(response.read(8192).decode(errors="replace"), file=sys.stderr)
            return 1
        if args.output:
            store_response(response, args.output)
        elif "json" in response.getheader("Content-Type", ""):
            shutil.copyfileobj(response, sys.stdout.buffer)
            sys.stdout.buffer.write(b"\n")
        elif response.status != 204:
            raise ValueError("Binary response requires --output")
        return 0
    finally:
        client.close()


def query_pair(value):
    name, separator, contents = value.partition("=")
    if not name or not separator:
        raise argparse.ArgumentTypeError("Expected NAME=VALUE")
    return name, contents


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=["GET", "POST", "PUT", "PATCH", "DELETE"])
    parser.add_argument("path", help="Resource path, e.g. /me")
    parser.add_argument("--query", type=query_pair, action="append", metavar="NAME=VALUE",
                        help="Add a URL-encoded search parameter (repeatable)")
    body = parser.add_mutually_exclusive_group()
    body.add_argument("--json-file", type=Path)
    body.add_argument("--pdf", type=Path, action="append", help="Repeat for each PDF in submission order")
    parser.add_argument("--idempotency-key")
    parser.add_argument("--output", type=Path, help="Create a new local file")
    parser.add_argument("--timeout", type=float, default=60)
    try:
        return call(parser.parse_args())
    except (OSError, ValueError, http.client.HTTPException) as exc:
        print(f"Caparax request failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
