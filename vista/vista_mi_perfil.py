from PyQt6.QtCore import QDate

from modelo.objetivo_nutricional import ObjetivoNutricional
from modelo.persona import Persona
from src.guis.frm_mi_perfil import Ui_frmMiPerfil
from vista.vista_base import VistaBase


class VistaMiPerfil(VistaBase, Ui_frmMiPerfil):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.cmbSexo.addItems(Persona.SEXOS)
        self.cmbTipoObjetivo.addItems(ObjetivoNutricional.TIPOS)
        self.dtFechaInicio.setDate(QDate.currentDate())
        self.dtFechaRegistro.setDate(QDate.currentDate())
        self.dtFechaRegistro.setMaximumDate(QDate.currentDate())
        self.txtCedula.setReadOnly(True)

        self.configurar_tabla(
            self.tblSeguimientos,
            ["Fecha", "Peso (kg)", "IMC", "Clasificación", "Observaciones"],
            True
        )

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
            self.dtFechaInicio.setDate(
                QDate(objetivo.fecha_inicio.year, objetivo.fecha_inicio.month, objetivo.fecha_inicio.day)
            )
        else:
            self.cmbTipoObjetivo.setCurrentIndex(0)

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

    def capturar_seguimiento(self):
        return {
            "fecha": self.dtFechaRegistro.date().toPyDate(),
            "peso": self.dspnPesoRegistrado.value(),
            "observaciones": self.txaObservaciones.toPlainText().strip(),
        }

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
