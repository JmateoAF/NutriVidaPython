from modelo.alimento import Alimento

class Bebida(Alimento):
    def __init__(self, codigo, nombre, calorias, proteinas, carbohidratos, grasas, mililitros, es_alcolica):
        super().__init__(codigo, nombre, calorias, proteinas, carbohidratos, grasas)
        self.mililitros = mililitros
        self.es_alcolica = es_alcolica

    def obtener_tipo(self):
        return f"Bebida"

    def obtener_cantidad(self):
        return f"{self.mililitros} ml"