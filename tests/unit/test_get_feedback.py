import json
import encore

def test_get_feedback_empty_is_resource(monkeypatch):
    def clone_http(*args, **kwargs):
        return 200, {"feedback": []}, {}
    monkeypatch.setattr(encore, "http", clone_http)

    result = json.loads(encore.get_feedback("both"))

    assert result["success"] is False
    assert result["error_category"] == "resource"

def test_get_feedback_success(monkeypatch):
    def clone_http(*args, **kwargs):
        return 200, {"feedback": [{
        "score": 1,
        "track_metadata": {"artist_name": "Pony Bradshaw", "track_name": "Sawtoothed Jericho"},
        "recording_mbid": "a0a1fbbb-e9bd-4d8d-bc6c-775d1395ae3a"}]}, {}
    monkeypatch.setattr(encore, "http", clone_http)

    result = json.loads(encore.get_feedback("both"))
    assert result["success"] is True
    item = result["data"]["Feedback"][0]
    assert item["score"] == "love" 
    assert item["artist"] == "Pony Bradshaw"
    assert item["track"] == "Sawtoothed Jericho"
    assert item["recording_mbid"] == "a0a1fbbb-e9bd-4d8d-bc6c-775d1395ae3a"
    assert result["error_category"] is None

def test_get_feedback_transient(monkeypatch):
    def clone_http(*args, **kwargs):
        return 503, "", {}
    monkeypatch.setattr(encore, "http", clone_http)

    result = json.loads(encore.get_feedback("both"))

    assert result["success"] is False
    assert result["error_category"] == "transient"

def test_get_feedback_input():
    result = json.loads(encore.get_feedback("loves"))

    assert result["success"] is False
    assert result["error_category"] == "input"

def test_get_feedback_params(monkeypatch):
    sent = {}
    def clone_http(*args, **kwargs):
        sent['params'] = kwargs['params']
        return 200, {"feedback": []}, {}
    monkeypatch.setattr(encore, "http", clone_http)

    encore.get_feedback("love")
    assert sent["params"]["score"] == 1
    encore.get_feedback("hate")
    assert sent["params"]["score"] == -1
    encore.get_feedback("both")
    assert 'score' not in sent["params"] and sent["params"]["metadata"] == "true"