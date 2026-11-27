#!/usr/bin/env python3
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load(path):
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def main():
    manifest = load(ROOT / "scenarios" / "manifest.json")
    evaluation = load(ROOT / "results" / "final_evaluation.json")
    sets = []
    for item in manifest["sets"]:
        metadata = load(ROOT / "scenarios" / item["id"] / "scenario.json")
        if metadata["id"] != item["id"]:
            raise SystemExit(f"시나리오 ID 불일치: {item['id']}")
        if metadata["end"] <= metadata["start"]:
            raise SystemExit(f"시간 범위 오류: {item['id']}")
        sets.append(metadata)
    if len(sets) != 6:
        raise SystemExit("평가 세트는 6개여야 합니다.")
    documents = sum(item["indexed_documents"] for item in sets)
    processes = sum(item["positive_processes"] for item in sets)
    if documents != manifest["totals"]["indexed_documents"]:
        raise SystemExit("전체 이벤트 수가 manifest와 다릅니다.")
    if processes != evaluation["aggregate"]["ground_truth_positive_processes"]:
        raise SystemExit("악성 프로세스 합계가 평가 결과와 다릅니다.")
    with (ROOT / "results" / "summary.csv").open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    if [row["set"] for row in rows] != [item["id"] for item in sets]:
        raise SystemExit("summary.csv 세트 순서가 올바르지 않습니다.")
    print(json.dumps({
        "sets": len(sets),
        "indexed_documents": documents,
        "positive_processes": processes,
        "status": "ok",
    }))


if __name__ == "__main__":
    main()

