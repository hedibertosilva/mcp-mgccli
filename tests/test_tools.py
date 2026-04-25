"""Smoke tests: verify each tool passes correct args to run_mgc."""
from unittest.mock import patch

import pytest

MOCK_JSON = '{"results": []}'


def _mock_run(monkeypatch, region_env="br-se1"):
    if region_env:
        monkeypatch.setenv("MGC_REGION", region_env)
    else:
        monkeypatch.delenv("MGC_REGION", raising=False)
    monkeypatch.setenv("MGC_API_KEY", "test-key")


# --- block_storage ---

def test_block_storage_list(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import block_storage
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        block_storage(resource="volumes", action="list")
    args = mock.call_args[0][0]
    assert args[:3] == ["block-storage", "volumes", "list"]
    assert "--region" in args


def test_block_storage_get(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import block_storage
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        block_storage(resource="volumes", action="get", id="vol-123")
    args = mock.call_args[0][0]
    assert "--id" in args and "vol-123" in args


def test_block_storage_get_no_id(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import block_storage
    result = block_storage(resource="volumes", action="get")
    assert "id" in result.lower()


def test_block_storage_missing_region(monkeypatch):
    _mock_run(monkeypatch, region_env=None)
    from mcp_mgccli.server import block_storage
    result = block_storage(resource="volumes", action="list")
    assert "br-ne1" in result or "br-se1" in result


# --- virtual_machine ---

def test_virtual_machine_list(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import virtual_machine
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        virtual_machine(resource="instances", action="list")
    args = mock.call_args[0][0]
    assert args[:3] == ["virtual-machine", "instances", "list"]


def test_virtual_machine_get(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import virtual_machine
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        virtual_machine(resource="instances", action="get", id="vm-456")
    args = mock.call_args[0][0]
    assert "--id" in args and "vm-456" in args


# --- kubernetes ---

def test_kubernetes_list(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import kubernetes
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        kubernetes(resource="cluster", action="list")
    args = mock.call_args[0][0]
    assert args[:3] == ["kubernetes", "cluster", "list"]


def test_kubernetes_cluster_get(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import kubernetes
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        kubernetes(resource="cluster", action="get", id="abc-123")
    args = mock.call_args[0][0]
    assert "--cluster-id" in args and "abc-123" in args


def test_kubernetes_nodepool_get_unsupported(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import kubernetes
    result = kubernetes(resource="nodepool", action="get", id="np-123")
    assert "múltiplos IDs" in result or "list" in result.lower()


# --- dbaas ---

def test_dbaas_list(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import dbaas
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        dbaas(resource="instances", action="list")
    args = mock.call_args[0][0]
    assert args[:3] == ["dbaas", "instances", "list"]


def test_dbaas_instance_get(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import dbaas
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        dbaas(resource="instances", action="get", id="inst-001")
    args = mock.call_args[0][0]
    assert "--instance-id" in args and "inst-001" in args


# --- network ---

def test_network_list(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import network
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        network(resource="vpcs", action="list")
    args = mock.call_args[0][0]
    assert args[:3] == ["network", "vpcs", "list"]


def test_network_security_group_get(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import network
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        network(resource="security-groups", action="get", id="sg-abc")
    args = mock.call_args[0][0]
    assert "--security-group-id" in args and "sg-abc" in args


def test_network_subnet_get(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import network
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        network(resource="subnets", action="get", id="sn-xyz")
    args = mock.call_args[0][0]
    assert "--subnet-id" in args and "sn-xyz" in args


# --- container_registry ---

def test_container_registry_list(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import container_registry
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        container_registry(resource="registries", action="list")
    args = mock.call_args[0][0]
    assert args[:3] == ["container-registry", "registries", "list"]


def test_container_registry_get(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import container_registry
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        container_registry(resource="registries", action="get", id="reg-001")
    args = mock.call_args[0][0]
    assert "--registry-id" in args and "reg-001" in args


def test_container_registry_images_get_unsupported(monkeypatch):
    _mock_run(monkeypatch)
    from mcp_mgccli.server import container_registry
    result = container_registry(resource="images", action="get", id="img-001")
    assert "múltiplos IDs" in result or "list" in result.lower()


# --- audit (sem região) ---

def test_audit_list_no_region(monkeypatch):
    _mock_run(monkeypatch, region_env=None)
    from mcp_mgccli.server import audit
    with patch("mcp_mgccli.server.run_mgc", return_value=MOCK_JSON) as mock:
        audit(resource="events", action="list")
    args = mock.call_args[0][0]
    assert args[:3] == ["audit", "events", "list"]
    assert "--region" not in args
