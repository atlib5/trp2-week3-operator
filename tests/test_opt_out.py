import pytest

from operator_agent.policy import is_opt_out


@pytest.mark.parametrize("text", [
    "Please opt me out permanently.",
    "I want to opt out.",
    "Opt-out",
    "Take us off your list.",
    "No more emails please.",
    "Please don’t email me again.",
    "STOP",
])
def test_opt_out_is_detected(text):
    assert is_opt_out(text)


@pytest.mark.parametrize("text", [
    "Do you support air-gapped on-prem?",
    "Can our users opt out of telemetry?",
    "Ready to book a call and order Product A pilot for week-2.",
    "What happens if the build does not stop?",
])
def test_ordinary_mail_is_not_an_opt_out(text):
    assert not is_opt_out(text)
