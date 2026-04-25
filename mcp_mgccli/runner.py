import json
import os
import shutil
import subprocess
from typing import Optional

VALID_REGIONS = {"br-se1", "br-ne1"}

REGION_DOCSTRING_HINT = (
    'Região: "nordeste"/"norte"/"ne"/"ne1"/"NE1" → "br-ne1", '
    '"sudeste"/"sul"/"se"/"se1"/"SE1" → "br-se1", '
    "Se não especificado e MGC_REGION não está definido, "
    "pergunte ao usuário qual região deseja usar."
)

_REGION_MISSING = (
    "Region obrigatória. Opções: br-ne1 (nordeste) | br-se1 (sudeste). "
    "Qual deseja usar?"
)

# Flag name used by `mgc <product> <resource> get` to receive the resource ID.
# Resources absent from this map do not support get-by-id.
_ID_FLAG: dict[tuple[str, str], str] = {
    ("block-storage", "volumes"): "--id",
    ("block-storage", "snapshots"): "--id",
    ("block-storage", "schedulers"): "--id",
    ("virtual-machine", "instances"): "--id",
    ("virtual-machine", "snapshots"): "--id",
    ("kubernetes", "cluster"): "--cluster-id",
    ("network", "vpcs"): "--id",
    ("network", "subnets"): "--subnet-id",
    ("network", "security-groups"): "--security-group-id",
    ("network", "public-ips"): "--public-ip-id",
    ("network", "ports"): "--port-id",
    ("network", "nat-gateways"): "--id",
    ("network", "subnetpools"): "--subnetpool-id",
    ("dbaas", "instances"): "--instance-id",
    ("dbaas", "clusters"): "--cluster-id",
    ("dbaas", "replicas"): "--replica-id",
    ("dbaas", "engines"): "--engine-id",
    ("dbaas", "instance-types"): "--instance-type-id",
    ("dbaas", "parameter-groups"): "--parameter-group-id",
    ("container-registry", "registries"): "--registry-id",
    ("container-registry", "proxy-caches"): "--proxy-cache-id",
}

# Resources where get requires multiple IDs — not supported via this tool.
_MULTI_ID_RESOURCES: set[tuple[str, str]] = {
    ("kubernetes", "nodepool"),
    ("container-registry", "repositories"),
    ("container-registry", "images"),
}


def run_mgc(args: list[str]) -> str:
    api_key = os.environ.get("MGC_API_KEY")
    if not api_key:
        raise RuntimeError("MGC_API_KEY environment variable not set")

    if not shutil.which("mgc"):
        raise RuntimeError("mgc binary not found in PATH")

    timeout = int(os.environ.get("MGC_TIMEOUT", "30"))
    cmd = ["mgc"] + args + ["--output", "json", "--raw", "--api-key", api_key]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"mgc command timed out after {timeout}s")

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"mgc exited with code {result.returncode}")

    try:
        json.loads(result.stdout)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"mgc returned invalid JSON: {e}\nOutput: {result.stdout[:200]}")

    return result.stdout


def resolve_region(region: Optional[str]) -> tuple[Optional[str], Optional[str]]:
    """Returns (effective_region, error_message). One is always None."""
    effective = region or os.environ.get("MGC_REGION")
    if effective is None:
        return None, _REGION_MISSING
    if effective not in VALID_REGIONS:
        return None, f"Região inválida: '{effective}'. Opções válidas: br-ne1 | br-se1"
    return effective, None


def build_args(
    product: str,
    resource: str,
    action: str,
    id: Optional[str] = None,
    region: Optional[str] = None,
    needs_region: bool = True,
    expand: Optional[list[str]] = None,
    name: Optional[str] = None,
) -> tuple[Optional[list[str]], Optional[str]]:
    """Returns (args, error_message). One is always None."""
    if action == "get":
        if (product, resource) in _MULTI_ID_RESOURCES:
            return None, (
                f"get para '{resource}' requer múltiplos IDs e não é suportado por este tool. "
                "Use action='list' para listar os recursos."
            )
        if not id:
            return None, "O parâmetro 'id' é obrigatório para action='get'."

    args = [product, resource, action]

    if action == "get" and id:
        id_flag = _ID_FLAG.get((product, resource), "--id")
        args += [id_flag, id]

    if needs_region:
        effective_region, err = resolve_region(region)
        if err:
            return None, err
        args += ["--region", effective_region]

    if expand:
        for item in expand:
            args += ["--expand", item]

    if name:
        args += ["--name", name]

    return args, None
