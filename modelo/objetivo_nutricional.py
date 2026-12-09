class ObjetivoNutricional:
    TIPOS = ["Bajar de peso", "Mantener peso", "Subir de peso"]
    TOLERANCIA_PESO_KG = 1  # Para "Mantener peso"
    TOLERANCIA_CALORIAS = 0.10  # Para "Mantener peso": +-10 % de la meta

    def __init__(self, tipo_objetivo, meta_calorica_diaria, peso_deseado, fecha_inicio):
        self.tipo_objetivo = tipo_objetivo
        self.meta_calorica_diaria = meta_calorica_diaria
        self.peso_deseado = peso_deseado
        self.fecha_inicio = fecha_inicio  # datetime.date

    def esta_cumplido(self, peso_actual):
        if peso_actual is None:
            return False
        if self.tipo_objetivo == "Bajar de peso":
            return peso_actual <= self.peso_deseado
        if self.tipo_objetivo == "Subir de peso":
            return peso_actual >= self.peso_deseado
        return abs(peso_actual - self.peso_deseado) <= self.TOLERANCIA_PESO_KG

    def calorias_en_meta(self, calorias_dia):
        """Indica si las calorías de un día respetan la meta según el tipo de objetivo."""
        if self.tipo_objetivo == "Bajar de peso":
            return calorias_dia <= self.meta_calorica_diaria
        if self.tipo_objetivo == "Subir de peso":
            return calorias_dia >= self.meta_calorica_diaria
        return abs(calorias_dia - self.meta_calorica_diaria) <= self.meta_calorica_diaria * self.TOLERANCIA_CALORIAS
