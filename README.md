# minhee-lab

개인 실험용 Claude Code 플러그인 마켓플레이스. 카테고리가 뒤섞인 상태로 시작 — 하나가 자라서 방향이 뚜렷해지면
그 플러그인 폴더를 그대로 복사해 별도 레포로 분리한다 (예: 전문 공개용은 `designops-kit`으로 이미 분리 중).

## 구조

```
minhee-lab/
├── .claude-plugin/
│   └── marketplace.json      # 마켓플레이스 카탈로그 (필수)
├── plugins/                  # 각 플러그인이 여기 하위에 하나씩
│   └── <plugin-name>/
│       ├── .claude-plugin/
│       │   └── plugin.json   # 플러그인 메타 (name, version, author, description)
│       └── skills/
│           └── <skill-name>/
│               ├── SKILL.md
│               └── scripts/  # 필요하면 파이썬/셸 스크립트
└── README.md
```

각 플러그인이 완전히 독립된 폴더라서, 나중에 분리하고 싶으면 `plugins/<plugin-name>` 폴더를 새 레포로
복사하고 여기 `marketplace.json`의 `plugins` 배열에서만 빼면 끝난다.

## 플러그인 추가하는 법

1. 디렉토리 만들기
   ```bash
   mkdir -p plugins/<plugin-name>/.claude-plugin
   mkdir -p plugins/<plugin-name>/skills/<skill-name>
   ```

2. `plugins/<plugin-name>/skills/<skill-name>/SKILL.md` 작성
   ```markdown
   ---
   description: 이 스킬이 뭘 하는지 한 줄 설명
   ---

   실제 스킬 지시사항 (트리거 조건, 절차, 출력 형식 등)
   ```

3. `plugins/<plugin-name>/.claude-plugin/plugin.json` 작성
   ```json
   {
     "name": "<plugin-name>",
     "description": "플러그인 설명",
     "version": "0.1.0",
     "author": { "name": "Minhee Yoon" }
   }
   ```

4. `.claude-plugin/marketplace.json`의 `plugins` 배열에 엔트리 추가 — `source`는 마켓플레이스 루트 기준
   상대경로, 반드시 `./`로 시작:
   ```json
   {
     "name": "<plugin-name>",
     "source": "./plugins/<plugin-name>",
     "description": "플러그인 설명"
   }
   ```

## 로컬 검증 & 테스트

```bash
claude plugin validate .
claude plugin marketplace add /Users/minhee/Projects/minhee-lab
claude plugin install <plugin-name>@minhee-lab
/reload-plugins
```

## 공개 배포

GitHub에 push 후:

```bash
/plugin marketplace add ds-package/minhee-lab
```

버전 관리: `plugin.json`에 `version`을 명시하면 그 값이 바뀔 때만 사용자가 업데이트를 받음.
생략하면 git commit SHA가 버전으로 취급돼 매 커밋이 새 버전이 됨(활발히 개발 중인 플러그인엔 이쪽이 편함).

## 주의

- 플러그인은 설치 시 캐시 디렉토리로 **복사**됨 — `../` 로 마켓플레이스 바깥 파일 참조 불가
- 플러그인 이름은 kebab-case 필수 (claude.ai 마켓플레이스 동기화가 다른 형식은 거부함)
- 예약된 마켓플레이스 이름 있음 (`claude-code-marketplace`, `anthropic-*` 등) — `minhee-lab`은 해당 없음
