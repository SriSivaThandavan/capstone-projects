from datetime import timedelta

import pytest

from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


@pytest.fixture
def repository():
    return InMemoryDeviceRepository()


@pytest.fixture
def service(repository):
    return DeviceService(repository)


@pytest.fixture
def device():
    return DeviceCreate(
        device_id="RTR-101",
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
    )


def test_registration_and_duplicate(service, device):
    assert service.register(device).status == "online"
    assert service.get(device.device_id).name == "Branch Router"
    assert len(service.list()) == 1
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(device)


def test_missing_device(service):
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")
    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing", "offline")


def test_initial_offline_does_not_create_alert(service, device):
    device.status = "offline"
    service.register(device)
    service.update_status(device.device_id, "offline")
    assert service.list_alerts() == []


def test_offline_transition_and_repeated_updates(service, device):
    service.register(device)
    assert service.update_status(device.device_id, "offline").status == "offline"
    service.update_status(device.device_id, "offline")
    alerts = service.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == device.device_id
    assert alerts[0].timestamp.utcoffset() == timedelta(0)
    service.update_status(device.device_id, "online")
    service.update_status(device.device_id, "offline")
    assert len(service.list_alerts()) == 2


def test_repository_returns_independent_copies(service, device):
    registered = service.register(device)
    registered.name = "Changed"
    listed = service.list()
    listed[0].status = "offline"
    assert service.get(device.device_id).name == "Branch Router"
    assert service.get(device.device_id).status == "online"
    service.update_status(device.device_id, "offline")
    alerts = service.list_alerts()
    alerts[0].message = "Changed"
    assert service.list_alerts()[0].message != "Changed"
