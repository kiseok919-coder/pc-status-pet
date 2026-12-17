"""정품 확인: 공식 판은 exe 폴더에 manifest.json(파일별 SHA-256)과 manifest.sig(Ed25519 서명)가 있다.
한계: exe 자체를 고쳐 이 확인을 빼 버린 판은 속일 수 있다. 바뀐 그림·dll·추가된 파일은 잡는다."""
import hashlib, json, os
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

PUBKEY = '4d2d9b94f34b7153ebf04dd2c7725afaf2758969d589ac5be8fa3f6d59ec534a'
OFFICIAL_URL = 'https://github.com/kiseok919-coder/pc-status-pet/releases/latest'
SKIP = {'manifest.json', 'manifest.sig'}

# 결과: official(공식 판) · modified(서명은 있는데 파일이 바뀜) · unofficial(서명 없음, 직접 빌드) · dev(소스로 실행)
LABEL = {
    'checking': ('🔍 정품 확인 중…', ''),
    'official': ('✅ 공식 판', '공식 배포 파일 그대로예요.'),
    'modified': ('⚠️ 수정된 판', '누군가 파일을 바꿨어요. 공식 링크에서 다시 받아 주세요.'),
    'unofficial': ('ℹ️ 공식 판 아님', '직접 빌드했거나 다른 곳에서 받은 판이에요.'),
    'dev': ('🛠 개발용', '소스로 실행 중이에요.'),
}


def _sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def check(root, frozen=True):
    if not frozen:
        return 'dev'
    mj, ms = os.path.join(root, 'manifest.json'), os.path.join(root, 'manifest.sig')
    if not (os.path.exists(mj) and os.path.exists(ms)):
        return 'unofficial'
    try:
        data, sig = open(mj, 'rb').read(), open(ms, 'rb').read()
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUBKEY)).verify(sig, data)
        files = json.loads(data)['files']
        seen = set()
        for dp, _, fs in os.walk(root):
            for n in fs:
                rel = os.path.relpath(os.path.join(dp, n), root).replace('\\', '/')
                if rel in SKIP:
                    continue
                if rel not in files or _sha(os.path.join(dp, n)) != files[rel]:
                    return 'modified'
                seen.add(rel)
        return 'official' if seen == set(files) else 'modified'
    except Exception:
        return 'modified'


if __name__ == '__main__':      # 자체 시험: python verify.py <exe 폴더>
    import sys
    print(check(sys.argv[1]))
