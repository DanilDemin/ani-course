"""Common test suite for all Bowling Game implementations."""
import pytest

from bowling import BowlingGame


def play(rolls):
    game = BowlingGame()
    for pins in rolls:
        game.roll(pins)
    return game


@pytest.mark.parametrize(("rolls", "expected"), [
    ([0]*20, 0), ([1]*20, 20), ([3, 5]*10, 80),
    ([5, 5, 3, 0]+[0]*16, 16),
    ([10, 3, 4]+[0]*16, 24),
    ([10, 10, 3, 4]+[0]*14, 47),
    ([10]*12, 300), ([5, 5]*10+[5], 150),
    ([0]*18+[8, 2, 10], 20),
    ([0]*18+[10, 4, 6], 20),
    ([0]*18+[10, 10, 8], 28),
    ([0]*18+[10, 0, 0], 10),
    ([0]*16+[10, 10, 10, 10], 60),
    ([0]*18+[9, 0], 9),
], ids=["zero","ones","open","spare","strike","double","perfect","all-spare",
        "final-spare","final-strike","bonus-reset","bonus-zero","late-strikes",
        "final-open"])
def test_score(rolls, expected):
    assert play(rolls).score() == expected


@pytest.mark.parametrize("pins", [-1, 11, "3", 3.5, True, None, False])
def test_bad_pins(pins):
    with pytest.raises((ValueError,TypeError)):
        BowlingGame().roll(pins)


@pytest.mark.parametrize(("rolls", "pins"), [
    ([8],3), ([0]*18+[8],3), ([0]*18+[10,7],4),
    ([0]*20,0), ([0]*18+[8,2,7],1), ([10]*12,0),
])
def test_rejected_roll(rolls, pins):
    with pytest.raises((ValueError, TypeError)):
        play(rolls).roll(pins)


@pytest.mark.parametrize("rolls", [[], [0]*19, [0]*18+[8,2], [0]*18+[10,7]])
def test_score_before_completion(rolls):
    with pytest.raises(ValueError):
        play(rolls).score()

