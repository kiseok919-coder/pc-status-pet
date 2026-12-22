# PC 상태 펫 (PC Status Pet)

작업표시줄 위를 봉제 인형 펫들이 걸어 다니면서 **내 PC의 CPU·메모리·배터리**를 몸으로 보여 줍니다.
숫자가 높으면 뛰어다니고, 한가하면 눕고, 졸리면 잡니다. Windows 10/11용.

![캐릭터 9종](docs/characters.png)

## 할 수 있는 것
- **9종 중에서 골라 1~8마리까지**: 설정 창 **➕ 펫 추가**로 늘리고 카드의 **✕**로 줄입니다. 시바·포메·사모예드·치즈 고양이·솜사탕 토끼·햄스터·아기 펭귄·아기 판다·아기 오리
  - 처음 켤 때 둘러보기에서 그림을 눌러 고르고, 나중엔 **펫을 오른쪽 클릭**하거나 설정 창 그림 칸을 누르면 바로 바뀝니다
- **맡을 숫자**: CPU · 메모리 · 배터리 · 디스크 · 인터넷 중 마리마다 하나 (이름표에 🧠 💾 🔋 💽 📶)
  | 숫자 | 쉽게 말하면 | 바빠지는 때 |
  |---|---|---|
  | 🧠 CPU | 컴퓨터 두뇌가 일하는 정도 | 게임·영상 편집·프로그램 여러 개 |
  | 💾 메모리 | 작업 책상이 찬 정도 | 창·탭을 많이 열 때 (꽉 차면 느려짐) |
  | 🔋 배터리 | 노트북 배터리 남은 양 | — (💻 노트북 / 🖥️ 데스크톱을 처음에 자동으로 골라 두고 바꿀 수 있음. 데스크톱이면 인터넷을 맡음) |
  | 💽 디스크 | 책장에서 파일 읽고 쓰기 (남은 용량 아님) | 프로그램 켤 때·파일 복사·업데이트 |
  | 📶 인터넷 | 인터넷 택배 주고받기 | 유튜브·넷플릭스·다운로드 |
- **📅 일정 알림**: 펫 오른쪽 클릭 → 📅 일정. 시간 숫자 4개(1520) → Enter → 내용 → Enter면 저장.
  알려 줄 펫을 **🐾 모두** 또는 **한 마리**로 고르면, 시간이 되면 그 펫이 화면 가운데로 달려와 알림 창(확인 · 5분 뒤 다시)을 띄웁니다.
  미리 알림은 기본 10분 전(바꿀 수 있음). 맡을 숫자를 '📅 일정'으로 하면 이름표에 다음 일정이 보입니다
