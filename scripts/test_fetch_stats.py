import pytest

from fetch_stats import validate_card

GOOD_CARD = '<svg width="437"><text>Most Used Languages</text></svg>'
ERROR_CARD = (
    '\n    <svg width="576.5"><text class="text">Something went wrong!</text>'
    "<tspan>Downtime due to GitHub API rate limiting</tspan></svg>\n  "
)


def test_accepts_a_stats_card():
    assert validate_card(GOOD_CARD) == GOOD_CARD


def test_accepts_a_card_with_leading_whitespace():
    assert validate_card("\n  " + GOOD_CARD) == "\n  " + GOOD_CARD


def test_rejects_the_error_card_an_expired_token_produces():
    with pytest.raises(ValueError, match="pat-info"):
        validate_card(ERROR_CARD)


def test_rejects_a_response_that_is_not_svg():
    with pytest.raises(ValueError, match="Not an SVG"):
        validate_card("<!DOCTYPE html><html>Vercel error</html>")
