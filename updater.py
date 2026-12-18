"""자동 업데이트 (v17 · 1.4.0부터)
GitHub 최신 Release를 보고 → 더 새 판이면 zip을 받아 풀고 → 공식 서명(verify.py)이 맞을 때만 →
앱이 직접 파일을 바꾸고(swap) 새 exe를 켠 뒤 끝남. 설정·일정은 %APPDATA%라 그대로.
시험용 환경 변수: PCPET_UPDATE_API(최신 판 정보 주소, file:// 가능) · PCPET_FAKE_VERSION(내 판 번호 속이기)"""
import json, os, re, shutil, subprocess, tempfile, urllib.request, zipfile
import verify

API = os.environ.get('PCPET_UPDATE_API', 'https://api.github.com/repos/kiseok919-coder/pc-status-pet/releases/latest')
ASSET = 'PC-Status-Pet-windows.zip'
UA = {'User-Agent': 'pc-status-pet-updater', 'Accept': 'application/vnd.github+json'}


def vtuple(v):
    return tuple(int(x) for x in re.findall(r'\d+', v)[:3])


def latest():
    """(판 번호, zip 주소)"""
    with urllib.request.urlopen(urllib.request.Request(API, headers=UA), timeout=20) as r:
        j = json.load(r)
    url = next(a['browser_download_url'] for a in j['assets'] if a['name'] == ASSET)
    return j['tag_name'].lstrip('v'), url


def newer(mine, theirs):
    return vtuple(theirs) > vtuple(mine)


def download(url, work):
    """zip 받아 풀기 → 새 판 폴더(PC상태펫.exe가 든 곳)"""
    zp = os.path.join(work, 'update.zip')
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA['User-Agent']}), timeout=60) as r, open(zp, 'wb') as f:
        shutil.copyfileobj(r, f, 1 << 20)
    out = os.path.join(work, 'new')
    with zipfile.ZipFile(zp) as z:
        z.extractall(out)                     # zipfile은 '..'·절대 경로를 막아 줌
    os.remove(zp)
    for dp, _, fs in os.walk(out):
        if 'PC상태펫.exe' in fs:
            return dp
    raise RuntimeError('zip 안에 PC상태펫.exe 없음')


def files_to_remove(base, new_root):
    """옛 판 목록에는 있고 새 판에는 없는 파일(남아 있으면 정품 확인이 '수정된 판'이 됨)"""
    try:
        old = set(json.load(open(os.path.join(base, 'manifest.json'), encoding='utf-8'))['files'])
        new = set(json.load(open(os.path.join(new_root, 'manifest.json'), encoding='utf-8'))['files'])
    except Exception:
        return []
    return sorted(old - new)


def prepare(base, url, log_dir):
    """받기 + 서명 확인. 공식 판이면 (새 판 폴더, 작업 폴더), 아니면 예외"""
    work = tempfile.mkdtemp(prefix='pcpet_update_')
    try:
        root = download(url, work)
        st = verify.check(root, True)
        if st != 'official':
            raise RuntimeError(f'받은 판 정품 확인 실패: {st}')
        return root, work
    except Exception:
        shutil.rmtree(work, ignore_errors=True)
        raise


def old_dir(base):
    # 옛 파일 보관 자리: base 바로 옆(같은 드라이브라 이름만 바꾸면 옮겨짐, base 안이 아니라 정품 확인에 안 섞임)
    return os.path.join(os.path.dirname(base), '.PC상태펫_old')


def swap(base, root):
    """실행 중인 파일도 '이름 바꾸기'는 되는 점을 이용: 옛 파일을 옆 폴더로 옮기고 새 파일을 넣음.
    PowerShell 같은 도우미 없이 앱이 직접 함(숨은 PowerShell은 백신이 악성으로 오해함, 12-18 확인).
    하나라도 실패하면 옮긴 옛 파일을 되돌리고 예외."""
    new_files = json.load(open(os.path.join(root, 'manifest.json'), encoding='utf-8'))['files']
    rels = sorted(set(new_files) | {'manifest.json', 'manifest.sig'})
    olds = rels + files_to_remove(base, root)
    od = old_dir(base)
    shutil.rmtree(od, ignore_errors=True)
    moved, added = [], []
    try:
        for rel in olds:
            src = os.path.join(base, rel)
            if os.path.exists(src):
                dst = os.path.join(od, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                os.rename(src, dst); moved.append((src, dst))
        for rel in rels:
            dst = os.path.join(base, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(os.path.join(root, rel), dst); added.append(dst)
    except Exception:
        for dst in added:
            try:
                os.remove(dst)
            except OSError:
                pass
        for src, dst in reversed(moved):
            try:
                os.rename(dst, src)
            except OSError:
                pass
        raise


def cleanup(base):
    """다음에 켤 때: 옮겨 둔 옛 파일·받은 임시 폴더 지우기"""
    shutil.rmtree(old_dir(base), ignore_errors=True)
    t = tempfile.gettempdir()
    for n in os.listdir(t):
        if n.startswith('pcpet_update_'):
            shutil.rmtree(os.path.join(t, n), ignore_errors=True)


def restart(base, pid):
    """새 exe를 켬 — 새 exe는 이 프로세스(pid)가 끝나길 기다렸다가 시작(--after-update)"""
    subprocess.Popen([os.path.join(base, 'PC상태펫.exe'), '--after-update', str(pid)], cwd=base, close_fds=True)


if __name__ == '__main__':      # 자체 점검
    d = tempfile.mkdtemp(); base, root = os.path.join(d, 'app'), os.path.join(d, 'new')
    for r, files in ((base, {'a.exe': 'old', 'x/keep.dll': 'old', 'x/gone.txt': 'old'}), (root, {'a.exe': 'new', 'x/keep.dll': 'new', 'y/add.txt': 'new'})):
        for rel, t in files.items():
            os.makedirs(os.path.dirname(os.path.join(r, rel)), exist_ok=True); open(os.path.join(r, rel), 'w').write(t)
        json.dump({'files': {k: '' for k in files}}, open(os.path.join(r, 'manifest.json'), 'w'))
        open(os.path.join(r, 'manifest.sig'), 'w').write(r)
    swap(base, root)
    got = {os.path.relpath(os.path.join(dp, n), base).replace(os.sep, '/'): open(os.path.join(dp, n)).read()
           for dp, _, fs in os.walk(base) for n in fs if not n.startswith('manifest')}
    assert got == {'a.exe': 'new', 'x/keep.dll': 'new', 'y/add.txt': 'new'}, got
    assert os.path.exists(os.path.join(old_dir(base), 'x', 'gone.txt'))
    cleanup(base); assert not os.path.exists(old_dir(base))
    # 실패하면 되돌림: 새 판 파일 하나를 못 읽게(폴더로) 만들어 복사 실패 유도
    os.remove(os.path.join(root, 'y', 'add.txt')); os.makedirs(os.path.join(root, 'y', 'add.txt'))
    for rel in ('a.exe', 'x/keep.dll'):
        open(os.path.join(base, rel), 'w').write('cur')
    try:
        swap(base, root); raise SystemExit('should fail')
    except (OSError, shutil.Error):
        pass
    assert open(os.path.join(base, 'a.exe')).read() == 'cur' and open(os.path.join(base, 'x', 'keep.dll')).read() == 'cur'
    shutil.rmtree(d)
    assert newer('1.3.1', '1.4.0') and newer('1.4.0', 'v1.4.1') and not newer('1.4.0', '1.4.0') and not newer('1.4.0', '1.3.9')
    assert vtuple('v1.10.0') > vtuple('1.9.9')
    print('ok')
