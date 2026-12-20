import pytest
from liquidctl.driver.asetek import Hydro690Lc, Legacy690Lc, Modern690Lc
from liquidctl.driver.asus_ryujin import AsusRyujin
from liquidctl.driver.commander_core import CommanderCore
from liquidctl.driver.commander_pro import CommanderPro
from liquidctl.driver.coolit import Coolit
from liquidctl.driver.hydro_platinum import HydroPlatinum
from liquidctl.driver.kraken2 import Kraken2
from liquidctl.driver.smart_device import SmartDevice, SmartDevice2

from liquidctl_server.service.driver_quirks import (
    H1V2,
    Aquacomputer,
    ControlHub,
    HydroPro,
    needs_pump_kick,
    speed_channels,
)


def _fake(driver_cls, **attrs):
    instance = driver_cls.__new__(driver_cls)
    for name, value in attrs.items():
        setattr(instance, name, value)
    return instance


def test_commander_pro_uses_fan_names():
    device = _fake(CommanderPro, _fan_names=["fan1", "fan2", "fan3"])
    assert speed_channels(device) == ["fan1", "fan2", "fan3"]


def test_commander_core_pump_gated_on_has_pump():
    assert speed_channels(_fake(CommanderCore, _has_pump=True)) == ["pump"]
    assert speed_channels(_fake(CommanderCore, _has_pump=False)) == []


def test_unknown_device_has_no_speed_channels():
    assert speed_channels(object()) == []


def test_smart_device2_uses_speed_channels_keys():
    device = _fake(
        SmartDevice2, _speed_channels={"fan1": (0, False), "fan2": (1, False)}
    )
    assert speed_channels(device) == ["fan1", "fan2"]


def test_hydro_platinum_uses_fan_names():
    device = _fake(HydroPlatinum, _fan_names=["fan1", "fan2"])
    assert speed_channels(device) == ["fan1", "fan2"]


def test_hydro_platinum_empty_fan_names():
    device = _fake(HydroPlatinum, _fan_names=[])
    assert speed_channels(device) == []


@pytest.mark.skipif(HydroPro is None, reason="HydroPro not in this liquidctl version")
def test_hydro_pro_uses_fan_count():
    device = _fake(HydroPro, _fan_count=3)
    assert speed_channels(device) == ["fan1", "fan2", "fan3"]


def test_smart_device_uses_speed_channels_keys():
    device = _fake(SmartDevice, _speed_channels={"fan1": (0, False)})
    assert speed_channels(device) == ["fan1"]


def test_smart_device2_missing_attr_returns_empty():
    assert speed_channels(_fake(SmartDevice2)) == []


@pytest.mark.skipif(
    Aquacomputer is None, reason="Aquacomputer not in this liquidctl version"
)
def test_aquacomputer_uses_fan_ctrl_keys():
    device = _fake(
        Aquacomputer, _device_info={"fan_ctrl": {"fan1": None, "fan2": None}}
    )
    assert speed_channels(device) == ["fan1", "fan2"]


@pytest.mark.skipif(
    ControlHub is None, reason="ControlHub not in this liquidctl version"
)
def test_control_hub_uses_speed_channels_keys():
    device = _fake(ControlHub, _speed_channels={"fan1": (0, False), "fan2": (1, False)})
    assert speed_channels(device) == ["fan1", "fan2"]


@pytest.mark.skipif(H1V2 is None, reason="H1V2 not in this liquidctl version")
def test_h1v2_uses_speed_channels_keys():
    device = _fake(H1V2, _speed_channels={"fan1": (0, False)})
    assert speed_channels(device) == ["fan1"]


def test_kraken2_exposes_fan_and_pump_when_cooling_supported():
    assert speed_channels(_fake(Kraken2, supports_cooling=True)) == ["fan", "pump"]


def test_kraken_m22_has_no_speed_channels():
    assert speed_channels(_fake(Kraken2, supports_cooling=False)) == []


@pytest.mark.parametrize("driver_cls", [Modern690Lc, Legacy690Lc, Hydro690Lc])
def test_asetek_690lc_exposes_fan_and_pump(driver_cls):
    assert speed_channels(_fake(driver_cls)) == ["fan", "pump"]


def test_coolit_uses_fan_names():
    device = _fake(Coolit, _fan_names=["fan1", "fan2"])
    assert speed_channels(device) == ["fan1", "fan2"]


def test_only_ryujin3_needs_pump_kick():
    assert needs_pump_kick(_fake(AsusRyujin, _duty_channel=1))
    assert not needs_pump_kick(_fake(AsusRyujin, _duty_channel=0))
    assert not needs_pump_kick(object())
