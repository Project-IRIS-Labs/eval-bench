#!/usr/bin/env python3
import argparse
import gzip
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


def request_json(base_url, path, api_key, method="GET", body=None, timeout=120):
    data = json.dumps(body).encode() if body is not None else None
    request = Request(
        base_url.rstrip("/") + path,
        data=data,
        method=method,
        headers={
            "Authorization": "ApiKey " + api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.load(response)
    except HTTPError as exc:
        detail = exc.read().decode(errors="replace")
        raise RuntimeError(f"Elasticsearch 요청 실패: HTTP {exc.code} {detail[:500]}") from exc
    except URLError as exc:
        raise RuntimeError(f"Elasticsearch 연결 실패: {exc.reason}") from exc


def output_handle(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".gz":
        return gzip.open(path, "wt", encoding="utf-8")
    return path.open("w", encoding="utf-8")


def export(args):
    api_key = args.api_key_file.read_text(encoding="utf-8").strip()
    if not api_key:
        raise RuntimeError("API Key 파일이 비어 있습니다.")
    pit = request_json(
        args.url,
        f"/{quote(args.index, safe='')}/_pit?keep_alive=5m",
        api_key,
        method="POST",
        body={},
    )["id"]
    exported = 0
    search_after = None
    try:
        with output_handle(args.output) as output:
            while True:
                filters = []
                if args.start or args.end:
                    window = {}
                    if args.start:
                        window["gte"] = args.start
                    if args.end:
                        window["lt"] = args.end
                    filters.append({"range": {"@timestamp": window}})
                body = {
                    "size": args.batch_size,
                    "pit": {"id": pit, "keep_alive": "5m"},
                    "query": {"bool": {"filter": filters}} if filters else {"match_all": {}},
                    "sort": [
                        {"@timestamp": {"order": "asc", "format": "strict_date_optional_time_nanos"}},
                        {"_shard_doc": "asc"},
                    ],
                    "track_total_hits": False,
                }
                if search_after is not None:
                    body["search_after"] = search_after
                response = request_json(args.url, "/_search", api_key, method="POST", body=body)
                hits = response.get("hits", {}).get("hits", [])
                if not hits:
                    break
                for hit in hits:
                    output.write(json.dumps({
                        "_index": hit.get("_index"),
                        "_id": hit.get("_id"),
                        "_source": hit.get("_source", {}),
                    }, ensure_ascii=False, separators=(",", ":")) + "\n")
                exported += len(hits)
                search_after = hits[-1]["sort"]
                print(f"exported={exported}", file=sys.stderr)
    finally:
        try:
            request_json(args.url, "/_pit", api_key, method="DELETE", body={"id": pit})
        except RuntimeError as exc:
            print(f"PIT 정리 경고: {exc}", file=sys.stderr)
    return exported


def parser():
    result = argparse.ArgumentParser(description="Elasticsearch 평가 인덱스 JSONL Export")
    result.add_argument("--url", default=os.environ.get("IRIS_ES_URL", "http://127.0.0.1:9200"))
    result.add_argument("--api-key-file", type=Path, default=Path(os.environ.get(
        "IRIS_ES_API_KEY_FILE", "private/mcp_api_key")))
    result.add_argument("--index", required=True)
    result.add_argument("--start")
    result.add_argument("--end")
    result.add_argument("--output", type=Path, required=True)
    result.add_argument("--batch-size", type=int, default=2000, choices=range(100, 10001))
    return result


def main():
    args = parser().parse_args()
    if not args.api_key_file.is_file():
        raise SystemExit(f"API Key 파일을 찾을 수 없습니다: {args.api_key_file}")
    count = export(args)
    print(json.dumps({"index": args.index, "events": count, "output": str(args.output)}))


if __name__ == "__main__":
    main()

