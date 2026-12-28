"""
Estimation: from a machine, a place, and a runtime to a cost.

Module summary
--------------
Everything here turns facts into numbers, and every number it produces says how
it was arrived at. :mod:`machine` asks the operating system what hardware this
is; :mod:`context` resolves where the code runs and what that place charges and
emits; :mod:`energy` applies the Green Algorithms chain from power and time to
energy, carbon, water, and money; :mod:`equivalences` restates a carbon figure
in tree-months, car kilometers, and reference flights so a reader can feel its
size; :mod:`scaling` measures how the cost grows with the size of the job;
:mod:`embodied` amortizes the carbon of building the hardware onto one unit of
work and assembles the SCI score; :mod:`ghg` says which line of a corporate
greenhouse-gas inventory each of those costs belongs on, and when nothing in the
model settles it;
:mod:`extrapolate` projects a measured slice to a whole run, and one
machine's run to another's.

Usage example
-------------
>>> from saggio.estimate import DeploymentContext, energy_from_runtime
>>> from saggio.model import Quantity
>>> context = DeploymentContext.build(country="FR")
>>> runtime = Quantity(value=3600.0, unit="s", status="measured")
>>> power = Quantity(value=100.0, unit="W", status="estimated")
>>> round(energy_from_runtime(runtime, power, context.pue()).value, 4)
0.15

Author
------
Warith Harchaoui
"""

from __future__ import annotations

from .context import (
    CATALOG_CURRENCY,
    COUNTRY_ENVIRONMENT_VARIABLE,
    DEFAULT_PROVIDER,
    DeploymentContext,
    country_from_timezone,
    local_timezone_name,
)
from .embodied import SCI_SOURCE, embodied_carbon, software_carbon_intensity
from .energy import (
    GREEN_ALGORITHMS_SOURCE,
    MEMORY_POWER_W_PER_GB,
    carbon_from_energy,
    energy_from_runtime,
    facility_energy,
    generation_water_from_energy,
    it_energy_from_runtime,
    loss_carbon_from_energy,
    money_from_energy,
    node_power,
    total_money,
    water_from_energy,
)
from .equivalences import (
    CAR_GCO2_PER_KM,
    FLIGHT_GCO2,
    TREE_MONTH_GCO2,
    car_km,
    equivalences,
    flight_fraction,
    tree_months,
)
from .extrapolate import (
    DEFAULT_PRECISION,
    THROUGHPUT_PRECISIONS,
    Projection,
    project_to_completion,
    project_to_machine,
    project_to_processor,
)
from .ghg import (
    GHG_PROTOCOL_CORPORATE,
    GHG_PROTOCOL_SCOPE2,
    GHG_PROTOCOL_SCOPE3,
    OPERATED_BY_SELF,
    OPERATED_BY_VENDOR,
    Placement,
    location_based,
    market_based,
    market_based_missing,
    market_based_present,
    market_based_sources,
    placed_model,
    placement,
    placements,
)
from .machine import MachineProfile, detect_machine
from .scaling import (
    DEFAULT_MINIMUM_R_SQUARED,
    MINIMUM_OBSERVATIONS,
    MINIMUM_SIZE_RATIO,
    Observation,
    ScalingFit,
    fit_power_law,
)

__all__ = [
    "CAR_GCO2_PER_KM",
    "CATALOG_CURRENCY",
    "COUNTRY_ENVIRONMENT_VARIABLE",
    "DEFAULT_PRECISION",
    "MINIMUM_SIZE_RATIO",
    "MINIMUM_OBSERVATIONS",
    "DEFAULT_MINIMUM_R_SQUARED",
    "DEFAULT_PROVIDER",
    "FLIGHT_GCO2",
    "GHG_PROTOCOL_CORPORATE",
    "GHG_PROTOCOL_SCOPE2",
    "GHG_PROTOCOL_SCOPE3",
    "GREEN_ALGORITHMS_SOURCE",
    "location_based",
    "market_based",
    "market_based_missing",
    "market_based_present",
    "market_based_sources",
    "OPERATED_BY_SELF",
    "OPERATED_BY_VENDOR",
    "SCI_SOURCE",
    "MEMORY_POWER_W_PER_GB",
    "THROUGHPUT_PRECISIONS",
    "TREE_MONTH_GCO2",
    "DeploymentContext",
    "MachineProfile",
    "Observation",
    "Placement",
    "Projection",
    "ScalingFit",
    "car_km",
    "carbon_from_energy",
    "country_from_timezone",
    "detect_machine",
    "embodied_carbon",
    "energy_from_runtime",
    "equivalences",
    "flight_fraction",
    "facility_energy",
    "fit_power_law",
    "it_energy_from_runtime",
    "loss_carbon_from_energy",
    "local_timezone_name",
    "money_from_energy",
    "placed_model",
    "placement",
    "placements",
    "node_power",
    "project_to_completion",
    "project_to_machine",
    "project_to_processor",
    "software_carbon_intensity",
    "total_money",
    "tree_months",
    "generation_water_from_energy",
    "water_from_energy",
]
