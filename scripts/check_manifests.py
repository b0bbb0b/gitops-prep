import sys, pathlib, yaml


def problems(doc):
    out = []
    if doc.get("kind") != "Deployment":
        return out
    name = doc["metadata"]["name"]
    for c in doc["spec"]["template"]["spec"]["containers"]:
        image = c["image"]
        if ":" not in image.split("/")[-1] or image.endswith(":latest"):
            out.append(f"{name}/{c['name']}: image '{image}' needs a pinned tag")
        if "limits" not in c.get("resources", {}):
            out.append(f"{name}/{c['name']}: missing resource limits")
        if "readinessProbe" not in c:
            out.append(f"{name}/{c['name']}: missing readinessProbe")
    return out


def main(root):
    bad = []
    for path in pathlib.Path(root).rglob("*.yaml"):
        for doc in yaml.safe_load_all(path.read_text()):
            if doc:
                bad += [f"{path}: {p}" for p in problems(doc)]
    print("\n".join(bad) or "OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
