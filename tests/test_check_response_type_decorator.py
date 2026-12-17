"""Tests for unexpected ENTSO-E response types."""

from unittest.mock import patch

from httpx import Response

from entsoe.query.decorators import check_response_type
from entsoe.query.query_api import fetch_responses


def test_unexpected_response_type_returns_none_and_logs_error():
    response = Response(200, headers={"Content-Type": "application/json"})

    @check_response_type
    def json_response():
        return response

    with patch("entsoe.query.decorators.logger") as mock_logger:
        result = json_response()

    assert result is None
    mock_logger.error.assert_called_once_with(
        "Unexpected response type: application/json"
    )


def test_fetch_responses_treats_unexpected_response_as_empty():
    with patch("entsoe.query.query_api.query_core", return_value=None):
        assert fetch_responses({}) == []
