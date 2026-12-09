from functools import reduce

class RegistroDiario:
    def __init__(self, fecha):
        self.fecha = fecha  # datetime.date
        self.detalles = []  # Lista de DetalleConsumo

    def agregar_detalle(self, detalle):
        self.detalles.append(detalle)

    def quitar_detalle(self, indice):
        if 0 <= indice < len(self.detalles):
            self.detalles.pop(indice)
            return True
        return False

    def calcular_total_dia(self):
        total = reduce(lambda acum, detalle: acum + detalle.calcular_subtotal_calorias(), self.detalles, 0.0)
        return round(total, 2)
