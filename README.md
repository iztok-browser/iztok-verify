# iztok-verify

Public verification material for Iztok releases: the release signing public key and, per release, the SHA-256 of
each published artifact and its Sigstore bundle (cosign signature plus the Rekor transparency-log entry).

Iztok's source and binaries are not here. This lets anyone who holds an Iztok release artifact check that it is the
one Iztok's release pipeline signed (key in GCP KMS, signed with cosign) and that the signature is in the public
Rekor log.

```sh
v=v0.2.0-preview; f=iztok_0.2.0-preview_amd64.deb   # or iztok-0.2.0-preview-linux-x86_64.tar.xz
# 1. SHA256SUMS is the release's own signed list of every artifact.
cosign verify-blob --key iztok-release-signing.pub --bundle releases/$v/SHA256SUMS.sigstore.json releases/$v/SHA256SUMS
# 2. The file you downloaded is the one in that list.
grep " $f\$" releases/$v/SHA256SUMS | sha256sum -c
# 3. Optionally, its own signature and Rekor entry too.
cosign verify-blob --key iztok-release-signing.pub --bundle releases/$v/$f.sigstore.json "$f"
```

Each `releases/<tag>/` holds the release's `SHA256SUMS`, `release.json` and `sbom.cdx.json` and a `.sigstore.json`
bundle for each of them and for every artifact, copied unmodified from the release. v0.0.0 is not mirrored: it was
signed with an earlier key that no release publishes, so this repository cannot vouch for it.

Used by zeta-reticuli-inc/workstation, which installs Iztok in the developer workstation image and pins the same
digest.

## What CI checks

`ci/check.py` (run by `.github/workflows/ci.yml`, offline, with no artifacts or secrets) checks every `releases/<tag>/`:
each `SHA256SUMS` line has a `<file>.sigstore.json` and each bundle has a line; the bundle's digest is that line's
hash; its signature verifies with `iztok-release-signing.pub`; its Rekor entry records the same digest, signature and
key; and the entry is in the Rekor log pinned in `trust/rekor.sigstore.dev.pub` (signed entry timestamp, inclusion
proof to the checkpoint root, checkpoint signature). `SHA256SUMS.sigstore.json`, once published, is checked against
`SHA256SUMS` itself. `python3 ci/check.py --self-test` also proves that removing a bundle or changing a hash fails.
