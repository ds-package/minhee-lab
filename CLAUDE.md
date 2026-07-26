# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository.

## 프로젝트 개요

민희 개인 실험용 Claude Code 플러그인 마켓플레이스. 자세한 구조는 `README.md` 참조.

## 코드 작업 원칙

이 레포는 Claude Code 스킬·스크립트 모음이라 에이전트가 셸로 직접 실행하는 코드가 대부분이다.
새 스크립트를 만들거나 기존 걸 수정할 때는 **axi 원칙**을 따른다 (설치된 `axi` 스킬, `kunchenguid/axi` 참조):

- 출력은 TOON(Token-Oriented Object Notation) 형식 — JSON 대비 토큰 절약
- 기본 스키마는 최소한으로 (필요한 필드만, 나머지는 `--fields`/`--full` 같은 옵션으로)
- 긴 텍스트는 트렁케이션 + 전체를 보는 방법 안내
- 다음 호출이 필요할 만한 집계(전체 개수 등)는 미리 계산해서 포함
