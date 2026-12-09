#!/usr/bin/env python3
"""Read-only verification of already-published XAUUSD monthly Release assets."""
from __future__ import annotations
import hashlib, json, os, subprocess, tarfile, tempfile
from pathlib import Path

REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "saeid751/xauusd-research-backtest")
RELEASES = [
 {"month":"2026-03","tag":"xauusd-data-2026-03-2026-03-01-2026-04-01-v1","asset":"xauusd-2026-03.tar.gz","bytes":1076388,"sha256":"67a41210bfa4958271d92850329c3d697ca4cf546ad9549cf007dc56e46697b6","members":{"bc499555376aa84cd6974e5edd58e2f3633905c6d33ac2818fcf6d42ef09821b","cd282df28af3d3402ad609b3a2886310dfa4a5b2fcf11549c37a6555a24330bc"},"disposition":"raw archive; QC report is separately recorded"},
 {"month":"2026-04","tag":"xauusd-data-2026-04-2026-04-01-2026-05-01-v1","asset":"xauusd-2026-04.tar.gz","bytes":978162,"sha256":"a554b55230c1cdfd572c12f36ffd49ed7a42bba1978e51a1e08d71262474a4c8","members":{"d825baf176d5d1fe547e076a1c07e093031d15bc953a63d979c19eca66f710b9","a216519074c2fcd6cb3663ec1adea8031ca2482e8b75f980dcf29065b90795e9"},"disposition":"QC_PASSED"},
 {"month":"2026-05 raw","tag":"xauusd-data-2026-05-2026-05-01-2026-06-01-v2","asset":"xauusd-2026-05-v2.tar.gz","bytes":971130,"sha256":"43650497443b95df6a7693c12d14080684a03210b3799e614420c332e019db1c","members":{"3e99864f7578d25c94ca2b25ea02baf9d1610c135b15e56827a2153434ec492a","692a98a00652feaaa1b76114d56b7ab8b411bdca33890f1106465fd10d5a61f2"},"disposition":"immutable raw; review-required status is intentional"},
 {"month":"2026-05 research v2","tag":"xauusd-research-session-2026-05-v2","asset":"xauusd-2026-05-session-research-v2.tar.gz","bytes":914716,"sha256":"89657dc20fdc7a5ec0aa99bb0eaba128a64f3feb2002ac26fbe3d4715b754b38","members":{"a99158ef09ce2d402a95158b684379982b326380100ed346053ecb0f9db4d81b","15fc67c15686545cbd4d1abba4260d75edb4f8a9a8b4bd4d23eea789a72991a9"},"disposition":"QC_PASSED; supersedes May research v1"},
]

def run(*args):
    return subprocess.run(args, check=True, text=True, capture_output=True).stdout

def digest(data):
    return hashlib.sha256(data).hexdigest()

def audit_tar(path, expected):
    hashes, names, manifests, member_info = set(), [], [], []
    with tarfile.open(path, "r:gz") as tar:
        for member in tar.getmembers():
            if not member.isfile() or member.name.startswith("/") or ".." in Path(member.name).parts:
                raise RuntimeError("unsafe/non-file tar member: " + member.name)
            if member.name in names:
                raise RuntimeError("duplicate tar member: " + member.name)
            names.append(member.name)
            stream = tar.extractfile(member)
            if stream is None:
                raise RuntimeError("unreadable tar member: " + member.name)
            payload = stream.read()
            member_hash = digest(payload)
            hashes.add(member_hash)
            member_info.append({"name": member.name, "bytes": len(payload), "sha256": member_hash})
            if Path(member.name).name == "manifest.json":
                manifests.append(json.loads(payload.decode("utf-8")))
    missing = expected - hashes
    if missing:
        raise RuntimeError("CSV payload hashes missing: " + repr(sorted(missing))
                           + "; actual_members=" + json.dumps(member_info, ensure_ascii=False)
                           + "; manifests=" + json.dumps(manifests, ensure_ascii=False))
    if not manifests:
        raise RuntimeError("manifest.json missing")
    return {"members": member_info, "manifest_count": len(manifests), "expected_csv_hashes_found": sorted(expected)}

def audit_release(spec, dest):
    release = json.loads(run("gh","api",f"repos/{REPOSITORY}/releases/tags/{spec['tag']}"))
    if release.get("draft") or release.get("prerelease"):
        raise RuntimeError(spec["tag"] + ": release is draft/prerelease")
    assets = [a for a in release.get("assets",[]) if a.get("name")==spec["asset"]]
    if len(assets)!=1:
        raise RuntimeError(spec["tag"] + ": expected exactly one named asset")
    asset = assets[0]
    if asset.get("size") != spec["bytes"]:
        raise RuntimeError(spec["tag"] + ": GitHub asset size mismatch")
    api_digest = asset.get("digest")
    if api_digest and api_digest != "sha256:" + spec["sha256"]:
        raise RuntimeError(spec["tag"] + ": GitHub API digest mismatch: " + str(api_digest))
    dest.mkdir(parents=True, exist_ok=True)
    run("gh","release","download",spec["tag"],"--repo",REPOSITORY,"--pattern",spec["asset"],"--dir",str(dest))
    path = dest/spec["asset"]
    payload = path.read_bytes()
    actual = digest(payload)
    if len(payload)!=spec["bytes"] or actual!=spec["sha256"]:
        raise RuntimeError(spec["tag"] + ": downloaded asset bytes/SHA mismatch")
    return {"month":spec["month"],"tag":spec["tag"],"asset":spec["asset"],"bytes":len(payload),"sha256":actual,"disposition":spec["disposition"],"status":"PASS","archive":audit_tar(path,spec["members"])}

def main():
    results=[]
    with tempfile.TemporaryDirectory(prefix="xauusd-release-audit-") as tmp:
        for i,spec in enumerate(RELEASES):
            results.append(audit_release(spec,Path(tmp)/str(i)))
    report={"repository":REPOSITORY,"audit":"published March-May 2026 Release assets","release_count":len(results),"status":"PASS","results":results}
    print(json.dumps(report,indent=2,ensure_ascii=False))
    summary=os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary,"a",encoding="utf-8") as f:
            f.write("# XAUUSD March-May 2026 Release audit\n\n")
            f.write("| Release | Asset | Bytes | SHA-256 | Result |\n|---|---|---:|---|---|\n")
            for x in results:
                f.write("| "+x["tag"]+" | "+x["asset"]+" | "+str(x["bytes"])+" | "+x["sha256"]+" | "+x["status"]+" |\n")
            f.write("\nMay raw remains review-required; May research v2 is the eligible dataset.\n")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
