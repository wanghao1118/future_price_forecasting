"""Sync read routes without replacing host-specific proxy integrations.

Example: python3 ops/sync_forward_routes.py tencent-jassonwang \
    /data/futures_price_forecasting-forward/public_proxy.py

The remote file is backed up before an atomic update. Restart its existing
service after reviewing the result; SSH tunnels do not need to be restarted.
"""

import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
import subprocess


BEGIN = '# BEGIN Future Signal managed read routes\n'
END = '# END Future Signal managed read routes\n'


def route_sets(source):
    names = {'STATIC_PATHS', 'API_PATHS'}
    result = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in names:
                    result[target.id] = set(ast.literal_eval(node.value))
    if set(result) != names:
        raise ValueError('proxy_read_route_sets_missing')
    return result


def update_routes(source, desired):
    # Replace only this managed block, retaining host-specific read/write rules.
    if BEGIN in source:
        before, tail = source.split(BEGIN, 1)
        _, after = tail.split(END, 1)
        if after.startswith('\n'):
            after = after[1:]
        source = before + after
    current = route_sets(source)
    additions = {name: sorted(set(paths) - current[name]) for name, paths in desired.items()}
    block = ''.join(name + '.update(' + repr(paths) + ')\n'
                    for name, paths in sorted(additions.items()) if paths)
    if block:
        anchor = 'API_PATTERNS ='
        if source.count(anchor) != 1:
            raise ValueError('proxy_route_anchor_missing')
        source = source.replace(anchor, BEGIN + block + END + '\n' + anchor, 1)
    compile(source, '<forward-proxy>', 'exec')
    return source, additions


def remote_main(path):
    import os
    import sys
    import tempfile

    path = Path(path)
    desired = json.load(sys.stdin)
    original = path.read_text()
    updated, additions = update_routes(original, desired)
    backup = None
    if updated != original:
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        backup = path.with_name(path.name + '.' + stamp + '.bak')
        backup.write_text(original)
        os.chmod(str(backup), path.stat().st_mode & 0o777)
        with tempfile.NamedTemporaryFile('w', dir=str(path.parent), delete=False) as handle:
            handle.write(updated)
            temporary = handle.name
        os.chmod(temporary, path.stat().st_mode & 0o777)
        os.replace(temporary, str(path))
    print(json.dumps(dict(path=str(path), backup=str(backup) if backup else None,
                         additions=additions, sha256=hashlib.sha256(updated.encode()).hexdigest())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host')
    parser.add_argument('proxy_path')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    desired = route_sets((root / 'front_end/public_proxy.py').read_text())
    # Send only code and public route names; no credentials or application data.
    remote_code = Path(__file__).read_text().rsplit("if __name__ == '__main__':", 1)[0]
    remote_code += '\nimport sys\nremote_main(sys.argv[1])\n'
    command = 'python3 -c ' + shlex.quote(remote_code) + ' ' + shlex.quote(args.proxy_path)
    subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15', args.host, command],
                   input=json.dumps({name: sorted(paths) for name, paths in desired.items()}),
                   text=True, check=True, timeout=45)


if __name__ == '__main__':
    main()
