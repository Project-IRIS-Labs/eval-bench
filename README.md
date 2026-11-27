# IRIS Evaluation Benchmark

IRIS의 Windows Sigma 탐지와 Local LLM 조사 성능을 재현하기 위한 평가 저장소다. 실행 코드는 [IRIS](https://github.com/Project-IRIS-Labs/IRIS), 공개 데모는 [project-iris-labs.github.io](https://project-iris-labs.github.io)에서 관리한다.

## 평가 구성

- DEDALE Windows Winlogbeat 로그 기반 6개 세트
- 세트별 정상 Windows PC 10대와 침해 PC 1대
- 세트별 5시간, 전체 30시간
- 전체 이벤트 10,831,041건
- Ground Truth 악성 프로세스 83개
- Ground Truth는 탐지와 LLM 조사가 끝난 뒤에만 평가에 사용

## 저장소 구조

```text
eval-bench/
├─ scenarios/   # SET01~SET06 시간, 호스트, Ground Truth 요약
├─ results/     # 룰 단독 및 룰+LLM 최종 결과
├─ reports/     # 비식별 HTML 보고서 예시
├─ schemas/     # Alert JSON Schema와 예시
├─ scripts/     # Export, 패키징, 검증, 다운로드
├─ docs/        # 데이터셋과 평가 방법
└─ release/     # GitHub Release 구성 안내
```

## 핵심 결과

| 지표 | 룰 단독 | 룰+LLM |
| --- | ---: | ---: |
| 최초 프로세스 Recall | 66.27% | 66.27% |
| 관련 증거 프로세스 범위 | 66.27% | 100.00% |
| 분류 커버리지 | 해당 없음 | 92.16% |
| 조사 오류 | 해당 없음 | 0건 |

LLM은 Sigma가 놓친 행위를 독립적으로 새 Alert로 만들지 않는다. `100%`는 최초 탐지율이 아니라 이미 탐지된 사건의 부모·자식 프로세스 트리에서 확인한 관련 증거 범위다. 자세한 수치는 [`results/final_evaluation.md`](results/final_evaluation.md)에 있다.

## 평가 데이터 받기

대용량 이벤트는 Git 기록에 포함하지 않고 GitHub Release로 배포한다.

```bash
gh release download eval-v1.0.0 \
  --repo Project-IRIS-Labs/eval-bench \
  --dir downloads
```

분할 파일은 같은 접두사의 `part-*`를 결합한 뒤 해시를 검증한다. DEDALE 원본 DOI와 시나리오 구성은 [`docs/dataset.md`](docs/dataset.md)에서 확인한다.

현재 공개 데이터셋: [IRIS Evaluation Dataset v1.0.0](https://github.com/Project-IRIS-Labs/eval-bench/releases/tag/eval-v1.0.0)

## 검증

```bash
python3 scripts/validate_repository.py
```

## Release 파일 생성

Elasticsearch에 구성된 6개 평가 인덱스를 세트별로 추출하고 압축한다.

```bash
export IRIS_ES_API_KEY_FILE=/secure/path/elasticsearch_readonly_key
export IRIS_LABEL_DIR=/secure/path/final_eval_labels
export IRIS_EXPORT_JOBS=2
bash scripts/export_release_sets.sh /path/to/release-work
```

각 세트의 실제 JSONL 행 수를 `scenario.json`의 `indexed_documents`와 비교한다. 검증이 끝난 파일은 `release-work/assets`에 1,900MiB 이하의 Release 자산과 `SHA256SUMS`로 생성된다.

## Dataset attribution

이 평가 자료는 [DEDALE dataset](https://dedale.inria.fr/download.html)을 기반으로 한다. DEDALE은 재배포를 허용하지만 모든 사용과 재배포에 데이터셋 인용과 공식 페이지 링크를 요구한다. 자세한 내용은 [`DATA_LICENSE.md`](DATA_LICENSE.md)에 있다.

## License

저장소의 스크립트와 문서는 Apache License 2.0을 따른다. DEDALE 기반 데이터에는 `DATA_LICENSE.md`의 별도 조건이 적용된다.

