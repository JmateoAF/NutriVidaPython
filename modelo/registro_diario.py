from functools import reduce

class RegistroDiario:
    def __init__(self, fecha):
        self.fecha = fecha
        self.detalles = [] #Lista del detalle consumo

    def agregar_detalle(self, detalle):
        self.detalles.append(detalle)

    def calcular_total_dia(self, detalles_del_dia):
        total = reduce(
            lambda acum, dlt: acum + dlt.calcular_subtotal_calorias(),
            self.detalles,
            0.0
        )
        return round(total, 2)