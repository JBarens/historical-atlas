'''

1. Use FastAPI's TestClient (no running server, no curl).
2. At least 8 tests. Together they must cover:
   - a happy path that checks the response SHAPE (keys case, house, top, skipped), not just the status code
   - n boundaries: 1 and 50 accepted, 0 and 51 rejected
   - house: case-insensitive accepted, invalid rejected
   - unknown case -> 404
   - missing corpus file -> 503, WITHOUT deleting or renaming the real corpus file
   - /health
3. At least one test must use a small corpus YOU create in the test (pytest's tmp_path),
   so you know the exact expected counts. Do not depend on counts in the real corpus.
4. Each test checks one behaviour and has a name that says what it checks.
5. Tests must not depend on each other or on the order they run in.
'''


from fastapi.testclient import TestClient
from practicum2.ex03.app import app
import practicum2.ex03.app as module_practicum
import pytest

client = TestClient(app)

def test_shape():
    response = client.get("/speakers")
    expected_keys = {"case", "house", "top", "skipped"}
    assert response.status_code == 200
    assert set(response.json().keys()) == expected_keys

@pytest.mark.parametrize("n", [0, -3, 51, 100])
def test_n_boundary_invalid(n):
    response = client.get(f"/speakers?n={n}")
    assert response.status_code == 422


@pytest.mark.parametrize("n", [1, 2, 49, 50])
def test_n_boundary_valid(n):
    response = client.get(f"/speakers?n={n}")
    assert response.status_code == 200

def test_house_case_true():
   response = client.get("/speakers?house=lOrDs")
   assert response.status_code == 200

def test_house_case_false():
   response = client.get("/speakers?house=RandomString")
   assert response.status_code == 422

def test_case():
   response = client.get("/speakers?case=Hawaii")
   assert response.status_code == 404

def test_corpus(monkeypatch):
   monkeypatch.setattr(module_practicum, 'path', "path/to/random/file.txt")
   response = client.get("/speakers")
   assert response.status_code == 503

def test_health():
   response = client.get("/health")
   assert response.status_code == 200

def test_corpus_sample(monkeypatch, tmp_path):
   test = '''
    {"speaker": "A", "house": "commons", "cases": ["mosul"]}
    {"speaker": "A", "house": "lords", "cases": ["mosul"]}
    {"speaker": "B", "house": "commons", "cases": ["mosul", "vilna"]}
    {"speaker": "C", "house": "commons", "cases": ["vilna"]}
   '''
   with open(tmp_path/"corpus.jsonl", "w", encoding="utf-8") as f:
       f.write(test)
   monkeypatch.setattr(module_practicum, "path", tmp_path/"corpus.jsonl")
   response = client.get("/speakers?case=mosul")
   assert response.json()['top'] == [{"speaker": "A", "count": 2}, {"speaker": "B", "count": 1}]
   response = client.get("/speakers?case=mosul&house=lords")
   assert response.json()['top'] == [{"speaker": "A", "count": 1}]
