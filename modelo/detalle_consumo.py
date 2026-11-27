class DetalleConsumo:
    #Este constructor recibe el tipo de comida, la cantidad y alimento consumido
    #tipo_comida = desayuno, almuezo, merienda, snack
    def __init__(self, tipo_comida, cantidad_porciones, alimento_consumido):
        self.tipo_comida = tipo_comida
        self.cantidad_porciones = cantidad_porciones
        self.alimento_consumido = alimento_consumido

    def calcular_subtotal_calorias(self):
        return round(self.cantidad_porciones * self.alimento_consumido.calorias, 2)