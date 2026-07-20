# widgets.py
import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGroupBox, QComboBox, QDialog, QListWidget
from PyQt5.QtCore import Qt, QSize, QPoint
from PyQt5.QtGui import QImage, QPainter, QPen, QColor, QKeyEvent

class AreaLienzo(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(290, 310)
        self.setStyleSheet("background-color: white; border: 2px solid #6366f1;")
        
        self.image = QImage(QSize(290, 310), QImage.Format_ARGB32)
        self.image.fill(Qt.transparent)
        
        self.imagen_referencia = QImage()
        ruta_body = "images/kori/body/body1.png"
        
        if os.path.exists(ruta_body):
            try:
                cargada = self.imagen_referencia.load(ruta_body)
                if cargada and not self.imagen_referencia.isNull():
                    self.imagen_referencia = self.imagen_referencia.scaled(
                        290, 310, Qt.IgnoreAspectRatio, Qt.SmoothTransformation
                    )
            except Exception as e:
                print(f"Error al cargar la referencia: {e}")
                self.imagen_referencia = QImage()

        self.dibujando = False
        self.ultimo_punto = QPoint()
        self.color_actual = Qt.black
        self.grosor_actual = 6
        self.modo_borrar = False

    def paintEvent(self, event):
        painter = QPainter(self)
        if self.imagen_referencia and not self.imagen_referencia.isNull():
            painter.setOpacity(0.35)
            painter.drawImage(self.rect(), self.imagen_referencia)
            painter.setOpacity(1.0)
            
        if not self.image.isNull():
            painter.drawImage(self.rect(), self.image)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dibujando = True
            self.ultimo_punto = event.pos()

    def mouseMoveEvent(self, event):
        if (event.buttons() & Qt.LeftButton) and self.dibujando:
            if self.rect().contains(event.pos()) and not self.image.isNull():
                painter = QPainter(self.image)
                if self.modo_borrar:
                    painter.setCompositionMode(QPainter.CompositionMode_Source)
                    pen = QPen(Qt.transparent, self.grosor_actual, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
                else:
                    painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
                    pen = QPen(self.color_actual, self.grosor_actual, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
                    
                painter.setPen(pen)
                painter.drawLine(self.ultimo_punto, event.pos())
                self.ultimo_punto = event.pos()
                painter.end()
                self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dibujando = False


class VentanaDibujo(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Crea tu Accesorio")
        self.setFixedSize(380, 580)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        self.label_info = QLabel("Dibuja tu accesorio sobre la silueta:")
        layout.addWidget(self.label_info)

        self.area_dibujo = AreaLienzo(self)
        layout.addWidget(self.area_dibujo, alignment=Qt.AlignCenter)

        grupo_colores = QGroupBox("Paleta de Colores")
        layout_colores = QHBoxLayout()
        colores = [
            ("Negro", Qt.black), ("Rojo", Qt.red), ("Azul", Qt.blue), 
            ("Verde", QColor("#2E7D32")), ("Blanco", Qt.white), 
            ("Rosa", QColor("#FFB7D5")), ("Amar", Qt.yellow), ("Mora", QColor("#8E24AA"))
        ]
        for texto, color in colores:
            btn_c = QPushButton(texto[0])
            btn_c.setFixedWidth(34)
            btn_c.clicked.connect(lambda checked, c=color: self.cambiar_color(c))
            layout_colores.addWidget(btn_c)
        grupo_colores.setLayout(layout_colores)
        layout.addWidget(grupo_colores)

        grupo_herramientas = QGroupBox("Configuracion")
        layout_herramientas = QHBoxLayout()
        self.combo_pincel = QComboBox()
        self.combo_pincel.addItems(["Fino", "Normal", "Grueso"])
        self.combo_pincel.setCurrentIndex(1)
        self.combo_pincel.currentIndexChanged.connect(self.cambiar_grosor)
        
        self.btn_borra = QPushButton("Borrar")
        self.btn_borra.setCheckable(True)
        self.btn_borra.clicked.connect(self.alternar_borrador)
        
        layout_herramientas.addWidget(self.combo_pincel)
        layout_herramientas.addWidget(self.btn_borra)
        grupo_herramientas.setLayout(layout_herramientas)
        layout.addWidget(grupo_herramientas)

        botones_layout = QHBoxLayout()
        self.btn_guardar = QPushButton("Guardar")
        self.btn_limpiar_todo = QPushButton("Reiniciar")
        self.btn_limpiar_todo.clicked.connect(self.reiniciar_lienzo_seguro)
        botones_layout.addWidget(self.btn_limpiar_todo)
        botones_layout.addWidget(self.btn_guardar)
        layout.addLayout(botones_layout)

        self.btn_guardar.clicked.connect(self.accept)
        self.image = self.area_dibujo.image

    def reiniciar_lienzo_seguro(self):
        if self.area_dibujo and self.area_dibujo.image:
            self.area_dibujo.image.fill(Qt.transparent)
            self.area_dibujo.update()

    def cambiar_color(self, color):
        if self.area_dibujo:
            self.area_dibujo.modo_borrar = False
            self.btn_borra.setChecked(False)
            self.area_dibujo.color_actual = color

    def alternar_borrador(self):
        if self.area_dibujo:
            self.area_dibujo.modo_borrar = self.btn_borra.isChecked()

    def cambiar_grosor(self, index):
        if self.area_dibujo:
            if index == 0: self.area_dibujo.grosor_actual = 2
            elif index == 1: self.area_dibujo.grosor_actual = 6
            else: self.area_dibujo.grosor_actual = 12


class ListaTareasMejorada(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ventana_principal = parent

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Delete:
            if self.ventana_principal:
                self.ventana_principal.eliminar_tarea_seleccionada()
        else:
            super().keyPressEvent(event)