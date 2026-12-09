from modelo.alimento import Alimento

class ComidaSolida(Alimento):
    def __init__(self, codigo, nombre, calorias, proteinas, carbohidratos, grasas, gramos):
        super().__init__(codigo, nombre, calorias, proteinas, carbohidratos, grasas)
        self.gramos = gramos

    def obtener_tipo(self):
        return "Comida sólida"

    def obtener_cantidad(self):
        return f"{self.gramos:g} g"

    def obtener_valor_cantidad(self):
        return self.gramos

    def establecer_cantidad(self, valor):
        self.gramos = valor
