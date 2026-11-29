# iztok-verify

Public verification material for Iztok releases: the release signing public key and, per release, the SHA-256 of
each published artifact and its Sigstore bundle (cosign signature plus the Rekor transparency-log entry).

Iztok's source and binaries are not here. This lets anyone who holds an Iztok release artifact check that it is the
one Iztok's release pipeline signed (key in GCP KMS, signed with cosign) and that the signature is in the public
Rekor log.

```sh
v=v0.2.0-preview; f=iztok-0.2.0-preview-linux-x86_64.tar.xz
grep " $f\$" releases/$v/SHA256SUMS | sha256sum -c
cosign verify-blob --key iztok-release-signing.pub --bundle releases/$v/$f.sigstore.json "$f"
```

Used by zeta-reticuli-inc/workstation, which installs Iztok in the developer workstation image and pins the same
digest.

## What CI checks

`ci/check.py` (run by `.github/workflows/ci.yml`, offline, with no artifacts or secrets) checks every `releases/<tag>/`:
each `SHA256SUMS` line has a `<file>.sigstore.json` and each bundle has a line; the bundle's digest is that line's
hash; its signature verifies with `iztok-release-signing.pub`; its Rekor entry records the same digest, signature and
key; and the entry is in the Rekor log pinned in `trust/rekor.sigstore.dev.pub` (signed entry timestamp, inclusion
proof to the checkpoint root, checkpoint signature). `SHA256SUMS.sigstore.json`, once published, is checked against
`SHA256SUMS` itself. `python3 ci/check.py --self-test` also proves that removing a bundle or changing a hash fails.
