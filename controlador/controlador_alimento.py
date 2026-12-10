from controlador.controlador_base import ControladorBase
from modelo.bebida import Bebida
from modelo.comida_solida import ComidaSolida
from modelo.errores import ErrorValidacion

class ControladorAlimento(ControladorBase):
    def __init__(self, modelo, vista):
        super().__init__(modelo, vista)

        self.vista.btnGuardar.clicked.connect(self.guardar)
        self.vista.btnModificar.clicked.connect(self.modificar)
        self.vista.btnEliminar.clicked.connect(self.eliminar)
        self.vista.btnLimpiar.clicked.connect(self.limpiar)
        self.vista.btnBuscar.clicked.connect(self.cargar_tabla)
        self.vista.txtBuscar.returnPressed.connect(self.cargar_tabla)
        self.vista.tblAlimentos.itemSelectionChanged.connect(self.cargar_seleccion)

        self.cargar_tabla()

    @staticmethod
    def _validar(datos):
        codigo = datos["codigo"]
        if not codigo:
            raise ErrorValidacion("Debe ingresar el código.", "txtCodigo")
        if not codigo.isalnum():
            raise ErrorValidacion("El código solo puede tener letras y números.", "txtCodigo")
        if not datos["nombre"]:
            raise ErrorValidacion("Debe ingresar el nombre.", "txtNombre")
        if not datos["tipo"]:
            raise ErrorValidacion("Debe seleccionar el tipo de alimento.", "cmbTipo")
        if datos["cantidad"] <= 0:
            raise ErrorValidacion("La cantidad debe ser mayor que cero.", "dspnCantidad")

    # ---------------------------------------------------------------- operaciones del diagrama
    def registrar_alimento(self, datos):
        try:
            self._validar(datos)
            argumentos = (datos["codigo"], datos["nombre"], datos["calorias"], datos["proteinas"], datos["carbohidratos"], datos["grasas"])
            if datos["tipo"] == "Bebida":
                alimento = Bebida(
                    datos["codigo"], datos["nombre"], datos["calorias"],
                    datos["proteinas"], datos["carbohidratos"], datos["grasas"],
                    datos["cantidad"], datos["es_alcoholica"]
                )
            else:
                alimento = ComidaSolida(
                    datos["codigo"], datos["nombre"], datos["calorias"],
                    datos["proteinas"], datos["carbohidratos"], datos["grasas"],
                    datos["cantidad"]
                )
            if not self.modelo.agregar_alimento(alimento):
                raise ErrorValidacion("Ya existe un alimento con ese código.", "txtCodigo")
        except ErrorValidacion as error:
            return self.vista.advertir(str(error), error.campo)
        return self.guardar_datos()

    def modificar_alimento(self, datos):
        try:
            self._validar(datos)
        except ErrorValidacion as error:
            return self.vista.advertir(str(error), error.campo)
        if not self.modelo.modificar_alimento(datos["codigo"], datos["nombre"], datos["calorias"], datos["proteinas"],
                                              datos["carbohidratos"], datos["grasas"], datos["cantidad"], datos["es_alcoholica"]):
            return self.vista.advertir("No existe un alimento con ese código.")
        return self.guardar_datos()

    def eliminar_alimento(self, codigo):
        if self.modelo.alimento_en_uso(codigo):
            return self.vista.advertir("No se puede eliminar: el alimento ya fue usado en registros de consumo.")
        if not self.modelo.eliminar_alimento(codigo):
            return self.vista.advertir("No existe un alimento con ese código.")
        return self.guardar_datos()

    # ---------------------------------------------------------------- eventos
    def guardar(self):
        if self.registrar_alimento(self.vista.capturar_datos()):
            self.vista.informar("Registro exitoso", "La información fue guardada correctamente.")
            self.limpiar()

    def modificar(self):
        codigo = self.vista.codigo_seleccionado()
        if codigo is None:
            self.vista.advertir("Debe seleccionar un alimento de la tabla.")
            return
        datos = self.vista.capturar_datos()
        datos["codigo"] = codigo
        if self.modificar_alimento(datos):
            self.vista.informar("Registro exitoso", "La información fue guardada correctamente.")
            self.limpiar()

    def eliminar(self):
        codigo = self.vista.codigo_seleccionado()
        alimento = self.modelo.buscar_alimento(codigo) if codigo else None
        if alimento is None:
            self.vista.advertir("Debe seleccionar un alimento de la tabla.")
            return
        if not self.vista.preguntar("Confirmar eliminación", f"¿Desea eliminar el alimento {alimento.nombre}?"):
            return
        if self.eliminar_alimento(codigo):
            self.vista.informar("Registro eliminado", "El alimento fue eliminado correctamente.")
            self.limpiar()

    def limpiar(self):
        self.vista.limpiar()
        self.cargar_tabla()

    def cargar_tabla(self):
        texto = self.vista.txtBuscar.text().strip().lower()
        coincidencias = filter(lambda alimento: texto in alimento.codigo.lower() or texto in alimento.nombre.lower(),
                               self.modelo.listar_alimentos())
        self.vista.cargar_tabla(list(coincidencias))

    def cargar_seleccion(self):
        codigo = self.vista.codigo_seleccionado()
        alimento = self.modelo.buscar_alimento(codigo) if codigo else None
        if alimento is None:
            return
        self.vista.mostrar_alimento(alimento)
        self.vista.modo_edicion(True)
