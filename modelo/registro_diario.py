class RegistroDiario:
    def __init__(self, fecha):
        self.fecha = fecha
        self.detalles = [] #Lista del detalle consumo

    def agregar_detalle(self, detalle): self.detalles.append(detalle)

    def calcular_total_dia(self, detalles_del_dia):
        return round(sum(dtl.calcular_subtotal_calorias for dtl in self.detalles), 2)