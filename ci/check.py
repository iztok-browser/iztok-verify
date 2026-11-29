#!/usr/bin/env python3
"""Check that every published release is consistent and verifies, without the release artifacts or any network.

For each releases/<tag>/:
  - every SHA256SUMS line has <file>.sigstore.json, and every bundle has a SHA256SUMS line;
  - SHA256SUMS.sigstore.json, when present, is checked the same way against the SHA-256 of SHA256SUMS itself;
  - the bundle's message digest is the SHA-256 that SHA256SUMS gives for the file;
  - the bundle's signature verifies over that digest with iztok-release-signing.pub;
  - its Rekor hashedrekord entry records the same digest, signature and public key;
  - the entry was logged by Rekor (log id is the SHA-256 of trust/rekor.sigstore.dev.pub), its signed entry timestamp
    verifies, its inclusion proof leads to the checkpoint's root (RFC 9162), and the checkpoint is signed by Rekor.

`ci/check.py` checks the repository; `ci/check.py --self-test` also proves that removing a bundle or changing one hash
in SHA256SUMS makes the check fail. Needs Python 3.10+ and the openssl command. Exits non-zero on any failure.
"""
import base64, hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUNDLE_TYPES = {'application/vnd.dev.sigstore.bundle.v0.3+json', 'application/vnd.dev.sigstore.bundle+json;version=0.3'}


