from modelo.alimento import Alimento

class Bebida(Alimento):
    def __init__(self, codigo, nombre, calorias, proteinas, carbohidratos, grasas, mililitros, es_alcoholica):
        super().__init__(codigo, nombre, calorias, proteinas, carbohidratos, grasas)
        self.mililitros = mililitros
        self.es_alcoholica = es_alcoholica

    def obtener_tipo(self):
        return "Bebida"

    def obtener_cantidad(self):
        return f"{self.mililitros:g} ml"

    def obtener_valor_cantidad(self):
        return self.mililitros

    def establecer_cantidad(self, valor):
        self.mililitros = valor
