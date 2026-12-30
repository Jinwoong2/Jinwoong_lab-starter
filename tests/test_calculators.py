from typing import cast

import pytest

from harbor_portal.calculators import calc_restore_storage_gb, calc_termination_penalty


def test_restore_storage_dev_07() -> None:
    # DEV-07: 43GB -> 2 * 43 = 86 -> 10GB 올림 = 90GB
    assert calc_restore_storage_gb(43) == 90


@pytest.mark.parametrize(
    ("used_gb", "expected_gb"),
    [(73, 150), (45, 90), (120.5, 250), (12.1, 30)],
)
def test_restore_storage_rounds_up_to_next_10_gb(
    used_gb: float, expected_gb: int
) -> None:
    assert calc_restore_storage_gb(used_gb) == expected_gb


def test_restore_storage_exact_multiple() -> None:
    assert calc_restore_storage_gb(50) == 100
    assert calc_restore_storage_gb(0) == 0


def test_restore_storage_negative_raises() -> None:
    with pytest.raises(ValueError):
        calc_restore_storage_gb(-1)


def test_termination_penalty_dev_08() -> None:
    # DEV-08: 누적 할인 60만 + 잔여 기본요금 200만 * 20% = 100만 (항목명: 변경 요금)
    res = calc_termination_penalty(600_000, 2_000_000)
    assert res["penalty_krw"] == 1_000_000
    assert res["billing_item"] == "변경 요금"
    assert res["citation"] == "HS-POL-002 Rev.1.8 제2조"


def test_termination_penalty_zero_amounts() -> None:
    assert calc_termination_penalty(0, 0)["penalty_krw"] == 0


def test_termination_penalty_rounds_fractional_won_up() -> None:
    assert calc_termination_penalty(0, 1)["penalty_krw"] == 1


def test_termination_penalty_compares_verified_price_basis_scenarios() -> None:
    regular_price = calc_termination_penalty(1_680_000, 12_000_000)
    discounted_price = calc_termination_penalty(1_680_000, 8_640_000)

    assert regular_price["penalty_krw"] == 4_080_000
    assert discounted_price["penalty_krw"] == 3_408_000


@pytest.mark.parametrize(
    ("total_discount_krw", "remaining_base_fee_krw"),
    [(-1, 0), (0, -1)],
)
def test_termination_penalty_rejects_negative_amounts(
    total_discount_krw: int, remaining_base_fee_krw: int
) -> None:
    with pytest.raises(ValueError):
        calc_termination_penalty(total_discount_krw, remaining_base_fee_krw)


@pytest.mark.parametrize("missing_position", [0, 1])
@pytest.mark.parametrize("empty", [None, ""])
def test_termination_penalty_rejects_empty_inputs(
    missing_position: int, empty: object
) -> None:
    amounts: list[int] = [0, 0]
    amounts[missing_position] = cast(int, empty)
    with pytest.raises(ValueError):
        calc_termination_penalty(amounts[0], amounts[1])
