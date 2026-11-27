# IRIS Evaluation Benchmark v1.0.0

- DEDALE 기반 Windows 평가 시나리오 6종
- 세트별 정상 PC 10대, 침해 PC 1대, 5시간
- 전체 10,831,041개 Winlogbeat·Sysmon 이벤트
- 세트별 원본 JSONL, 시나리오 메타데이터와 데이터 라이선스
- Class 1 및 Class 1·2 Ground Truth 별도 압축 파일
- Sigma 룰 단독 및 룰+LLM 평가 결과
- 시나리오 메타데이터, Alert Schema와 비식별 보고서 예시

모든 파생 데이터 사용과 재배포에는 DEDALE 인용 및 공식 페이지 링크가 필요하다.

## 압축 해제

```bash
tar -I zstd -xf iris-eval-set01.tar.zst
tar -I zstd -xf iris-eval-ground-truth.tar.zst
sha256sum -c SHA256SUMS
```

각 `setXX/events.jsonl` 행은 Elasticsearch `_index`, `_id`, `_source`를 포함한다. Ground Truth는 탐지 입력에 넣지 않고 평가가 끝난 뒤에만 조인한다.

