"""Integration tests for workflow router endpoints."""

import pytest


def _valid_workflow_payload(name="Test Workflow"):
    return {
        "name": name,
        "description": "Integration test workflow",
        "nodes": [
            {"id": "s1", "type": "start", "position": {"x": 0, "y": 0}, "data": {}},
            {
                "id": "a1",
                "type": "click",
                "position": {"x": 200, "y": 0},
                "data": {"selector": "#btn"},
            },
            {"id": "e1", "type": "end", "position": {"x": 400, "y": 0}, "data": {}},
        ],
        "edges": [
            {"id": "e1", "source": "s1", "target": "a1"},
            {"id": "e2", "source": "a1", "target": "e1"},
        ],
    }


@pytest.mark.asyncio
class TestCreateWorkflow:
    async def test_create_workflow_success(self, authenticated_client, test_tenant):
        payload = _valid_workflow_payload()
        response = await authenticated_client.post("/workflows", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == payload["name"]
        assert len(data["nodes"]) == 3
        assert len(data["edges"]) == 2
        assert str(test_tenant["id"]) == data["tenant_id"]

    async def test_create_workflow_invalid_structure(self, authenticated_client):
        payload = {
            "name": "Bad",
            "nodes": [
                {"id": "a", "type": "start", "position": {}, "data": {}},
                {"id": "b", "type": "click", "position": {}, "data": {}},
            ],
            "edges": [
                {"id": "e1", "source": "a", "target": "b"},
                {"id": "e2", "source": "b", "target": "a"},
            ],
        }
        response = await authenticated_client.post("/workflows", json=payload)
        assert response.status_code == 422

    async def test_create_workflow_unauthenticated(self, async_client):
        response = await async_client.post("/workflows", json=_valid_workflow_payload())
        assert response.status_code in (401, 403)


@pytest.mark.asyncio
class TestListWorkflows:
    async def test_list_workflows_empty(self, authenticated_client):
        response = await authenticated_client.get("/workflows")
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0

    async def test_list_workflows_with_items(self, authenticated_client):
        payload = _valid_workflow_payload("Listed Workflow")
        await authenticated_client.post("/workflows", json=payload)
        response = await authenticated_client.get("/workflows")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert any(w["name"] == "Listed Workflow" for w in data["items"])


@pytest.mark.asyncio
class TestGetWorkflow:
    async def test_get_workflow_success(self, authenticated_client):
        payload = _valid_workflow_payload("Get Me")
        create_resp = await authenticated_client.post("/workflows", json=payload)
        assert create_resp.status_code == 201
        workflow_id = create_resp.json()["id"]

        response = await authenticated_client.get(f"/workflows/{workflow_id}")
        assert response.status_code == 200
        assert response.json()["name"] == "Get Me"

    async def test_get_workflow_not_found(self, authenticated_client):
        response = await authenticated_client.get(
            "/workflows/00000000-0000-0000-0000-000000000000"
        )
        assert response.status_code == 404


@pytest.mark.asyncio
class TestUpdateWorkflow:
    async def test_update_workflow_success(self, authenticated_client):
        payload = _valid_workflow_payload("Before")
        create_resp = await authenticated_client.post("/workflows", json=payload)
        assert create_resp.status_code == 201
        workflow_id = create_resp.json()["id"]

        response = await authenticated_client.patch(
            f"/workflows/{workflow_id}", json={"name": "After"}
        )
        assert response.status_code == 200
        assert response.json()["name"] == "After"

    async def test_update_workflow_not_found(self, authenticated_client):
        response = await authenticated_client.patch(
            "/workflows/00000000-0000-0000-0000-000000000000",
            json={"name": "After"},
        )
        assert response.status_code == 404


@pytest.mark.asyncio
class TestDeleteWorkflow:
    async def test_delete_workflow_success(self, authenticated_client):
        payload = _valid_workflow_payload("Delete Me")
        create_resp = await authenticated_client.post("/workflows", json=payload)
        assert create_resp.status_code == 201
        workflow_id = create_resp.json()["id"]

        response = await authenticated_client.delete(f"/workflows/{workflow_id}")
        assert response.status_code == 204

        get_resp = await authenticated_client.get(f"/workflows/{workflow_id}")
        assert get_resp.status_code == 404

    async def test_delete_workflow_not_found(self, authenticated_client):
        response = await authenticated_client.delete(
            "/workflows/00000000-0000-0000-0000-000000000000"
        )
        assert response.status_code == 404