class Failed(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise Failed(msg)


def openssl_verify(pub, data, sig, prehashed):
    """ECDSA P-256 verify: over a SHA-256 digest (prehashed) or over data hashed with SHA-256."""
    with tempfile.TemporaryDirectory() as t:
        d, s = pathlib.Path(t, 'data'), pathlib.Path(t, 'sig')
        d.write_bytes(data)
        s.write_bytes(sig)
        cmd = (['openssl', 'pkeyutl', '-verify', '-pubin', '-inkey', str(pub), '-in', str(d), '-sigfile', str(s)] if prehashed
               else ['openssl', 'dgst', '-sha256', '-verify', str(pub), '-signature', str(s), str(d)])
        return subprocess.run(cmd, capture_output=True).returncode == 0


def der(pub):
    return subprocess.run(['openssl', 'pkey', '-pubin', '-in', str(pub), '-outform', 'DER'], capture_output=True, check=True).stdout


def merkle_root(leaf, index, size, path):
    """RFC 9162 section 2.1.3.2: the root an inclusion proof leads to."""
    need(0 <= index < size, f'inclusion proof index {index} is outside a tree of {size}')
    fn, sn, r = index, size - 1, leaf
    for p in path:
        need(sn != 0, 'inclusion proof is longer than the tree allows')
        if fn % 2 == 1 or fn == sn:
            r = hashlib.sha256(b'\x01' + p + r).digest()
            if fn % 2 == 0:
                while fn % 2 == 0 and fn != 0:
                    fn >>= 1
                    sn >>= 1
        else:
            r = hashlib.sha256(b'\x01' + r + p).digest()
        fn >>= 1
        sn >>= 1
    need(sn == 0, 'inclusion proof is shorter than the tree needs')
    return r


def check_bundle(path, hexdigest, release_key, rekor_key):
    b = json.loads(path.read_text())
    need(b.get('mediaType') in BUNDLE_TYPES, f'{path.name}: not a Sigstore v0.3 bundle')
    ms = b['messageSignature']
    need(ms['messageDigest']['algorithm'] == 'SHA2_256', f'{path.name}: digest is not SHA-256')
    digest = base64.b64decode(ms['messageDigest']['digest'])
    need(digest.hex() == hexdigest, f'{path.name}: bundle digest {digest.hex()} is not the SHA256SUMS hash {hexdigest}')
    sig = base64.b64decode(ms['signature'])
    need(openssl_verify(release_key, digest, sig, prehashed=True), f'{path.name}: signature does not verify with {release_key.name}')

    entries = b['verificationMaterial']['tlogEntries']
    need(entries, f'{path.name}: no Rekor entry')
    for e in entries:
        body_b64 = e['canonicalizedBody']
        body = base64.b64decode(body_b64)
        rec = json.loads(body)
        need((rec['kind'], rec['apiVersion']) == ('hashedrekord', '0.0.1'), f'{path.name}: Rekor entry is not hashedrekord 0.0.1')
        spec = rec['spec']
        need(spec['data']['hash'] == {'algorithm': 'sha256', 'value': hexdigest}, f'{path.name}: Rekor entry records another digest')
        need(base64.b64decode(spec['signature']['content']) == sig, f'{path.name}: Rekor entry records another signature')
        logged_key = base64.b64decode(spec['signature']['publicKey']['content']).decode()
        need(logged_key.split() == release_key.read_text().split(), f'{path.name}: Rekor entry records another public key')

        log_id = base64.b64decode(e['logId']['keyId'])
        need(log_id == hashlib.sha256(der(rekor_key)).digest(), f'{path.name}: entry is not from the pinned Rekor log')
        promise = json.dumps({'body': body_b64, 'integratedTime': int(e['integratedTime']), 'logID': log_id.hex(),
                              'logIndex': int(e['logIndex'])}, sort_keys=True, separators=(',', ':')).encode()
        set_sig = base64.b64decode(e['inclusionPromise']['signedEntryTimestamp'])
        need(openssl_verify(rekor_key, promise, set_sig, prehashed=False), f'{path.name}: Rekor signed entry timestamp does not verify')

        p = e['inclusionProof']
        size, root = int(p['treeSize']), base64.b64decode(p['rootHash'])
        leaf = hashlib.sha256(b'\x00' + body).digest()
        need(merkle_root(leaf, int(p['logIndex']), size, [base64.b64decode(h) for h in p['hashes']]) == root,
             f'{path.name}: inclusion proof does not lead to the root hash')
        note, _, sigs = p['checkpoint']['envelope'].partition('\n\n')
        lines = note.split('\n')
        need(int(lines[1]) == size and base64.b64decode(lines[2]) == root, f'{path.name}: checkpoint is for another tree')
        signed = False
        for line in sigs.strip('\n').split('\n'):
            name, _, s = line.removeprefix('— ').rpartition(' ')
            raw = base64.b64decode(s)
            if name == lines[0].split(' - ')[0] and raw[:4] == log_id[:4]:
                signed = openssl_verify(rekor_key, (note + '\n').encode(), raw[4:], prehashed=False)
        need(signed, f'{path.name}: checkpoint is not signed by the pinned Rekor key')


def check(root):
    release_key, rekor_key = root / 'iztok-release-signing.pub', root / 'trust' / 'rekor.sigstore.dev.pub'
    releases = sorted(d for d in (root / 'releases').iterdir() if d.is_dir())
    need(releases, 'no releases')
    failures, checked = [], 0
    for rel in releases:
        try:
            sums = rel / 'SHA256SUMS'
            need(sums.is_file(), f'{rel.name}: no SHA256SUMS')
            listed = {}
            for n, line in enumerate(sums.read_text().splitlines(), 1):
                h, sep, name = line.partition('  ')
                need(sep and len(h) == 64 and all(c in '0123456789abcdef' for c in h) and name and '/' not in name,
                     f'{rel.name}/SHA256SUMS:{n}: not "<sha256>  <file>"')
                need(name not in listed, f'{rel.name}/SHA256SUMS:{n}: {name} is listed twice')
                listed[name] = h
            bundles = {p.name.removesuffix('.sigstore.json') for p in rel.glob('*.sigstore.json')}
            for name in sorted(set(listed) - bundles):
                failures.append(f'{rel.name}: {name} is in SHA256SUMS but has no {name}.sigstore.json')
            # A small file published here (release.json, sbom.cdx.json) must hash to its line; one that SHA256SUMS
            # does not list is checked against its own hash, so SHA256SUMS itself is the only unlisted bundle allowed.
            for name in sorted(listed):
                if (rel / name).is_file() and hashlib.sha256((rel / name).read_bytes()).hexdigest() != listed[name]:
                    failures.append(f'{rel.name}: {name} does not hash to its SHA256SUMS line')
            for name in sorted(bundles - set(listed) - {'SHA256SUMS'}):
                if (rel / name).is_file():
                    listed[name] = hashlib.sha256((rel / name).read_bytes()).hexdigest()
                else:
                    failures.append(f'{rel.name}: {name}.sigstore.json has no SHA256SUMS line and {name} is not here')
            for name in sorted(set(listed) & bundles):
                try:
                    check_bundle(rel / f'{name}.sigstore.json', listed[name], release_key, rekor_key)
                    checked += 1
                except (Failed, KeyError, ValueError, IndexError) as e:
                    failures.append(f'{rel.name}: {e}')
            if 'SHA256SUMS' in bundles:
                check_bundle(rel / 'SHA256SUMS.sigstore.json', hashlib.sha256(sums.read_bytes()).hexdigest(), release_key, rekor_key)
                checked += 1
        except (Failed, KeyError, ValueError, IndexError) as e:
            failures.append(f'{rel.name}: {e}')
    return failures, checked, len(releases)


def self_test():
    """The check must fail when a bundle is removed or one SHA256SUMS hash is changed."""
    ok = True
    for what in ('remove a bundle', 'change one hash in SHA256SUMS'):
        with tempfile.TemporaryDirectory() as t:
            copy = pathlib.Path(t, 'repo')
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('.git'))
            rel = sorted((copy / 'releases').iterdir())[0]
            if what == 'remove a bundle':
                next(p for p in rel.glob('*.sigstore.json') if p.name != 'SHA256SUMS.sigstore.json').unlink()
            else:
                s = rel / 'SHA256SUMS'
                line = s.read_text()
                s.write_text(('0' if line[0] != '0' else '1') + line[1:])
            failures, _, _ = check(copy)
            print(f"{'ok  ' if failures else 'FAIL'} self-test: {what} {'is caught' if failures else 'is NOT caught'}")
            ok &= bool(failures)
    return ok


def main():
    failures, checked, releases = check(ROOT)
    for f in failures:
        print(f'FAIL {f}')
    if not failures:
        print(f'ok   {checked} bundles in {releases} releases match SHA256SUMS, verify with the release key, and are in Rekor')
    ok = not failures and ('--self-test' not in sys.argv or self_test())
    print('check: passed' if ok else 'check: FAILED')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
