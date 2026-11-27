# Release Layout

첫 공개 태그는 `eval-v1.0.0`을 사용한다.

```text
iris-eval-set01.tar.zst
iris-eval-set02.tar.zst
iris-eval-set03.tar.zst
iris-eval-set04.tar.zst
iris-eval-set05.tar.zst
iris-eval-set06.tar.zst
iris-eval-ground-truth.tar.zst
SHA256SUMS
```

단일 파일이 2GiB 이상이면 `scripts/package_release.sh`가 1,900MiB 단위로 분할한다. Release는 Draft로 생성하고 다운로드·SHA-256 검증이 끝난 뒤 공개한다.

