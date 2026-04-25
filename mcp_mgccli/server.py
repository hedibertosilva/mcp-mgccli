from typing import Literal, Optional

from mcp.server.fastmcp import FastMCP

from .runner import REGION_DOCSTRING_HINT, build_args, resolve_region, run_mgc

mcp = FastMCP("mgc")

_REGION_HINT = REGION_DOCSTRING_HINT


def _call(
    product: str,
    resource: str,
    action: str,
    id: Optional[str] = None,
    region: Optional[str] = None,
    needs_region: bool = True,
    expand: Optional[list[str]] = None,
    name: Optional[str] = None,
) -> str:
    args, err = build_args(
        product, resource, action,
        id=id, region=region, needs_region=needs_region,
        expand=expand, name=name,
    )
    if err:
        return err
    try:
        return run_mgc(args)
    except RuntimeError as e:
        return f"Erro: {e}"


def _call_network(
    resource: str,
    action: str,
    id: Optional[str] = None,
    region: Optional[str] = None,
    parent_id: Optional[str] = None,
) -> str:
    """Handles network resources, including subnets and rules which are subresources."""
    try:
        if resource == "subnets":
            if action == "list":
                if not parent_id:
                    return "O parâmetro 'parent_id' (vpc-id) é obrigatório para listar subnets."
                effective_region, err = resolve_region(region)
                if err:
                    return err
                return run_mgc(["network", "vpcs", "subnets", "list",
                                 "--vpc-id", parent_id, "--region", effective_region])
            else:  # get
                if not id:
                    return "O parâmetro 'id' é obrigatório para action='get'."
                return run_mgc(["network", "subnets", "get", "--subnet-id", id])

        if resource == "rules":
            if action == "list":
                if not parent_id:
                    return "O parâmetro 'parent_id' (security-group-id) é obrigatório para listar rules."
                effective_region, err = resolve_region(region)
                if err:
                    return err
                return run_mgc(["network", "security-groups", "rules", "list",
                                 "--security-group-id", parent_id, "--region", effective_region])
            else:  # get
                if not id:
                    return "O parâmetro 'id' é obrigatório para action='get'."
                return run_mgc(["network", "rules", "get", "--rule-id", id])

        return _call("network", resource, action, id=id, region=region)
    except RuntimeError as e:
        return f"Erro: {e}"


@mcp.tool()
def block_storage(
    resource: Literal["volumes", "snapshots", "volume-types", "schedulers"],
    action: Literal["list", "get"],
    id: Optional[str] = None,
    region: Optional[str] = None,
    expand: Optional[list[str]] = None,
    name: Optional[str] = None,
) -> str:
    """
    Consulta recursos de Block Storage da Magalu Cloud (somente leitura).

    Recursos: volumes, snapshots, volume-types, schedulers.
    expand: detalhes adicionais, ex: ["volume_type", "attachment"].
    name: filtro por nome (apenas em list).

    {hint}
    """.format(hint=_REGION_HINT)
    return _call("block-storage", resource, action, id=id, region=region, expand=expand, name=name)


@mcp.tool()
def virtual_machine(
    resource: Literal["instances", "images", "machine-types", "snapshots"],
    action: Literal["list", "get"],
    id: Optional[str] = None,
    region: Optional[str] = None,
    expand: Optional[list[str]] = None,
) -> str:
    """
    Consulta recursos de Virtual Machine da Magalu Cloud (somente leitura).

    Recursos: instances, images, machine-types, snapshots.
    expand: detalhes adicionais para instances.

    {hint}
    """.format(hint=_REGION_HINT)
    return _call("virtual-machine", resource, action, id=id, region=region, expand=expand)


@mcp.tool()
def kubernetes(
    resource: Literal["cluster", "nodepool", "flavor", "version"],
    action: Literal["list", "get"],
    id: Optional[str] = None,
    region: Optional[str] = None,
) -> str:
    """
    Consulta recursos de Kubernetes da Magalu Cloud (somente leitura).

    Recursos: cluster, nodepool, flavor, version.

    {hint}
    """.format(hint=_REGION_HINT)
    return _call("kubernetes", resource, action, id=id, region=region)


@mcp.tool()
def dbaas(
    resource: Literal[
        "instances", "clusters", "replicas", "snapshots",
        "engines", "instance-types", "parameter-groups",
    ],
    action: Literal["list", "get"],
    id: Optional[str] = None,
    region: Optional[str] = None,
) -> str:
    """
    Consulta recursos de DBaaS da Magalu Cloud (somente leitura).

    Recursos: instances, clusters, replicas, snapshots, engines, instance-types, parameter-groups.

    {hint}
    """.format(hint=_REGION_HINT)
    return _call("dbaas", resource, action, id=id, region=region)


@mcp.tool()
def network(
    resource: Literal[
        "vpcs", "security-groups", "public-ips", "ports", "subnetpools",
        "subnets", "rules",
    ],
    action: Literal["list", "get"],
    id: Optional[str] = None,
    region: Optional[str] = None,
    parent_id: Optional[str] = None,
) -> str:
    """
    Consulta recursos de Network (VPC) da Magalu Cloud (somente leitura).

    Recursos: vpcs, security-groups, public-ips, ports, subnetpools, subnets, rules.

    subnets (list): requer parent_id=<vpc-id>. get usa apenas id=<subnet-id>.
    rules  (list): requer parent_id=<security-group-id>. get usa apenas id=<rule-id>.

    {hint}
    """.format(hint=_REGION_HINT)
    return _call_network(resource, action, id=id, region=region, parent_id=parent_id)


@mcp.tool()
def container_registry(
    resource: Literal["registries", "repositories", "images", "proxy-caches"],
    action: Literal["list", "get"],
    id: Optional[str] = None,
    region: Optional[str] = None,
) -> str:
    """
    Consulta recursos de Container Registry da Magalu Cloud (somente leitura).

    Recursos: registries, repositories, images, proxy-caches.

    {hint}
    """.format(hint=_REGION_HINT)
    return _call("container-registry", resource, action, id=id, region=region)


@mcp.tool()
def audit(
    resource: Literal["events", "event-types"],
    action: Literal["list", "get"],
    id: Optional[str] = None,
) -> str:
    """
    Consulta eventos de Audit da Magalu Cloud (somente leitura).

    Recursos: events, event-types.
    Audit é global — sem parâmetro de região.
    """
    return _call("audit", resource, action, id=id, needs_region=False)


def main() -> None:
    mcp.run()
