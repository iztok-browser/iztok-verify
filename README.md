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
