"""The carbon of what the grid lost: catalogued, derived, checked and placed."""

from __future__ import annotations

import copy

import pytest


def _model(losses_value: float | None) -> dict:
    from saggio.estimate.context import DeploymentContext
    from saggio.estimate.energy import loss_carbon_from_energy
    from saggio.model.quantity import Quantity

    context = DeploymentContext.build(country="FR")
    ratio = context.grid_losses()
    grid = context.grid_intensity()
    energy = Quantity(value=2.0, unit="kWh", status="estimated", notes="Stated for the test.")
    losses = loss_carbon_from_energy(energy, ratio, grid).with_derivation(
        "scenarios[0].costs.energy",
        "assumptions.grid_loss_ratio",
        "assumptions.grid_carbon_intensity",
    )
    row = losses.to_mapping()
    row["value"] = losses_value if losses_value is not None else row["value"]
    return {
        "schema_version": "2.0",
        "date_updated": "2026-12-20",
        "unit_of_work": {"name": "one inference", "status": "estimated"},
        "deployment": {"provider": "on-prem", "country": "FR"},
        "assumptions": {
            "grid_loss_ratio": ratio.to_mapping(),
            "grid_carbon_intensity": grid.to_mapping(),
        },
        "scenarios": [
            {
                "name": "default",
                "costs": {"energy": energy.to_mapping(), "carbon_grid_losses": row},
            }
        ],
    }


def test_every_catalogued_country_carries_a_loss_rate_with_its_year() -> None:
    from saggio.catalog import Catalog

    for key, row in Catalog.bundled("grid").rows("countries").items():
        rate = row.get("losses_percent_of_output")
        assert rate is not None, key
        assert 0 <= rate < 50, key
        assert row.get("losses_source_url", "").startswith("https://data.worldbank.org/"), key
        assert isinstance(row.get("losses_data_year"), int), key


def test_the_ratio_is_the_rate_divided_by_what_reached_the_meter() -> None:
    from saggio.catalog import Catalog
    from saggio.estimate.context import DeploymentContext

    rate = Catalog.bundled("grid").rows("countries")["FR"]["losses_percent_of_output"] / 100
    ratio = DeploymentContext.build(country="FR").grid_losses()
    assert ratio.value == pytest.approx(rate / (1 - rate))
    assert ratio.status == "estimated"


def test_the_validator_recomputes_the_figure_from_its_three_inputs() -> None:
    from saggio.model.validate import validate

    right = _model(None)
    assert validate(right).ok
    value = right["scenarios"][0]["costs"]["carbon_grid_losses"]["value"]
    # 2 kWh x 0.0686 x 41.2 gCO2e/kWh, a few grams for a few percent of loss.
    assert value == pytest.approx(2.0 * 0.0686 * 41.2, rel=1e-3)
    wrong = copy.deepcopy(right)
    wrong["scenarios"][0]["costs"]["carbon_grid_losses"]["value"] = value * 10
    assert not validate(wrong).ok


def test_the_losses_land_in_scope_3_category_3_on_owned_hardware() -> None:
    from saggio.estimate.ghg import placement

    owned = placement("carbon_grid_losses", "on-prem")
    assert (owned.scope, owned.category) == ("3", 3)
    # On a vendor's machine the organisation bought compute, not electricity.
    assert placement("carbon_grid_losses", "aws").category == 1
