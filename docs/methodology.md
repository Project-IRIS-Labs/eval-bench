# Evaluation Methodology

## 비교군

### Rule only

54개 Windows Sigma 룰을 동일한 5시간 로그에 적용하고 최초 Alert와 Ground Truth 악성 프로세스의 연결을 측정한다.

### Rule plus LLM

동일한 Sigma Alert를 시작점으로 Qwen 조사 하네스가 Elasticsearch MCP를 통해 관련 이벤트와 최대 4단계 프로세스 트리를 조회한다. 조회·분석 단계는 최대 10회다.

## 분리 원칙

- 탐지 입력에는 Winlogbeat 원본만 사용한다.
- Ground Truth와 사용자 행위 타임라인은 평가 단계에서만 조인한다.
- SET별 시간, 호스트와 인덱스를 고정한다.
- 두 비교군은 같은 Sigma Alert를 사용한다.
- LLM이 확인한 후속 증거와 최초 Sigma 탐지를 구분한다.

## 주요 지표

- `process_recall`: Sigma Alert가 직접 연결한 Ground Truth 악성 프로세스 비율
- `evidence_process_coverage`: 조사 결과의 증거 트리에 포함된 악성 프로세스 비율
- `classification_coverage`: 보류를 제외하고 악성·정상 판정을 완료한 Alert 비율
- `malicious_confirmation_rate_including_abstentions`: 보류를 포함한 전체 평가 가능 Alert 중 악성 확인 비율

정상 Alert가 없는 평가에서는 Precision을 일반적인 오탐 제거 성능으로 해석하지 않는다.

