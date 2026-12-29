import httpx
import pytest
from tenacity import wait_none

from f1.connectors import openf1_api
from f1.connectors.openf1_api import MAX_ATTEMPTS, OpenF1Client
from f1.exceptions import IngestionError


@pytest.fixture(autouse=True)
def no_retry_wait(monkeypatch):
    monkeypatch.setattr(OpenF1Client._request.retry, "wait", wait_none())


def make_client(handler, interval_seconds=0):
    return OpenF1Client(
        base_url="https://api.test/v1",
        timeout_seconds=1,
        interval_seconds=interval_seconds,
        transport=httpx.MockTransport(handler),
    )


def test_fetch_sends_filters_and_returns_records():
    def handler(request):
        assert request.url.path == "/v1/laps"
        assert dict(request.url.params) == {"session_key": "100"}
        return httpx.Response(200, json=[{"lap_number": 1}])

    with make_client(handler) as client:
        assert client.fetch("/laps", {"session_key": 100}) == [{"lap_number": 1}]


def test_fetch_treats_no_results_404_as_empty():
    response = httpx.Response(404, json={"detail": "No results found."})

    with make_client(lambda _: response) as client:
        assert client.fetch("/pit", {"session_key": 100}) == []


@pytest.mark.parametrize("transient", [429, 500, 503])
def test_fetch_recovers_from_transient_status(transient):
    responses = iter([httpx.Response(transient), httpx.Response(200, json=[])])

    with make_client(lambda _: next(responses)) as client:
        assert client.fetch("/laps", {}) == []


@pytest.mark.parametrize(
    ("response", "expected_calls"),
    [
        pytest.param(httpx.Response(404, json={"detail": "Not Found"}), 1, id="outro-404"),
        pytest.param(httpx.Response(404, text="<html>"), 1, id="404-sem-json"),
        pytest.param(httpx.Response(400), 1, id="400"),
        pytest.param(httpx.Response(429), MAX_ATTEMPTS, id="429"),
        pytest.param(httpx.Response(503), MAX_ATTEMPTS, id="503"),
        pytest.param(httpx.Response(200, text="<html>"), 1, id="json-invalido"),
        pytest.param(httpx.Response(200, json={"a": 1}), 1, id="formato-inesperado"),
    ],
)
def test_fetch_retries_only_transient_errors(response, expected_calls):
    calls = []

    def handler(request):
        calls.append(request)
        return response

    with make_client(handler) as client, pytest.raises(IngestionError, match="/laps"):
        client.fetch("/laps", {})

    assert len(calls) == expected_calls


@pytest.mark.parametrize("error", [httpx.ReadTimeout, httpx.ConnectError])
def test_fetch_retries_transport_errors(error):
    calls = []

    def handler(request):
        calls.append(request)
        raise error("falha simulada", request=request)

    with make_client(handler) as client, pytest.raises(IngestionError):
        client.fetch("/laps", {})

    assert len(calls) == MAX_ATTEMPTS


def test_fetch_respects_minimum_interval(monkeypatch):
    clock = {"now": 100.0}
    sleeps = []

    def sleep(seconds):
        sleeps.append(seconds)
        clock["now"] += seconds

    monkeypatch.setattr(openf1_api.time, "monotonic", lambda: clock["now"])
    monkeypatch.setattr(openf1_api.time, "sleep", sleep)

    with make_client(lambda _: httpx.Response(200, json=[]), interval_seconds=2) as client:
        client.fetch("/laps", {})
        clock["now"] += 0.5
        client.fetch("/laps", {})
        clock["now"] += 5
        client.fetch("/laps", {})

    assert sleeps == [pytest.approx(1.5)]
