from typing import Dict, List, Optional, Protocol

from app.models import AlertResponse, DeviceResponse, DeviceStatus


class DeviceRepository(Protocol):
    def add_device(self, device: DeviceResponse) -> DeviceResponse: ...
    def list_devices(self) -> List[DeviceResponse]: ...
    def get_device(self, device_id: str) -> Optional[DeviceResponse]: ...
    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse: ...
    def save_alert(self, alert: AlertResponse) -> None: ...
    def list_alerts(self) -> List[AlertResponse]: ...


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self._devices: Dict[str, DeviceResponse] = {}
        self._alerts: List[AlertResponse] = []

    def add_device(self, device: DeviceResponse) -> DeviceResponse:
        self._devices[device.device_id] = device.model_copy(deep=True)
        return device.model_copy(deep=True)

    def list_devices(self) -> List[DeviceResponse]:
        return [device.model_copy(deep=True) for device in self._devices.values()]

    def get_device(self, device_id: str) -> Optional[DeviceResponse]:
        device = self._devices.get(device_id)
        return device.model_copy(deep=True) if device is not None else None

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        device = self._devices[device_id]
        updated = device.model_copy(update={"status": status}, deep=True)
        self._devices[device_id] = updated
        return updated.model_copy(deep=True)

    def save_alert(self, alert: AlertResponse) -> None:
        self._alerts.append(alert.model_copy(deep=True))

    def list_alerts(self) -> List[AlertResponse]:
        return [alert.model_copy(deep=True) for alert in self._alerts]