- **🔄 자동 업데이트** (v1.4부터): 새 판이 나오면 알아서 받아 **공식 서명이 맞을 때만** 바꾸고 다시 켭니다. 설정·일정은 그대로. 트레이 메뉴에서 끌 수 있어요
- **잡고 던지기**: 마우스로 잡아 던지면 날아가고, 창 제목줄에 걸터앉기도 합니다
- **벽 타기·천장 매달리기**: 화면 끝에서 벽을 타고 천장에 매달려 갑니다. 마우스가 다가오면 깜짝 놀라 떨어져요
- **떨어질 때 묘기**: 낙하산 · 슈퍼맨 · 공중제비
- **경고 말풍선**: CPU·메모리가 너무 높거나 배터리가 부족하면 알려 줍니다
- **여러 모니터**를 넘나들고, **전체화면**(게임·영상)일 때는 그 모니터에서 숨습니다
- 설정 창 · 사용법 창 · 처음 켤 때 둘러보기
- **💡 개발 요청 · 🦴 간식 주기**: 펫 오른쪽 클릭·트레이·설정 창에서 [개발 요청판](https://pcpet-ideas.web.app/)에 글을 남기거나 카카오페이로 후원할 수 있어요 (금액 자유, PC에선 QR을 휴대폰으로 찍기). 모든 링크: [pcpet-ideas.web.app/links](https://pcpet-ideas.web.app/links)

## 설치 (exe)
1. [Releases](../../releases)에서 `PC-Status-Pet-windows.zip`을 받아 원하는 폴더에 풉니다.
2. `PC상태펫.exe`를 실행합니다.
3. "Windows의 PC 보호" 창이 뜨면 **추가 정보 → 실행**을 누릅니다. (서명하지 않은 개인 프로그램이라 뜨는 경고예요)

- 설정: 펫을 오른쪽 클릭 → 설정 열기 (트레이 아이콘 두 번 누르기, exe 한 번 더 실행도 됨)
- 컴퓨터 켤 때 같이 켜기는 **처음엔 꺼져 있고**, 둘러보기 마지막 장이나 설정 창에서 켤 수 있습니다
- 설정 파일: `%APPDATA%\PC상태펫\settings.json` (일정도 여기에만 저장)
- v1.4부터는 새 판이 나오면 **자동으로 업데이트**됩니다. v1.3.1 이하를 쓰고 있다면 이번 한 번만 새로 받아 주세요 (같은 폴더에 덮어 풀면 설정은 그대로)
- 지우기: 설정에서 자동 실행을 끈 뒤 폴더를 지우면 끝
- 백신 검사(VirusTotal, v1.4.2): [일반 판 exe](https://www.virustotal.com/gui/file/dc7efb4a6a7d2344821252359507cf9f1adf4cee566e60936f2f15c1d881117a) · [기관용 판 exe](https://www.virustotal.com/gui/file/6ce1cce01b0e989e9e3cf093f32d43f65b4eef7ac0ab3a447383a706e40ba996) 둘 다 2/74 — 머신러닝·자동 추정 엔진 2곳(Bkav Pro·Trapmine)만 잡았고 Microsoft Defender·V3·알약·바이로봇·카스퍼스키·비트디펜더·ESET 등은 깨끗합니다. 소스 코드는 이 저장소에 전부 공개되어 있습니다. 받은 파일이 공식 판인지는 앱 설정 창 아래 '✅ 공식 판' 표시로 확인할 수 있습니다.

## 학교·공공기관 PC (기관용 판)
인터넷 접속을 아예 하지 않는 판입니다. Releases의 `PC-Status-Pet-offline-windows.zip`을 받으세요.
- **인터넷 접속 0**: 자동 업데이트 모듈을 프로그램에서 빼고 묶었습니다. 새 판은 직접 받아 덮어 풀면 됩니다
- 💡 개발 요청 · 🐾 후원 · 정품 확인 버튼은 브라우저를 열지 않고 **QR 창**을 띄웁니다 (휴대폰으로 찍거나 주소 복사)
- 관리자 권한·드라이버·서비스 설치 없음, 레지스트리는 자동 실행을 켰을 때 현재 사용자 Run 값 하나만
- 전산 담당자용 설명이 필요하면 [개발 요청판](https://pcpet-ideas.web.app/)에 남겨 주세요

## 개인정보
내 정보는 어디에도 보내지 않습니다. CPU·메모리 같은 숫자와 일정은 내 PC 안에서만 읽고 저장합니다.
('인터넷' 숫자도 내 PC의 송수신 속도를 잴 뿐입니다.)
인터넷 접속은 (일반 판에서) **업데이트 확인** 하나뿐입니다: 켤 때와 6시간마다 GitHub(api.github.com)에서 최신 판 번호를 보고, 새 판이면 GitHub에서 zip을 받습니다. 트레이 메뉴 '🔄 자동 업데이트'를 끄면 접속하지 않습니다.

## 소스로 실행 · 직접 빌드
```powershell
pip install -r requirements.txt
pythonw app.py                 # 실행
python tests\check_chars.py    # 캐릭터 9종 시험
pip install pyinstaller; .\build.ps1   # dist\PC상태펫\PC상태펫.exe
.\build.ps1 -Offline                   # 기관용 판: dist_offline\PC상태펫
```
글꼴 Gmarket Sans가 프로그램 안에 들어 있어 따로 설치할 필요가 없습니다.

## 만든 방법
- 코드: Python + PySide6 + psutil, [Claude Code](https://claude.com/claude-code)와 함께 만들었습니다.
- 그림: Google Gemini로 그린 봉제 인형풍 시트를 초록 배경 키잉으로 잘라 프레임마다 맞췄습니다. (캐릭터 하나에 38장)
- 모든 캐릭터는 이 프로젝트를 위해 새로 디자인했습니다.

## 정품 확인
v1.2부터 공식 판에는 파일 목록과 전자 서명(Ed25519)이 함께 들어 있습니다. 켜면 스스로 확인해서 설정 창 아래와 트레이 메뉴 맨 위에 보여 줍니다.
- ✅ 공식 판 — 배포한 파일 그대로
- ⚠️ 수정된 판 — 누군가 파일을 바꿨거나 더했거나 지웠어요. [공식 받기](https://github.com/kiseok919-coder/pc-status-pet/releases/latest)에서 다시 받아 주세요.
- ℹ️ 공식 판 아님 — 직접 빌드했거나 다른 곳에서 받은 판

확인은 내 PC 안에서만 하고 인터넷으로 아무것도 보내지 않습니다. exe 자체를 고쳐 확인을 빼 버린 판까지 막지는 못하니, 꼭 이 저장소의 Releases에서 받아 주세요.

## 라이선스
- **코드**: MIT — [LICENSE](LICENSE)
- **캐릭터 그림·아이콘** (`sprites/`, `icon.ico`): All rights reserved — [sprites/LICENSE.txt](sprites/LICENSE.txt). 공식 판을 개인적으로 쓰고 그대로 무료로 전해 주는 건 괜찮지만, 그림을 고치거나 다른 곳에 쓰거나 그림이 든 판을 다시 배포할 수는 없습니다. (v1.0·v1.1은 그림까지 MIT로 배포되었고 그대로 남습니다.)

글꼴 `fonts/` Gmarket Sans는 © eBay Korea Co., Ltd., SIL Open Font License 1.1 — [fonts/OFL.txt](fonts/OFL.txt).

---

**English**: Plush desktop pets that walk on your Windows taskbar and act out your CPU, memory and battery usage. 9 characters, drag-and-throw, wall climbing, parachute tricks, multi-monitor. Nothing is sent over the network. Download the zip from Releases, unzip, run `PC상태펫.exe`.
