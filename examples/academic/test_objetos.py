"""Aplicações orientadas a objetos com entregas e pagamentos fictícios."""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import pytest


class DeliveryError(Exception):
    """Erro de domínio nas entregas de amostras."""


class CapacityError(DeliveryError):
    """Nenhum veículo possui capacidade e disponibilidade."""


class VehicleTypeError(DeliveryError):
    """O tipo solicitado não é oferecido pela fábrica."""


class LogMixin:
    """Acumula eventos em instâncias concretas."""

    def log(self, message):
        self.events.append(message)


@dataclass
class Package:
    """Carga sintética com peso inteiro em kg."""

    weight: int


class Vehicle(ABC):
    """Contrato de veículo e limite de carga."""

    def __init__(self, capacity):
        self.capacity, self.events = capacity, []

    def can_carry(self, package):
        return 0 < package.weight <= self.capacity

    @abstractmethod
    def deliver(self, package): ...


class GroundVehicle(LogMixin, Vehicle):
    """Despacha uma carga pela superfície."""

    def deliver(self, package):
        if not self.can_carry(package):
            raise CapacityError("peso incompatível")
        self.log(package.weight)
        return type(self).__name__


class Truck(GroundVehicle):
    """Caminhão para as amostras maiores."""


class Motorcycle(GroundVehicle):
    """Moto com limite próprio definido pela fábrica."""


class Drone(GroundVehicle):
    """Drone com controle encapsulado de carga elétrica."""

    def __init__(self, capacity, battery):
        super().__init__(capacity)
        self.__battery = battery

    @property
    def battery(self):
        return self.__battery

    def recharge(self):
        self.__battery = 100

    def can_carry(self, package):
        return super().can_carry(package) and self.battery >= 20

    def deliver(self, package):
        result = super().deliver(package)
        self.__battery -= 10
        return result


class Selection(ABC):
    """Estratégia intercambiável de escolha da frota."""

    @abstractmethod
    def choose(self, eligible): ...


class FirstAvailable(Selection):
    """Usa a ordem original da frota."""

    def choose(self, eligible):
        return eligible[0]


class PreferDrone(Selection):
    """Usa primeiro drone apto e recorre à ordem da frota."""

    def choose(self, eligible):
        return next((v for v in eligible if isinstance(v, Drone)), eligible[0])


def dispatch(fleet, strategy, package):
    """Orquestra capacidade e preferência sem depender da fábrica."""
    eligible = [v for v in fleet if v.can_carry(package)]
    if not eligible:
        raise CapacityError("frota indisponível")
    return strategy.choose(eligible).deliver(package)


def vehicle(kind, capacity, **options):
    """Fábrica da atividade Delivery Pro."""
    types = {"caminhao": Truck, "drone": Drone, "moto": Motorcycle}
    try:
        cls = types[kind]
    except KeyError as error:
        raise VehicleTypeError("tipo desconhecido") from error
    return cls(capacity, **options)


def test_delivery_pro():
    truck, drone, moto = (
        vehicle("caminhao", 12),
        vehicle("drone", 5, battery=20),
        vehicle("moto", 10),
    )
    fleet = [moto, truck, drone]
    assert [v.capacity for v in fleet] == [10, 12, 5]
    with pytest.raises(TypeError, match="abstract"):
        Vehicle(3)
    assert hasattr(drone, "_Drone__battery") and not hasattr(drone, "__battery")
    assert dispatch(fleet, PreferDrone(), Package(3)) == "Drone"
    assert drone.battery == 10 and drone.events == [3]
    assert dispatch(fleet, PreferDrone(), Package(8)) == "Motorcycle"
    assert dispatch(fleet, PreferDrone(), Package(3)) == "Motorcycle"
    with pytest.raises(CapacityError, match="indisponível"):
        dispatch(fleet, PreferDrone(), Package(13))
    with pytest.raises(VehicleTypeError, match="desconhecido"):
        vehicle("não cadastrado", 2)
    with pytest.raises(DeliveryError, match="peso"):
        truck.deliver(Package(13))
    drone.recharge()
    assert drone.battery == 100
    assert dispatch(fleet, FirstAvailable(), Package(3)) == "Motorcycle"
    assert dispatch(fleet, PreferDrone(), Package(3)) == "Drone"
    assert moto.events == [8, 3, 3]
    assert dispatch(fleet, FirstAvailable(), Package(12)) == "Truck"


class Payment(ABC):
    """Contrato sintético uniforme de pagamento."""

    @abstractmethod
    def pay(self, amount): ...


class Pix(Payment):
    def pay(self, amount):
        return "pix", amount


class Card(Payment):
    def pay(self, amount):
        return "cartão", amount


class Coin(Payment):
    def pay(self, amount):
        return "moeda", amount


class Transfer(Payment):
    def pay(self, amount):
        return "transferência", amount


def test_contrato_de_pagamento():
    outputs = [method.pay(7) for method in (Pix(), Card(), Coin(), Transfer())]
    assert outputs == [("pix", 7), ("cartão", 7), ("moeda", 7), ("transferência", 7)]
    with pytest.raises(TypeError, match="abstract"):
        Payment()


class Subject:
    """Notifica observadores de um preço sintético."""

    def __init__(self):
        self.callbacks = []

    def subscribe(self, callback):
        self.callbacks.append(callback)

    def remove(self, callback):
        self.callbacks.remove(callback)

    def notify(self, event):
        for observer in tuple(self.callbacks):
            observer(event)


def test_observer():
    source, validated, audited = Subject(), [], []
    source.subscribe(validated.append)
    source.subscribe(audited.append)
    source.notify("P1")
    source.remove(audited.append)
    source.notify("P2")
    assert validated == ["P1", "P2"] and audited == ["P1"]
