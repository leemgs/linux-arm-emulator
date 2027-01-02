#!/usr/bin/env python3
"""Regenerate the SVG figures in docs/figures/ (run: python3 docs/figures/make_figures.py).

All numbers are read from this repository's own files: doc/*.txt, start.sh,
tests/test_launcher.py, kernel/, patch/, and the file list (excluding docs/ and .git).
Uses the vendored svgchart.py (standard library only).
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
import svgchart as S
from svgchart import E

BLUE, GREEN, AMBER, RED, GREY, PURPLE, CYAN, PINK = '#2563eb', '#16a34a', '#d97706', '#dc2626', '#64748b', '#7c3aed', '#0891b2', '#db2777'
EXTRA = ('<style>.pt{font-size:13px;font-weight:700}.tag{font-size:10px;fill:#6b7280}'
         '.big{font-size:26px;font-weight:800}.kl{font-size:12px}'
         '.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:10px}'
         '@media (prefers-color-scheme: dark){.tag{fill:#9ca3af}}</style>')
ARROW = ('<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">'
         '<path d="M0,0 L6,3 L0,6 z" fill="#64748b"/></marker></defs>')


def _read(rel):
    return open(os.path.join(ROOT, rel), encoding='utf-8').read()


def _nl(rel):
    return _read(rel).count('\n')


def _files(exclude_dirs=('docs', '.git')):
    out = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if not (base == ROOT and d in exclude_dirs)]
        for f in files:
            out.append(os.path.relpath(os.path.join(base, f), ROOT).replace(os.sep, '/'))
    return sorted(out)


FILES = _files()
DOCS = sorted(f for f in FILES if f.startswith('doc/'))
DOC_LINES = sum(_nl(f) for f in DOCS)
KERNEL = sorted(f for f in FILES if f.startswith('kernel/'))
PATCHES = sorted(f for f in FILES if f.startswith('patch/'))
START_LINES = _nl('start.sh')
TEST_LINES = _nl('tests/test_launcher.py')
TESTS = len(re.findall(r'def test_', _read('tests/test_launcher.py')))


def dashboard():
    W = 760
    kpis = [
        (str(len(FILES)), '저장소 파일', 'docs/·.git 제외 실측'),
        (str(len(KERNEL)), '사전 빌드 커널', 'kernel/ zImage 2 · dtb 2'),
        (str(len(DOCS)), 'doc/ 안내 문서', f'{DOC_LINES}줄 (README·NETWORK·NFS 등)'),
        (str(len(PATCHES)), 'patch/ 패치·설정', 'kernel 3 · busybox 1 · misc 1 · qemu 2'),
        (str(START_LINES), 'start.sh 줄 수', '대화형 런처 (bash)'),
        (str(TESTS), '오프라인 런처 테스트', f'tests/test_launcher.py {TEST_LINES}줄'),
        ('4', '메뉴 모드', 'User 1·2 · Developer 3·4 (+q)'),
        ('0', 'LICENSE 파일', 'README: 라이선스 파일 없음'),
    ]
    colors = [BLUE, PURPLE, CYAN, GREEN, AMBER, PINK, RED, GREY]
    o = [EXTRA]
    y = 44
    per, gap = 4, 10
    cw = (W - 28 - (per - 1) * gap) / per
    for i, (val, lab, tag) in enumerate(kpis):
        r, c = divmod(i, per)
        x = 14 + c * (cw + gap)
        yy = y + r * 84
        col = colors[i % len(colors)]
        o.append(f'<rect class="card" x="{x:.1f}" y="{yy}" width="{cw:.1f}" height="74" rx="10"/>'
                 f'<rect x="{x:.1f}" y="{yy}" width="4" height="74" rx="2" fill="{col}"/>'
                 f'<text class="big" x="{x+12:.1f}" y="{yy+34}" style="fill:{col}">{E(val)}</text>'
                 f'<text class="kl" x="{x+12:.1f}" y="{yy+53}">{E(lab)}</text>'
                 f'<text class="tag" x="{x+12:.1f}" y="{yy+67}">{E(tag)}</text>')
    y += 2 * 84 + 6
    # left card: file groups
    o.append(f'<rect class="card" x="14" y="{y}" width="360" height="190" rx="10"/>'
             f'<text class="pt" x="26" y="{y+24}">파일 구성 (저장소 파일 {len(FILES)}개)</text>')
    groups = [('patch/ 패치·설정', len(PATCHES), AMBER),
              ('doc/ 안내 문서', len(DOCS), CYAN),
              ('kernel/ 커널 이미지', len(KERNEL), PURPLE),
              ('root · assets · tests', len(FILES) - len(PATCHES) - len(DOCS) - len(KERNEL), BLUE)]
    mx = max(g[1] for g in groups)
    for i, (name, n, col) in enumerate(groups):
        ry = y + 42 + i * 34
        bw = 190 * n / mx
        o.append(f'<text class="l" x="184" y="{ry+14}" text-anchor="end">{E(name)}</text>'
                 f'<rect x="192" y="{ry+2}" width="{max(bw,2):.1f}" height="18" rx="4" fill="{col}"/>'
                 f'<text class="v" x="{198+bw:.1f}" y="{ry+16}">{n}</text>')
    o.append(f'<text class="tag" x="26" y="{y+180}">kernel/: Linux 3.10·4.3 vexpress-v2p-ca9 zImage+dtb 각 2개</text>')
    # right card: doc notes
    x2 = 386
    o.append(f'<rect class="card" x="{x2}" y="{y}" width="{W-14-x2}" height="190" rx="10"/>'
             f'<text class="pt" x="{x2+12}" y="{y+24}">doc/ 안내 문서 {len(DOCS)}개 · {DOC_LINES}줄</text>')
    rows = [(f, _nl(f)) for f in DOCS]
    for i, (name, n) in enumerate(rows[:11]):
        r, c = divmod(i, 3)
        tx = x2 + 12 + c * 116
        ty = y + 52 + r * 32
        label = name.replace('doc/', '').replace('.txt', '')
        o.append(f'<text class="mono" x="{tx}" y="{ty}">{E(label)}</text>'
                 f'<text class="v" x="{tx}" y="{ty+13}">{n}줄</text>')
    o.append(f'<text class="tag" x="{x2+12}" y="{y+180}">README·CHANGELOG·NETWORK·NFS·SSHFS·USB 등 안내</text>')
    y += 190
    return S._wrap(W, y + 30, 'linux-arm-emulator 저장소 현황 — 파일·커널·패치·문서 실측',
                   ''.join(o),
                   '저장소 파일 목록(docs/·.git 제외) · doc/*.txt · kernel/ · patch/ · start.sh · tests/test_launcher.py',
                   'linux-arm-emulator의 파일 구성, 사전 빌드 커널, 패치, 문서, 런처와 테스트 실측')


def modes():
    W = 760
    o = [EXTRA, ARROW,
         '<text class="s" x="14" y="46">start.sh 메뉴와 README §Usage 기준 — User 모드는 QEMU 시스템 모드, Developer 모드는 chroot 모드입니다.</text>']
    cards = [
        ('1 · User', 'Ubuntu/ARM (Hard-FP ABI)', 'rootfs-u1404.ext4',
         'qemu-system-arm -M vexpress-a9 -smp cores=2 -m 1024', 'kernel43+zImage/ca9 dtb · -net tap tap0', BLUE),
        ('2 · User', 'Linux/ARM (Soft-FP ABI)', 'rootfs-t30.ext4',
         'qemu-system-arm -M vexpress-a9 -smp cores=2 -m 1024', 'kernel43+zImage/ca9 dtb · -net tap tap0', CYAN),
        ('3 · Developer', 'Ubuntu/ARM chroot', 'rootfs-u1404.ext4',
         'mount platform/rootfs → ./platform/binding/', 'chroot + qemu-arm-static(비-ARM 호스트)', GREEN),
        ('4 · Developer', 'Linux/ARM chroot', 'rootfs-t30.ext4',
         'mount platform/rootfs → ./platform/binding/', 'chroot + qemu-arm-static(비-ARM 호스트)', PURPLE),
    ]
    cw = (W - 28 - 12) / 2
    for i, (tag, title, img, cmd, note, col) in enumerate(cards):
        r, c = divmod(i, 2)
        x = 14 + c * (cw + 12)
        y = 60 + r * 132
        o.append(f'<rect class="card" x="{x:.1f}" y="{y}" width="{cw:.1f}" height="120" rx="10"/>'
                 f'<rect x="{x:.1f}" y="{y}" width="5" height="120" rx="2" fill="{col}"/>'
                 f'<text class="tag" x="{x+16:.1f}" y="{y+20}">{E(tag)}</text>'
                 f'<text class="pt" x="{x+16:.1f}" y="{y+40}">{E(title)}</text>'
                 f'<text class="mono" x="{x+16:.1f}" y="{y+60}">platform/{E(img)}</text>'
                 f'<text class="mono" x="{x+16:.1f}" y="{y+78}">{E(cmd)}</text>'
                 f'<text class="tag" x="{x+16:.1f}" y="{y+98}">{E(note)}</text>')
    y2 = 60 + 2 * 132 + 4
    o.append(f'<rect class="card" x="14" y="{y2}" width="{W-28}" height="120" rx="10"/>'
             f'<text class="pt" x="30" y="{y2+24}">공통 설정과 안전장치 (start.sh)</text>'
             f'<text class="mono" x="30" y="{y2+46}">__arch = -M vexpress-a9 -smp cores=2 -m 1024</text>'
             f'<text class="mono" x="30" y="{y2+64}">__kernel = ./kernel/kernel43-zImage-vexpress -dtb ./kernel/kernel43-vexpress-v2p-ca9.dtb</text>'
             f'<text class="mono" x="30" y="{y2+82}">__kernelopt = console=ttyAMA0,115200 rw security=none ... root=/dev/mmcblk0</text>'
             f'<text class="tag" x="30" y="{y2+104}">대화형 터미널이면 stty intr ^] 로 Ctrl-C를 게스트에 넘기고 종료 시 원래 터미널 설정을 복원합니다.</text>')
    return S._wrap(W, y2 + 120 + 30, '실행 모드 4가지 — QEMU User 모드와 chroot Developer 모드',
                   ''.join(o),
                   'start.sh (select_guestos · set_configuration · start_emulator · goto_arm_chroot_env) · README.md §Usage',
                   'linux-arm-emulator 런처의 메뉴 1~4, 각 모드가 사용하는 rootfs와 커널, 공통 QEMU 설정')


def flow():
    W = 760
    o = [EXTRA, ARROW,
         '<text class="s" x="14" y="46">start.sh 실행 순서와 tests/test_launcher.py가 검증하는 지점 — 실패 경로는 README §Testing 기준입니다.</text>']
    steps = [
        ('1 · 터미널 준비', "stty -g 저장 → stty intr '^]' → trap EXIT에서 원래 터미널 설정 복원 (대화형 터미널만)", BLUE),
        ('2 · 기본 설정', 'set_configuration: vexpress-a9 · cores=2 · 1024MB · kernel43 zImage+dtb · lan9118 tap0', CYAN),
        ('3 · 메뉴 선택', '인자 없으면 select_guestos 반복(1|2|3|4|q) · 인자 있으면 바로 실행 · 잘못된 값은 return 2', PURPLE),
        ('4 · User 모드 (1·2)', 'tap0 확인(없으면 안내 후 exit 1) → platform/rootfs-*.ext4 확인 → qemu-system-arm 실행 → 종료 코드 반환', GREEN),
        ('5 · Developer 모드 (3·4)', 'rootfs·binding 확인 → 7개 마운트(proc·dev·dev/pts·run/shm·sys·/work/nfs) → chroot → 역순 umount', AMBER),
        ('6 · 종료 · 테스트', "q는 return 0 · trap이 터미널 복원 · 테스트: bash -n start.sh + unittest discover -s tests ({TESTS}개)".replace('{TESTS}', str(TESTS)), RED),
    ]
    y = 62
    for i, (title, desc, col) in enumerate(steps):
        o.append(f'<rect class="card" x="24" y="{y}" width="712" height="56" rx="9"/>'
                 f'<rect x="24" y="{y}" width="5" height="56" rx="2" fill="{col}"/>'
                 f'<text class="pt" x="40" y="{y+21}">{E(title)}</text>'
                 f'<text class="s" x="40" y="{y+40}">{E(desc)}</text>')
        if i < len(steps) - 1:
            o.append(f'<line x1="380" y1="{y+56}" x2="380" y2="{y+67}" stroke="#64748b" stroke-width="1.8" marker-end="url(#ar)"/>')
        y += 68
    o.append(f'<rect class="card" x="24" y="{y}" width="712" height="96" rx="10"/>'
             f'<text class="pt" x="40" y="{y+22}">tests/test_launcher.py — mock QEMU·네트워크로 검증하는 {TESTS}개 테스트 (실제 부팅 없음)</text>'
             f'<text class="s" x="40" y="{y+42}">test_quit_without_terminal · test_invalid_argument · test_menu_reprompts_and_eof_exits</text>'
             f'<text class="s" x="40" y="{y+60}">test_qemu_failure_is_propagated_for_each_image · test_missing_tap_does_not_start_qemu</text>'
             f'<text class="s" x="40" y="{y+78}">test_terminal_settings_are_restored_on_quit — 실제 부팅·chroot에는 릴리스의 rootfs 이미지와 호스트 패키지가 필요합니다.</text>')
    return S._wrap(W, y + 96 + 26, 'start.sh 실행 흐름 — 터미널 준비 → 메뉴 → QEMU/chroot → 정리',
                   ''.join(o),
                   'start.sh · tests/test_launcher.py · README.md §Usage·§Testing',
                   'linux-arm-emulator start.sh가 메뉴 선택에 따라 QEMU 또는 chroot를 실행하고 터미널을 복원하는 흐름')


if __name__ == '__main__':
    S.save(os.path.join(HERE, 'linux-arm-emulator-dashboard.svg'), dashboard())
    S.save(os.path.join(HERE, 'linux-arm-emulator-modes.svg'), modes())
    S.save(os.path.join(HERE, 'linux-arm-emulator-flow.svg'), flow())
    print('wrote 3 SVGs to', HERE)
