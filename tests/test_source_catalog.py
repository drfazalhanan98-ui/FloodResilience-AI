import json
from pathlib import Path


def test_source_catalog_has_unique_candidate_portals():
    path = Path(__file__).parents[1] / "knowledge_base" / "source_catalog.json"
    payload = json.loads(path.read_text(encoding="utf-8"))

    assert payload["schema_version"] == "1.0"
    sources = payload["sources"]
    source_ids = [source["source_id"] for source in sources]

    assert sources
    assert len(source_ids) == len(set(source_ids))


def test_candidate_portals_are_not_retrieval_eligible():
    path = Path(__file__).parents[1] / "knowledge_base" / "source_catalog.json"
    payload = json.loads(path.read_text(encoding="utf-8"))

    for source in payload["sources"]:
        assert source["collection_status"] == "not_collected"
        assert source["review_status"] == "candidate_portal"
        assert source["retrieval_eligible"] is False
        assert source["portal_url"].startswith("https://")
