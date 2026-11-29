"""Read results from the exact batch envelope already checked by UC8."""

import json

import httpx

from contracts import strict_json


class BatchProtocolError(Exception):
    """Provider metadata or a response cannot be associated with the known batch."""


class AnthropicBatches:
    def __init__(self, client):
        self.client = client
        self.metadata = client.messages.batches
        self.source = str(client.base_url)

    def create(self, requests):
        return self.metadata.create(requests=requests)

    def retrieve(self, batch_id):
        return self.metadata.retrieve(batch_id)

    def results(self, batch, batch_id):
        if batch.id != batch_id or batch.processing_status != "ended":
            raise BatchProtocolError("results metadata is not for the known finished batch")
        results_url = getattr(batch, "results_url", None)
        if not isinstance(results_url, str) or not results_url:
            raise BatchProtocolError("finished batch has no results URL")
        expected = self.client.base_url.join(f"v1/messages/batches/{batch_id}/results")
        try:
            supplied = httpx.URL(results_url)
        except (TypeError, httpx.InvalidURL) as exc:
            raise BatchProtocolError("finished batch has an invalid results URL") from exc
        if expected.scheme != "https" or supplied != expected:
            raise BatchProtocolError("results URL does not identify the known batch on the configured provider")

        # An explicit SDK GET uses these checked metadata. The higher-level
        # batches.results() performs a separate, internally unchecked refresh.
        response = self.client.get(
            str(expected), cast_to=httpx.Response, stream=True,
            options={"headers": {"Accept": "application/binary"}},
        )
        try:
            if response.status_code != 200 or response.url != expected:
                raise BatchProtocolError("result response did not come from the verified batch endpoint")
            yield from decode_jsonl(response.iter_bytes())
        finally:
            response.close()


def decode_jsonl(chunks):
    pending = bytearray()
    for chunk in chunks:
        lines = chunk.split(b"\n")
        for line in lines[:-1]:
            pending.extend(line)
            yield decode_row(pending)
            pending.clear()
        pending.extend(lines[-1])
    if pending:
        yield decode_row(pending)


def decode_row(raw):
    try:
        return strict_json(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        raise
    except ValueError as exc:
        raise BatchProtocolError("result stream row has ambiguous or invalid JSON values") from exc
