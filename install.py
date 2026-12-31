import os, shutil, hashlib, tempfile
from pathlib import Path
home=Path(os.getenv("CODEX_HOME") or Path.home()/".codex")
dst=home/"skills"/"chat-index"
src=Path(__file__).resolve().parent/"chat-index"
old={"SKILL.md":"875B1A5ACF567F0F7EDCC9DE935BDA902B96B7F2D90564A3A0928E1ACE860BD0","scripts/report.py":"25A805D813BDCC7C3482C01B2884697BEF7DFB85C5320ADAD98D8780318A97AA","agents/openai.yaml":"775179FD25D7230D98AE330715F81DF7A3326F06C4A5AA6219DA1FF53FFE4FD0"}
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
new={k:digest(src/k) for k in old}
exists=dst.exists()
if exists:
    current={k:digest(dst/k) for k in old}
    if current==new:
        print("Already up to date.")
        raise SystemExit
    if current not in (old,{'SKILL.md': 'CB97EC10387FCA919E81BDCDF0C76DA0787502B718F8EE7C7D7F0177B21E5F1E', 'scripts/report.py': '6A87EB683493ACF9FCEBCB6BFA1603BF29ACB8EF3616A308CF68802169A16B9A', 'agents/openai.yaml': '775179FD25D7230D98AE330715F81DF7A3326F06C4A5AA6219DA1FF53FFE4FD0'},{'SKILL.md': 'E09FD1925EDC33DD6BD58C9D33A0710FEF81E617C8D58C43FDF22D0A492AB2E8', 'scripts/report.py': 'CF6DA0417CD74CF9606FA7B664163C27BEFEC805611E5FB1DF1E3C3B86861CA7', 'agents/openai.yaml': '775179FD25D7230D98AE330715F81DF7A3326F06C4A5AA6219DA1FF53FFE4FD0'}):
        raise SystemExit("Local modifications detected. No files changed.")
    backup=home/("chat-index-backup-"+os.urandom(6).hex()); backup.mkdir()
    for k in old:
        (backup/k).parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(dst/k,backup/k)
    print("Backup:",backup)
else:
    dst.mkdir(parents=True)
changed=[]
try:
    for k in old:
        if exists and current[k]==new[k]: continue
        target=dst/k
        target.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent,delete=False) as f:
            tmp=Path(f.name)
            f.write((src/k).read_bytes())
        try:
            os.replace(tmp,target)
            changed.append(k)
        finally:
            tmp.unlink(missing_ok=True)
    if any(digest(dst/k)!=new[k] for k in old): raise IOError("Verification failed")
except Exception:
    if exists:
        for k in changed: shutil.copy2(backup/k,dst/k)
    raise
print("Installed:",dst)

