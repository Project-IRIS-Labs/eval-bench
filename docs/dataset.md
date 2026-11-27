# DEDALE 평가 데이터셋 구성

IRIS는 DEDALE의 Windows Winlogbeat 원본에서 정상 PC 10대와 침해 PC 1대를 같은 5시간 구간으로 추출한 평가 세트 6개를 사용했다. 원본 전체 파일은 Git 기록에 포함하지 않으며 공식 DOI에서 받을 수 있다. IRIS 평가용 6세트 패키지는 GitHub Release로 배포한다.

## 원본 자료

| 자료 | 용도 | 출처 |
| --- | --- | --- |
| `system_logs_winlogbeat.zip` | Elasticsearch에 적재하는 Windows Event Log·Sysmon 원본 | DOI `10.57745/ATR0QO`, [다운로드 페이지](https://entrepot.recherche.data.gouv.fr/file.xhtml?persistentId=doi:10.57745/ATR0QO&version=1.0) |
| `system_logs_labels.zip` | 탐지와 조사가 끝난 뒤 사용하는 Ground Truth | DOI `10.57745/GFI7BE`, [다운로드 페이지](https://entrepot.recherche.data.gouv.fr/file.xhtml?persistentId=doi:10.57745/GFI7BE&version=1.0) |
| `userbehaviour_logs.zip` | 정상 사용자 행위와 오탐 원인 참고 | [직접 다운로드](https://entrepot.recherche.data.gouv.fr/api/access/datafile/717880) |

원본 파일 체크섬은 다음과 같다.

```text
system_logs_winlogbeat.zip  MD5 7af54ba2977f7535d4c07beb6b1ec657
system_logs_labels.zip      MD5 455d0a7042531eff74285006f97822e4
```

## 공통 정상 호스트

6개 세트는 동일한 정상 역할 Windows PC 10대를 사용한다.

```text
CLIENT3.breach.local
CLIENT4.breach.local
CLIENT5.breach.local
CLIENT6.breach.local
CLIENT7.breach.local
CLIENT8.breach.local
CLIENT9.breach.local
CLIENT10.breach.local
CLIENT11.breach.local
CLIENT12.breach.local
```

## 세트 구성

시간은 UTC이며 종료 시각은 포함하지 않는다.

| 세트 | 시간 범위 | 침해 PC | 문서 | Class 1 | 악성 프로세스 ID |
| --- | --- | --- | ---: | ---: | ---: |
| set01 | 2025-01-06 09:00~14:00 | CLIENT2 | 1,713,327 | 432 | 8 |
| set02 | 2025-01-07 08:00~13:00 | CLIENT2 | 2,425,582 | 193 | 3 |
| set03 | 2025-01-08 14:00~19:00 | CLIENT2 | 1,622,572 | 7,006 | 40 |
| set04 | 2025-01-09 08:00~13:00 | CLIENT1 | 1,620,219 | 193 | 3 |
| set05 | 2025-01-10 08:00~13:00 | CLIENT1 | 1,686,299 | 611 | 19 |
| set06 | 2025-01-13 08:00~13:00 | CLIENT1 | 1,763,042 | 312 | 10 |
| **합계** | **30시간** | **CLIENT1·CLIENT2** | **10,831,041** | **8,747** | **83** |

상세 메타데이터는 `scenarios/manifest.json`과 `scenarios/set01/scenario.json`~`set06/scenario.json`에 있다.

## 구성 방법

1. `daily_winlogbeat/*.jsonl.bz2` 파일을 스트리밍 방식으로 읽는다.
2. 압축 파일명만 믿지 않고 각 이벤트의 실제 `@timestamp`로 5시간 범위를 적용한다.
3. 공통 정상 호스트 10대와 해당 날짜의 침해 호스트 1대만 선택한다.
4. 세트별 전용 Elasticsearch 인덱스에 Bulk API로 적재한다.
5. 인덱스 문서 수, 호스트 11대, 시간 범위 밖 이벤트 0건을 검증한다.
6. Ground Truth 필드가 탐지 인덱스에 유입되지 않았는지 검사한다.
7. Sigma 탐지와 Qwen 조사가 모두 끝난 뒤에만 Class 1·2 라벨을 평가 결과와 조인한다.

## 평가 인덱스

```text
dedale-winlogbeat-final-11pc-5h-set01
dedale-winlogbeat-final-11pc-5h-set02
dedale-winlogbeat-final-11pc-5h-set03
dedale-winlogbeat-final-11pc-5h-set04
dedale-winlogbeat-final-11pc-5h-set05
dedale-winlogbeat-final-11pc-5h-set06
```

Ground Truth는 위 인덱스에 넣지 않았으며 LLM도 조회할 수 없도록 분리했다.

