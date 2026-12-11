from PyQt6.QtCore import QDate

from modelo.objetivo_nutricional import ObjetivoNutricional
from modelo.persona import Persona
from src.guis.frm_persona import Ui_frmPersona
from vista.vista_base import VistaBase

class VistaPersona(VistaBase, Ui_frmPersona):
    """Panel de personas: datos base + objetivo (pestaña 1) y seguimiento (pestaña 2)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.cmbSexo.addItems(Persona.SEXOS)
        self.cmbTipoObjetivo.addItems(ObjetivoNutricional.TIPOS)
        self.dtFechaInicio.setDate(QDate.currentDate())
        self.dtFechaRegistro.setDate(QDate.currentDate())
        self.dtFechaRegistro.setMaximumDate(QDate.currentDate())  # No se registran evaluaciones futuras

        self.configurar_tabla(self.tblPersonas, ["Cédula", "Nombre", "Edad", "Estatura", "Sexo", "Objetivo", "Peso actual", "IMC", "Clasificación"], True)
        self.configurar_tabla(self.tblSeguimientos, ["Fecha", "Peso (kg)", "IMC", "Clasificación", "Observaciones"], True)

    # ---------------------------------------------------------------- datos base y objetivo
    def capturar_datos_base(self):
        return {
            "cedula": self.txtCedula.text().strip(),
            "nombre": self.txtNombre.text().strip(),
            "edad": self.spnEdad.value(),
            "estatura": self.dspnEstatura.value(),
            "sexo": self.cmbSexo.currentText() if self.cmbSexo.currentIndex() > 0 else "",
        }

    def capturar_objetivo(self):
        return {
            "tipo": self.cmbTipoObjetivo.currentText() if self.cmbTipoObjetivo.currentIndex() > 0 else "",
            "meta_calorica": self.dspnMetaCalorica.value(),
            "peso_deseado": self.dspnPesoDeseado.value(),
            "fecha_inicio": self.dtFechaInicio.date().toPyDate(),
        }

    def mostrar_persona(self, persona):
        self.txtCedula.setText(persona.cedula)
        self.txtNombre.setText(persona.nombre)
        self.spnEdad.setValue(persona.edad)
        self.dspnEstatura.setValue(persona.estatura)
        self.cmbSexo.setCurrentText(persona.sexo)
        objetivo = persona.objetivo
        if objetivo is not None:
            self.cmbTipoObjetivo.setCurrentText(objetivo.tipo_objetivo)
            self.dspnMetaCalorica.setValue(objetivo.meta_calorica_diaria)
            self.dspnPesoDeseado.setValue(objetivo.peso_deseado)
            self.dtFechaInicio.setDate(QDate(objetivo.fecha_inicio.year, objetivo.fecha_inicio.month, objetivo.fecha_inicio.day))

    def limpiar_datos_base(self):
        self.txtCedula.clear()
        self.txtNombre.clear()
        self.spnEdad.setValue(25)
        self.dspnEstatura.setValue(1.70)
        self.cmbSexo.setCurrentIndex(0)
        self.cmbTipoObjetivo.setCurrentIndex(0)
        self.dspnMetaCalorica.setValue(2000)
        self.dspnPesoDeseado.setValue(70)
        self.dtFechaInicio.setDate(QDate.currentDate())
        self.txtBuscar.clear()
        self.tblPersonas.clearSelection()
        self.modo_edicion(False)
        self.txtCedula.setFocus()

    def modo_edicion(self, editando):
        """Editando: la cédula no se puede cambiar y solo se permite modificar o eliminar."""
        self.txtCedula.setReadOnly(editando)
        self.btnGuardar.setEnabled(not editando)
        self.btnModificar.setEnabled(editando)
        self.btnEliminar.setEnabled(editando)

    def cedula_seleccionada(self):
        filas = self.tblPersonas.selectionModel().selectedRows()
        return self.tblPersonas.item(filas[0].row(), 0).text() if filas else None

    def cargar_tabla(self, personas):
        filas = []
        for p in personas:
            peso = p.obtener_ultimo_peso()
            imc = p.obtener_imc_actual()
            filas.append((
                p.cedula,
                p.nombre,
                p.edad,
                f"{p.estatura:.2f} m",
                p.sexo,
                p.objetivo.tipo_objetivo if p.objetivo else "-",
                f"{peso:.1f} kg" if peso is not None else "-",
                imc if imc is not None else "-",
                p.obtener_categoria_imc(),
            ))
        self.llenar_tabla(self.tblPersonas, filas)

    # ---------------------------------------------------------------- seguimiento
    def cargar_personas(self, personas, cedula_actual=None):
        elementos = []
        for p in personas:
            elementos.append((f"{p.cedula} - {p.nombre}", p.cedula))
        self.cmbPersonaSeguimiento.blockSignals(True)
        self.cargar_combo(self.cmbPersonaSeguimiento, elementos)
        indice = self.cmbPersonaSeguimiento.findData(cedula_actual) if cedula_actual else -1
        self.cmbPersonaSeguimiento.setCurrentIndex(max(indice, 0))
        self.cmbPersonaSeguimiento.blockSignals(False)

    def capturar_seguimiento(self):
        return {
            "fecha": self.dtFechaRegistro.date().toPyDate(),
            "peso": self.dspnPesoRegistrado.value(),
            "observaciones": self.txaObservaciones.toPlainText().strip(),
        }

    def cedula_seguimiento(self):
        return self.cmbPersonaSeguimiento.currentData()

    def limpiar_seguimiento(self):
        self.dtFechaRegistro.setDate(QDate.currentDate())
        self.txaObservaciones.clear()

    def mostrar_imc(self, texto):
        self.txtImcCalculado.setText(texto)

    def mostrar_estado_objetivo(self, texto):
        self.lblEstadoObjetivo.setText(texto)

    def cargar_historial(self, evaluaciones):
        filas = []
        for e in evaluaciones:
            filas.append((
                e.fecha_registro.strftime("%d/%m/%Y"),
                f"{e.peso_registrado:.2f}",
                e.imc_calculado,
                Persona.clasificar_imc(e.imc_calculado),
                e.observaciones,
            ))
        self.llenar_tabla(self.tblSeguimientos, filas)
