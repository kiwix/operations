#!/usr/bin/env python

""" Set affinity on all-in-one templates

Updates templates in all-in-one to set the nodeSelector affinity on deployments
and sets expected volumeName (PV name) in PVCs.

This assumes existing matching PV
"""

import re
import sys
from pathlib import Path

RE_PVC_NAME = re.compile(r"^  name: (?P<name>[a-zA-Z0-9\-\_]+)$")
RE_DEPLOY_SPEC = re.compile(
    r"^(?P<spaces>\s+)spec:$"  # not the deploy spec but the template one
)
NODE_SELECTOR = 'k8s.kiwix.org/role: "services"'


def get_name_from_pvc(fpath: Path) -> str:
    for line in fpath.read_text().splitlines():
        if m := RE_PVC_NAME.match(line):
            return m.group("name")
    raise ValueError(f"name not found in {fpath.name}")


def add_volname_to_pvc(fpath: Path) -> tuple[str, str]:
    pvcname, pvname = "", ""
    lines = fpath.read_text().splitlines()
    for lineno, line in enumerate(lines):
        if m := RE_PVC_NAME.match(line):
            pvcname = m.group("name")

    if not pvcname:
        raise ValueError(f"PVC name not found in {fpath.name}")

    pvname = f"srv-services-{pvcname}-local-pv"
    pvline = f"  volumeName: {pvname}"

    while not lines[-1].strip():
        lines.pop()

    if lines[-1] == "{{- end }}":
        lines.insert(-1, pvline)  # just before end stanza
    else:
        lines.append(pvline)

    fpath.write_text("\n".join(lines))

    return pvcname, pvname


def add_nodeselector_to_deploy(fpath: Path):
    lines = fpath.read_text().splitlines()
    for lineno, line in enumerate(lines):
        if m := RE_DEPLOY_SPEC.match(line):
            indent = f"{m.group('spaces')}  "
            lines.insert(lineno + 1, f"{indent}nodeSelector:")
            lines.insert(lineno + 2, f"{indent}  {NODE_SELECTOR}")
            break
    fpath.write_text("\n".join(lines))


def main(templates_path: Path | None = None) -> int:
    if not templates_path:
        templates_path = Path.cwd().joinpath(
            "all-in-one/nextcloud-aio-helm-chart/templates"
        )
    assert templates_path.is_dir()

    for file in templates_path.glob("*-persistentvolumeclaim.yaml"):
        pvcname, pvname = add_volname_to_pvc(file)
        print(f"{pvcname} –> {pvname} ({file.name})")

    for file in templates_path.glob("*-deployment.yaml"):
        add_nodeselector_to_deploy(file)
        print(f"{file.name}")

    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else None))
