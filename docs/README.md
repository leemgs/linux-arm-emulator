# linux-arm-emulator docs

> `docs/` 진입점. **QEMU `vexpress-a9` 기반 Linux/ARM 에뮬레이터 런처(`start.sh`)** — 임베디드 보드 없이 .NET Core용 Linux/ARM 실행 환경을 제공하기 위한 저장소입니다. 사전 빌드 커널, 커널·BusyBox·glibc 패치·설정, 사용 안내 문서를 담고 있습니다.

![linux-arm-emulator 저장소 현황: 저장소 파일 26, 사전 빌드 커널 4(zImage 2·dtb 2), doc/ 안내 문서 11개 401줄, patch/ 7개, start.sh 243줄, 오프라인 런처 테스트 6개, 메뉴 모드 4개, LICENSE 파일 없음](figures/linux-arm-emulator-dashboard.svg)

<sub>📊 그림은 [`figures/make_figures.py`](figures/make_figures.py)가 저장소 파일(`doc/*.txt`·`kernel/`·`patch/`·`start.sh`·`tests/test_launcher.py`·파일 목록)을 읽어 생성합니다.</sub>

## 한눈에 보기

| 항목 | 값 | 근거 |
| --- | --: | --- |
| 저장소 파일 | **26** (`docs/`·`.git` 제외) | 파일 목록 실측 |
| 사전 빌드 커널 | **4** — `kernel310`·`kernel43` 각각 `zImage` + `vexpress-v2p-ca9.dtb` | `kernel/` |
| `doc/` 안내 문서 | **11개 · 401줄** (`CHANGELOG`·`NETWORK`·`NFS`·`SSHFS`·`USB`·`FILESYSTEM`·`HOSTFORWARDING`·`RESIZE-IMAGE`·`CONTACTS`·`TODO`·`README`) | `doc/*.txt` |
| `patch/` 패치·설정 | **7** — kernel 3(`0001`·`0002`·`emul-linux-4.5-defconfig`) · busybox 1 · misc 1 · qemu-board 2 | `patch/` |
| 런처 | **`start.sh` 243줄** | `wc -l` |
| 오프라인 테스트 | **6개** (`tests/test_launcher.py` 98줄) | `grep 'def test_'` |
| 메뉴 모드 | **4** (+`q`) — User 1·2 · Developer 3·4 | `start.sh` `select_guestos` |
| 라이선스 | LICENSE 파일 없음 | `README.md` §License |

## 실행 모드 4가지

![실행 모드 4가지: Menu 1 Ubuntu/ARM hard-FP rootfs-u1404.ext4 QEMU vexpress-a9 smp cores=2 1024MB kernel43, Menu 2 Linux/ARM soft-FP rootfs-t30.ext4, Menu 3·4 chroot 모드 platform/binding에 마운트 후 chroot+qemu-arm-static, 공통 설정 vexpress-a9·kernel43·console=ttyAMA0,115200·root=/dev/mmcblk0·stty intr ^]](figures/linux-arm-emulator-modes.svg)

| 메뉴 | 모드 | 이미지 | 실행 방식 |
| --- | --- | --- | --- |
| 1 | User | `platform/rootfs-u1404.ext4` — Ubuntu/ARM 14.04 (hard-float ABI) | `qemu-system-arm -M vexpress-a9 -smp cores=2 -m 1024` + `kernel43` zImage·dtb, `-net tap,ifname=tap0` |
| 2 | User | `platform/rootfs-t30.ext4` — Linux/ARM (soft-float ABI) | 메뉴 1과 같은 QEMU 설정 |
| 3 | Developer | `platform/rootfs-u1404.ext4` | `platform/binding/`에 rootfs를 마운트하고 `chroot` (비-ARM 호스트는 `qemu-arm-static`) |
| 4 | Developer | `platform/rootfs-t30.ext4` | 메뉴 3과 같은 chroot 방식 |
| `q`·`Q` | — | — | `return 0` |

근거: `start.sh`의 `set_configuration`·`start_emulator`·`goto_arm_chroot_env`, `README.md` §Usage.

## start.sh 실행 흐름

![start.sh 흐름 6단계: 터미널 준비(stty intr ^] · trap EXIT 복원) → 기본 설정 → 메뉴 선택(반복 또는 인자) → User 모드(tap0 확인·rootfs 확인·qemu-system-arm·종료 코드 반환) → Developer 모드(7개 마운트·chroot·역순 umount) → 종료·테스트(bash -n + unittest 6개)](figures/linux-arm-emulator-flow.svg)

