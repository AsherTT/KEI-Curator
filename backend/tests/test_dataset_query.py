"""COCO selection and delivery over the real catalogue, PostgreSQL and CAS."""

import hashlib
import io
import json
import zipfile
from uuid import UUID

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from test_catalog import prepare
from test_releases import publish, registered_attempt

from kei.adapters.database import PublicationEvent

URL = "/api/v1/knowledge/datasets"
CONFIG = {
    "format": "coco",
    "coco_splits": {
        split: {"annotations": f"annotations/{split}.json", "images": f"images/{split}"}
        for split in ("train", "valid")
    },
}


def _sha(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def coco_sample(seed: int = 1) -> tuple[bytes, dict, dict[str, bytes]]:
    """One labelled image per split and one explicit negative in valid."""
    members = {}
    archive_members = {}
    splits = []
    for split_index, (name, declaration) in enumerate(CONFIG["coco_splits"].items()):
        labels = [
            {"id": 7 + split_index * 2, "name": "组件热斑"},
            {"id": 17 + split_index, "name": "异物遮挡"},
        ]
        if name == "train":
            labels.append({"id": 30, "name": "背板裂纹"})
        images = []
        boxes = [
            {
                "id": 1,
                "image_id": 5,
                "category_id": labels[0]["id"],
                "bbox": [4, 6, 12, 9],
            },
            {
                "id": 2,
                "image_id": 5,
                "category_id": labels[1]["id"],
                "bbox": [20, 16, 12.5, 10],
            },
        ]
        evidence_path = declaration["annotations"]
        for index, image_id in enumerate((5, 6) if name == "valid" else (5,)):
            is_jpeg = name == "train"
            filename = f"roof-{seed}-{name}-{image_id}." + ("jpg" if is_jpeg else "png")
            key = f"{declaration['images']}/{filename}"
            image = Image.new(
                "RGB", (64, 48), (35 + seed, 70 + index * 30, 145 + split_index * 20)
            )
            draw = ImageDraw.Draw(image)
            if name == "train":
                draw.rectangle((5, 5, 32, 38), fill=(200, 70, 53))
            else:
                draw.ellipse((23 + index * 4, 14, 54, 38), fill=(125, 150, 42 + seed))
            buffer = io.BytesIO()
            image.save(buffer, format="JPEG" if is_jpeg else "PNG")
            content = buffer.getvalue()
            members[key] = archive_members[key] = content
            images.append(
                {
                    "raw": {
                        "id": image_id,
                        "file_name": filename,
                        "width": 64,
                        "height": 48,
                    },
                    "path": key,
                    "source": {"path": evidence_path, "pointer": f"/images/{index}"},
                    "decoded": {
                        "width": 64,
                        "height": 48,
                        "byte_sha256": _sha(content),
                    },
                }
            )
        archive_members[evidence_path] = json.dumps(
            {
                "images": [item["raw"] for item in images],
                "categories": labels,
                "annotations": boxes,
            },
            ensure_ascii=False,
        ).encode()
        splits.append(
            {
                "name": name,
                "images": images,
                "categories": [{"raw": label} for label in labels],
                "annotations": [
                    {
                        "raw": box,
                        "source": {
                            "path": evidence_path,
                            "pointer": f"/annotations/{index}",
                        },
                    }
                    for index, box in enumerate(boxes)
                ],
            }
        )
    sink = io.BytesIO()
    with zipfile.ZipFile(sink, "w") as archive:
        for name, content in archive_members.items():
            archive.writestr(name, content)
    package = sink.getvalue()
    normalized = {
        "schema_version": "m3-detection-dataset-1",
        "format": "coco",
        "source": {"sha256": _sha(package), "bytes": len(package)},
        "splits": splits,
        "package_inventory": [
            {
                "path": name,
                "bytes": len(content),
                "sha256": _sha(content),
                "directory": False,
            }
            for name, content in archive_members.items()
        ],
    }
    return package, normalized, members


def _attempt(
    client: TestClient,
    database: Engine,
    asset: str,
    key: str,
    seed: int = 1,
    kind: str = "coco",
) -> tuple[dict, dict[str, bytes]]:
    package, normalized, members = coco_sample(seed)
    normalized["format"] = kind
    attempt = registered_attempt(
        client,
        database,
        asset=asset,
        key=key,
        annotation_package=package,
        annotation_dataset=normalized,
    )
    return attempt, members


def _query(client: TestClient, release_id: str, scope: dict) -> dict:
    response = client.post(f"{URL}/{release_id}/query", json=scope)
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    return response.json()


def test_coco_selection_retains_split_ids_annotations_and_member_bytes(
    client, database
):
    _, asset = prepare(client, kind="image")
    attempt, images = _attempt(client, database, asset, "dataset")
    assert client.get(URL).json() == []
    release_id = publish(client, attempt)["id"]
    dataset = client.get(URL).json()[0]
    assert dataset["id"] == release_id
    assert (
        dataset["license_name"] == "CC0-1.0"
        and dataset["quality"]["validation_status"] == "passed"
    )
    assert dataset["categories"] == ["异物遮挡", "组件热斑", "背板裂纹"]
    assert dataset["splits"]["train"][0] == {"id": 7, "name": "组件热斑"}
    assert dataset["splits"]["valid"][0] == {"id": 9, "name": "组件热斑"}
    result = _query(client, release_id, {"category": "组件热斑", "limit": 1})
    assert result["total"] == 2 and len(result["members"]) == 1
    first = result["members"][0]
    later = _query(
        client, release_id, {"category": "组件热斑", "offset": 1, "limit": 1}
    )
    assert later["result_sha256"] == result["result_sha256"]
    other = later["members"][0]
    assert first["image_id"] == other["image_id"] == 5 and first["id"] != other["id"]
    assert [box["category_id"] for box in other["annotations"]] == [9, 18]
    assert other["annotations"][1]["bbox"] == [20, 16, 12.5, 10]
    assert other["annotations"][1]["source"]["pointer"] == "/annotations/1"
    unfiltered = _query(client, release_id, {"split": "valid"})
    assert [len(member["annotations"]) for member in unfiltered["members"]] == [2, 0]
    assert (
        _query(client, release_id, {"category": "不存在", "split": "valid"})["members"]
        == []
    )
    combined = _query(client, release_id, {"category": "组件热斑", "split": "valid"})
    assert combined["total"] == 1 and combined["members"][0]["id"] == other["id"]
    for member, media in ((first, "image/jpeg"), (other, "image/png")):
        path = f"{URL}/{release_id}/members/{member['id']}"
        response = client.get(path, params={"download": "true"})
        assert response.status_code == 200
        assert response.content == images[member["path"]]
        assert response.headers["content-type"] == media
        assert (
            response.headers["x-content-sha256"]
            == member["content_sha256"]
            == _sha(response.content)
        )
        assert response.headers["content-disposition"].startswith("attachment;")
        assert "content-disposition" not in client.get(path).headers

    fixed = {"category": "组件热斑", "expected_sha256": result["result_sha256"]}
    url = f"{URL}/{release_id}/download"
    manifest = client.post(url, json=fixed)
    assert manifest.status_code == 200
    assert manifest.headers["x-content-sha256"] == _sha(manifest.content)
    assert manifest.json()["members"] == [first, other]
    assert client.post(url, json={**fixed, "split": "valid"}).status_code == 409
    assert client.post(url, json={"category": "组件热斑"}).status_code == 422
    assert client.post(url, json=fixed).content == manifest.content


def test_discovery_and_delivery_follow_exact_release_and_current_permission(
    client, database
):
    source, asset = prepare(client, kind="image")
    first, _ = _attempt(client, database, asset, "dataset-v1", seed=1)
    old = publish(client, first)["id"]
    pinned = _query(client, old, {"split": "valid"})
    fixed = {"split": "valid", "expected_sha256": pinned["result_sha256"]}
    old_url = f"{URL}/{old}/download"
    old_member = f"{URL}/{old}/members/{pinned['members'][0]['id']}"
    before = client.post(old_url, json=fixed)
    second, _ = _attempt(client, database, asset, "dataset-v2", seed=2)
    new = publish(client, second)["id"]
    assert [d["id"] for d in client.get(URL).json()] == [new]
    assert client.post(old_url, json=fixed).content == before.content
    assert client.get(old_member).status_code == 200
    assert client.get(old_member.replace(old, new)).status_code == 404
    unsupported, _ = _attempt(
        client, database, asset, "dataset-other-format", seed=3, kind="yolo"
    )
    wrong_format = publish(client, unsupported)["id"]
    assert [d["id"] for d in client.get(URL).json()] == [new]
    assert client.post(f"{URL}/{wrong_format}/query", json={}).status_code == 409
    assert (
        client.post(
            f"/api/v1/derived-releases/{new}/withdraw", json={"reason": "复验撤回新版"}
        ).status_code
        == 200
    )
    assert [d["id"] for d in client.get(URL).json()] == [old]
    assert client.post(f"{URL}/{new}/query", json={}).status_code == 409
    assert (
        client.patch(
            f"/api/v1/sources/{source}/approval", json={"approved_for_use": False}
        ).status_code
        == 200
    )
    assert client.get(URL).json() == []
    assert client.get(old_member).status_code == 409
    assert client.post(old_url, json=fixed).status_code == 409


def test_missing_damaged_or_withdrawn_input_stops_results_and_originals(
    client, database
):
    _, asset = prepare(client, kind="image")
    attempt, _ = _attempt(client, database, asset, "dataset")
    release = publish(client, attempt)
    release_id = release["id"]
    version = attempt["version"]
    result = _query(client, release_id, {})
    member = f"{URL}/{release_id}/members/{result['members'][0]['id']}"
    blobs = client.app.state.catalog.blobs
    for field in (version["content_sha256"], release["zip_sha256"]):
        path = blobs.path_for(field)
        content = path.read_bytes()
        try:
            path.write_bytes(bytes([content[0] ^ 1]) + content[1:])
            assert client.get(member).status_code == 409
            assert client.get(URL).json() == []
            path.unlink()
            assert client.post(f"{URL}/{release_id}/query", json={}).status_code == 409
        finally:
            path.write_bytes(content)
        assert client.get(member).status_code == 200
    # Older recorded original withdrawal is enforced even for ZIP inputs that are
    # normally quarantined at raw import and published only as a derivative.
    with Session(database) as session, session.begin():
        session.add(
            PublicationEvent(
                version_id=UUID(version["id"]),
                action="withdrawn",
                reason="旧原件撤回",
                license_name="CC0-1.0",
            )
        )
    assert client.get(URL).json() == []
    assert client.post(f"{URL}/{release_id}/query", json={}).status_code == 409
    assert client.get(member).status_code == 409
