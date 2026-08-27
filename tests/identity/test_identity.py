import pytest

from liftline.identity import IdentityGraph, IdentityTokenError, normalize_token


def test_normalize_rejects_raw_email_and_phone():
    with pytest.raises(IdentityTokenError):
        normalize_token("buyer@example.com")
    with pytest.raises(IdentityTokenError):
        normalize_token("+6591112222")
    token = normalize_token("SHA256:" + "ab" * 32)
    assert token == "sha256:" + "ab" * 32


def test_graph_merges_shared_token_transitively():
    g = IdentityGraph()
    t1 = "sha256:" + "11" * 32
    t2 = "sha256:" + "22" * 32
    a = g.observe(source="shopify", external_id="o1", tokens=[t1], geo="SG")
    b = g.observe(source="shopee", external_id="o2", tokens=[t1, t2], geo="SG")
    c = g.observe(source="lazada", external_id="o3", tokens=[t2], geo="SG")
    assert g._find(a) == g._find(b) == g._find(c)
    clusters = g.clusters()
    assert len(clusters) == 1
    assert len(clusters[0].members) == 3
    assert len(clusters[0].tokens) == 2