| 단계 | 함수 (`start.sh`) | 실제 처리 |
| --- | --- | --- |
| 터미널 준비 | 최상단 | `stty -g`로 저장 → `stty intr '^]'` → `trap 'stty "$terminal_settings"' EXIT` (대화형 터미널일 때만) |
| 기본 설정 | `set_configuration` | `__arch=-M vexpress-a9 -smp cores=2 -m 1024`, `__kernel=./kernel/kernel43-zImage-vexpress -dtb ./kernel/kernel43-vexpress-v2p-ca9.dtb`, `__network=-net nic,model=lan9118 -net tap,ifname=tap0,script=no` |
| 메뉴 선택 | `select_guestos` / `start_emulator` | 인자가 없으면 `1\|2\|3\|4\|q`을 받을 때까지 반복, 있으면 그 값을 바로 사용. 잘못된 값은 `Invalid menu choice` 후 `return 2` |
| User 모드 | `start_emulator` `1\|2` | `ifconfig tap0` 확인(없으면 `display_network_guide` 후 `exit 1`) → `./platform/rootfs-*.ext4` 존재 확인 → `qemu-system-arm …` 실행 후 QEMU 종료 코드 반환 |
| Developer 모드 | `goto_arm_chroot_env` | `platform/binding` 확인 → rootfs·`/proc`·`/dev`·`/dev/pts`·`/run/shm`·`/sys`·`/work/nfs` 마운트 → `chroot ./platform/binding/` (+비-ARM이면 `qemu-arm-static`) → 역순으로 `umount` |
| 종료 | `trap` | `q`는 `return 0`, `Ctrl-C`는 게스트로 전달되고 호스트 런처는 `Ctrl-]`로 중단합니다. 종료 시 원래 터미널 설정 복원 |

<sub>근거: `start.sh` 전문, `README.md` §Usage. `start.sh`는 릴리스에 포함된 `platform/` 디렉터리(rootfs 이미지 2개 + `binding/`)와 호스트 패키지(`qemu`, `uml-utilities`/`tunctl`, `ifconfig` 등)를 전제로 합니다.</sub>

## 테스트와 실행

```bash
# 오프라인 검사 (실제 부팅·네트워크 변경·마운트 없음)
bash -n start.sh
python3 -m unittest discover -s tests -v

# 실제 실행 (릴리스의 platform/ 디렉터리가 필요)
./start.sh          # 메뉴
./start.sh 1        # 또는 메뉴 번호 직접 지정
```

`tests/test_launcher.py`의 6개 테스트는 mock QEMU·네트워크 명령으로 메뉴 반복 처리, 잘못된 인자, tap0 누락, 각 이미지의 QEMU 실패 코드 전파, 종료 시 터미널 설정 복원을 검증합니다.

## 그림 목록

| 그림 | 보여 주는 내용 | 근거 |
| --- | --- | --- |
| [저장소 현황](figures/linux-arm-emulator-dashboard.svg) | 파일·커널·패치·문서·런처·테스트 실측 | 파일 목록; `doc/*.txt`; `kernel/`; `patch/`; `start.sh`; `tests/test_launcher.py` |
| [실행 모드](figures/linux-arm-emulator-modes.svg) | 메뉴 1~4의 rootfs·커널·QEMU 설정·chroot 방식 | `start.sh`; `README.md` §Usage |
| [실행 흐름](figures/linux-arm-emulator-flow.svg) | `start.sh` 6단계와 테스트 6개 | `start.sh`; `tests/test_launcher.py` |

```bash
python3 docs/figures/make_figures.py
```

## 참고 (정확성 메모)

- rootfs 이미지(`rootfs-u1404.ext4`, `rootfs-t30.ext4`)는 저장소에 없고 에뮬레이터 릴리스에 포함됩니다. `start.sh`는 같은 위치의 `platform/` 디렉터리를 기대합니다.
- .NET Core 실행 이미지 다운로드 안내는 `README.md` §Download에 `dotnet/coreclr#3805`와 `hoult.org/coreclr/` 보관소 링크로 남아 있습니다.
- `doc/CHANGELOG.txt`는 20160610-1300 버전에서 끝나며, 대상 호스트는 Ubuntu 14.04 x64와 QEMU 2.x입니다.
- 이 저장소에는 LICENSE 파일이 없습니다 (`README.md` §License에 명시).
