class ErrorValidacion(ValueError):
    """Error de validación de datos. Guarda el nombre del control (campo) que debe recibir el foco."""

    def __init__(self, mensaje, campo=None):
        super().__init__(mensaje)
        self.campo = campo
