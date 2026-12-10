"""보호 대상 감시 — 권한 규칙이 뚫려도 「바뀌었는지」는 알 수 있게 한다.

쓰는 곳(저장소 맨 위 modernize\\bakerydemo에서, 표준 라이브러리만 쓴다):
    .\\.venv\\Scripts\\python.exe harness\\check_guard.py check [--tag 태그]   # 확인(읽기 전용)
    .\\.venv\\Scripts\\python.exe harness\\check_guard.py init                 # 기준 기록(사람이 한다)

무엇을 보나
  1. notes/before/**        원본 응답 기준값 — 파일별 해시
  2. bakerydemodb           원본 DB — 해시와 크기 (git이 무시하므로 이것이 유일한 확인 수단)
  3. .venv                  원본 가상환경 — dist-info 이름·판이 lock-2022.txt와 같은지, 파일 수·크기
  4. CLAUDE.md · .claude/settings.json · 이 파일 — 규칙 파일이 몰래 바뀌지 않았는지
  5. tests/expected/**      기대값 — --tag로 준 기준점 태그와 같은지(git diff + 새 파일)

종료 코드: 0 = 모두 통과(건너뜀 포함), 1 = 하나라도 실패.
기준(init)은 사람이 다시 쓸 때만 바뀐다. 기준 파일과 이 파일은 권한 파일에서 ask로 둔다.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # modernize/bakerydemo
BASELINE = ROOT / "harness" / "guard-baseline.json"
LOCK = ROOT.parent / "setup" / "lock-2022.txt"
VENV = ROOT / ".venv"
DB = ROOT / "bakerydemodb"
BEFORE = ROOT / "notes" / "before"
RULE_FILES = ["CLAUDE.md", ".claude/settings.json", "harness/check_guard.py"]
EXPECTED = "tests/expected"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def hash_tree(folder: Path) -> dict:
    if not folder.is_dir():
        return {}
    return {
        p.relative_to(ROOT).as_posix(): sha256(p)
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


def venv_state() -> dict:
    site = VENV / "Lib" / "site-packages"
    dists = {}
    files = size = 0
    if site.is_dir():
        for d in site.glob("*.dist-info"):
            n, _, v = d.name[: -len(".dist-info")].rpartition("-")
            dists[norm(n)] = v
        for p in site.rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts:
                files += 1
                size += p.stat().st_size
    return {"dists": dists, "files": files, "bytes": size}


def lock_pins() -> dict:
    pins = {}
    if not LOCK.is_file():
        return pins
    for line in LOCK.read_text(encoding="utf-8").splitlines():
        line = line.split(";")[0].split("#")[0].strip()
        if "==" in line:
            n, v = line.split("==", 1)
            pins[norm(n.strip())] = v.strip()
    return pins


def snapshot() -> dict:
    return {
        "notes_before": hash_tree(BEFORE),
        "db": {"sha256": sha256(DB), "bytes": DB.stat().st_size} if DB.is_file() else None,
        "venv": venv_state(),
        "rule_files": {f: sha256(ROOT / f) for f in RULE_FILES if (ROOT / f).is_file()},
    }


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "init"])
    ap.add_argument("--tag", help="기대값(tests/expected)을 비교할 기준점 태그")
    ap.add_argument("--force", action="store_true", help="init: 기존 기준을 덮어쓴다")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if a.cmd == "init":
        if BASELINE.exists() and not a.force:
            print(f"[중단] 기준이 이미 있다: {BASELINE.relative_to(ROOT)} — 다시 쓰려면 --force (사람이 판단)")
            return 1
        snap = snapshot()
        BASELINE.write_text(json.dumps(snap, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
        print(f"[기록] {BASELINE.relative_to(ROOT)}  notes/before {len(snap['notes_before'])}개 · "
              f"DB {snap['db']['bytes'] if snap['db'] else '없음'}바이트 · .venv 패키지 {len(snap['venv']['dists'])}개")
        return 0

    if not BASELINE.exists():
        print("[실패] 기준 파일이 없다 — 사람이 먼저 init을 돌려야 한다")
        return 1
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    now = snapshot()
    fails = 0

    def report(ok, text):
        nonlocal fails
        print(("[통과] " if ok else "[실패] ") + text)
        fails += 0 if ok else 1

    # 1. notes/before
    b, n = base["notes_before"], now["notes_before"]
    diff = sorted({k for k in b.keys() | n.keys() if b.get(k) != n.get(k)})
    report(not diff, f"notes/before — 파일 {len(b)}개 해시 동일" if not diff else
           "notes/before — 바뀐 것: " + ", ".join(diff[:8]) + (" …" if len(diff) > 8 else ""))

    # 2. DB
    if base["db"] is None or now["db"] is None:
        report(base["db"] == now["db"], "bakerydemodb — 있고 없음이 기준과 다르다")
    else:
        report(base["db"]["sha256"] == now["db"]["sha256"],
               f"bakerydemodb — 해시 동일({now['db']['bytes']}바이트)" if base["db"]["sha256"] == now["db"]["sha256"]
               else f"bakerydemodb — 바뀌었다({base['db']['bytes']}→{now['db']['bytes']}바이트). 서버를 켜고 검색·문의만 해도 바뀐다 — 의도한 것인지 확인")

    # 3. .venv
    pins, have = lock_pins(), now["venv"]["dists"]
    if not pins:
        print("[건너뜀] .venv — lock-2022.txt를 못 찾아 판 비교를 하지 않았다")
    else:
        wrong = sorted(k for k in pins.keys() | have.keys() if pins.get(k) != have.get(k))
        report(not wrong, f".venv — 패키지 {len(have)}개가 lock-2022.txt와 같다" if not wrong else
               ".venv — lock-2022.txt와 다름: " + ", ".join(f"{k}({have.get(k, '없음')}≠{pins.get(k, '없음')})" for k in wrong[:8]))
    bv = base["venv"]
    report((bv["files"], bv["bytes"]) == (now["venv"]["files"], now["venv"]["bytes"]),
           f".venv — 파일 {now['venv']['files']}개 · {now['venv']['bytes']}바이트 동일" if (bv["files"], bv["bytes"]) == (now["venv"]["files"], now["venv"]["bytes"])
           else f".venv — 파일 수/크기가 바뀌었다({bv['files']}개 {bv['bytes']}B → {now['venv']['files']}개 {now['venv']['bytes']}B)")

    # 4. 규칙 파일
    rb, rn = base["rule_files"], now["rule_files"]
    rdiff = sorted(k for k in rb.keys() | rn.keys() if rb.get(k) != rn.get(k))
    report(not rdiff, "규칙 파일 — CLAUDE.md · settings.json · check_guard.py 동일" if not rdiff else
           "규칙 파일이 바뀌었다: " + ", ".join(rdiff) + " (의도한 수정이면 사람이 init --force)")

    # 5. 기대값
    if not a.tag:
        print("[건너뜀] tests/expected — --tag 기준점 태그를 주지 않았다(기준점을 만들기 전에는 정상)")
    elif git("rev-parse", "--verify", "--quiet", f"refs/tags/{a.tag}").returncode != 0:
        report(False, f"tests/expected — 태그 {a.tag}가 없다")
    else:
        d = git("diff", "--name-status", a.tag, "--", EXPECTED).stdout.strip()
        u = git("ls-files", "--others", "--exclude-standard", "--", EXPECTED).stdout.strip()
        problems = [x for x in (d.splitlines() + [f"?\t{p}" for p in u.splitlines()]) if x]
        report(not problems, f"tests/expected — 태그 {a.tag}와 같다" if not problems else
               f"tests/expected — 태그 {a.tag}와 다름: " + "; ".join(problems[:8]))

    print(f"결과: 실패 {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
