# main.py
import sys
import os
import json  # IMPORTADO PARA LA PERSISTENCIA DE DATOS
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QListWidget, 
                             QGroupBox, QTabWidget, QListWidgetItem, QLineEdit, 
                             QComboBox, QMessageBox, QDesktopWidget, QFileDialog)
from PyQt5.QtCore import Qt, QTimer, QSize, QPropertyAnimation, QRect
from PyQt5.QtGui import QPixmap, QIcon, QFont

# IMPORTACIONES NUESTRAS DE NUESTROS ARCHIVOS SEPARADOS
from styles import ESTILO_MODO_OSCURO
from widgets import ListaTareasMejorada, VentanaDibujo

hair_icon = "images/hair_icon.png"
shirt_icon = "images/shirt_icon.png"
accessory_icon = "images/accessory_icon.png"
background_icon = "images/background_icon.png"

class AppMascota(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kori - Tu Mascota de Productividad")
        self.resize(550, 720) 
        self.centrar_ventana_en_pantalla()
        
        # APLICAR EL MODO OSCURO AUTOMÁTICO
        self.setStyleSheet(ESTILO_MODO_OSCURO)
        
        self.experiencia = 0
        self.experiencia_total_acumulada = 0
        self.fondos_comprados = ["Predeterminado"]
        self.accesorios_creados = [] # Lista de accesorios custom guardados
        self.accesorio_seleccionado_ruta = None
        self.tipo_seleccionado = None 
        
        self.tiempo_restante_segundos = 0
        self.indice_fotograma = 1
        self.estado_actual = "body"
        self.config_animaciones = {
            "body": {"prefijo": "body", "total": 23, "carpeta": "images/kori/body"},
            "emotion": {"prefijo": "emotion", "total": 4, "carpeta": "images/kori/emotion"},
            "sad": {"prefijo": "sad", "total": 2, "carpeta": "images/kori/sad"}
        }
        
        widget_central = QWidget()
        self.setCentralWidget(widget_central)
        layout_principal = QVBoxLayout(widget_central)
        
        # --- CABECERA DE STATUS ---
        layout_status = QHBoxLayout()
        self.lbl_nivel_edad = QLabel("🌱 Etapa: Bebé (Nivel 1) | Progreso: 0 / 200 EXP para crecer")
        self.lbl_nivel_edad.setStyleSheet("font-size: 14px; font-weight: bold; color: #2e7d32; background: #e8f5e9; padding: 6px; border-radius: 5px;")
        layout_status.addWidget(self.lbl_nivel_edad, alignment=Qt.AlignCenter)
        layout_principal.addLayout(layout_status)
        
        # --- PANEL MASCOTA (290x310) ---
        self.contenedor_kori = QWidget()
        self.contenedor_kori.setFixedSize(290, 310)
        self.contenedor_kori.setStyleSheet("border: 1px solid #ccc; border-radius: 8px;")
        
        self.lbl_capa_fondo = QLabel(self.contenedor_kori)
        self.lbl_kori = QLabel(self.contenedor_kori)
        self.lbl_capa_shirt = QLabel(self.contenedor_kori)
        self.lbl_capa_hair = QLabel(self.contenedor_kori)
        self.lbl_capa_accessory = QLabel(self.contenedor_kori)
        
        capas = [self.lbl_capa_fondo, self.lbl_kori, self.lbl_capa_shirt, self.lbl_capa_hair, self.lbl_capa_accessory]
        for capa in capas:
            capa.setGeometry(0, 0, 290, 310)
            capa.setAlignment(Qt.AlignCenter)
            capa.setScaledContents(True)
            
        self.lbl_capa_fondo.lower()
        self.lbl_kori.raise_()
        self.lbl_capa_shirt.raise_()
        self.lbl_capa_hair.raise_()
        self.lbl_capa_accessory.raise_()
        
        self.lbl_capa_fondo.setStyleSheet("background-color: #1e293b; border-radius: 8px;")
        layout_principal.addWidget(self.contenedor_kori, alignment=Qt.AlignCenter)
        
        # --- PANEL DE ENFOQUE INFERIOR OVERLAY ---
        self.pantalla_reloj_gigante = QWidget(self)
        self.pantalla_reloj_gigante.setGeometry(0, 0, 0, 0) 
        self.pantalla_reloj_gigante.setStyleSheet("""
            background-color: rgba(15, 23, 42, 0.98); 
            border-top: 3px solid #6366f1;
        """)
        
        layout_gigante = QVBoxLayout(self.pantalla_reloj_gigante)
        
        self.lbl_cronometro_gigante = QLabel("00:00", self.pantalla_reloj_gigante)
        self.lbl_cronometro_gigante.setFont(QFont("Monospace", 55, QFont.Bold))
        self.lbl_cronometro_gigante.setStyleSheet("color: #6366f1;")
        self.lbl_cronometro_gigante.setAlignment(Qt.AlignCenter)
        layout_gigante.addWidget(self.lbl_cronometro_gigante)
        
        layout_botones_enfoque = QHBoxLayout()
        
        self.btn_done_gigante = QPushButton("¡Hecho! ✔", self.pantalla_reloj_gigante)
        self.btn_done_gigante.setFont(QFont("Arial", 12, QFont.Bold))
        self.btn_done_gigante.setStyleSheet("""
            QPushButton { background-color: #22c55e; color: white; padding: 16px; border-radius: 10px; }
            QPushButton:hover { background-color: #16a34a; }
        """)
        self.btn_done_gigante.clicked.connect(self.completar_tarea)
        
        self.btn_cancelar_enfoque = QPushButton("Desistir ❌", self.pantalla_reloj_gigante)
        self.btn_cancelar_enfoque.setFont(QFont("Arial", 11))
        self.btn_cancelar_enfoque.setStyleSheet("""
            QPushButton { background-color: #ef4444; color: white; padding: 16px; border-radius: 10px; }
            QPushButton:hover { background-color: #dc2626; }
        """)
        self.btn_cancelar_enfoque.clicked.connect(self.cancelar_enfoque_manual)
        
        layout_botones_enfoque.addWidget(self.btn_done_gigante, stretch=2)
        layout_botones_enfoque.addWidget(self.btn_cancelar_enfoque, stretch=1)
        layout_gigante.addLayout(layout_botones_enfoque)

        # Timers
        self.timer_animacion = QTimer()
        self.timer_animacion.setInterval(150)
        self.timer_animacion.timeout.connect(self.actualizar_fotograma)
        self.timer_animacion.start()
        
        self.timer_aburrimiento = QTimer()
        self.timer_aburrimiento.setInterval(3600000) 
        self.timer_aburrimiento.timeout.connect(lambda: self.cambiar_estado("sad"))
        
        self.timer_enfoque = QTimer()
        self.timer_enfoque.setInterval(1000)
        self.timer_enfoque.timeout.connect(self.tic_tac_temporizador)
        
        self.cambiar_estado("body")

        # --- DISTRIBUCIÓN INFERIOR ---
        layout_inferior = QHBoxLayout()
        
        grupo_tareas = QGroupBox("Tareas (Máx 10)")
        layout_tareas = QVBoxLayout()
        
        self.input_tarea = QLineEdit()
        self.input_tarea.setPlaceholderText("Nueva tarea...")
        self.combo_dif = QComboBox()
        self.combo_dif.addItems(["Fácil (5 min)", "Medio (15 min)", "Difícil (25 min)"])
        btn_add = QPushButton("+")
        btn_add.clicked.connect(self.crear_nueva_tarea)
        
        form_lay = QHBoxLayout()
        form_lay.addWidget(self.input_tarea)
        form_lay.addWidget(self.combo_dif)
        form_lay.addWidget(btn_add)
        layout_tareas.addLayout(form_lay)
        
        # USO DE NUESTRO COMPONENTE IMPORTADO
        self.lista_tareas = ListaTareasMejorada(self)
        layout_tareas.addWidget(self.lista_tareas)
        
        self.btn_eliminar_tarea = QPushButton("Eliminar Tarea Seleccionada 🗑")
        self.btn_eliminar_tarea.setStyleSheet("background-color: #1e293b; color: #ef4444; border: 1px solid #334155; padding: 4px; border-radius: 4px;")
        self.btn_eliminar_tarea.clicked.connect(self.eliminar_tarea_seleccionada)
        layout_tareas.addWidget(self.btn_eliminar_tarea)
        
        layout_controles_tiempo = QVBoxLayout()
        
        self.lbl_cronometro = QLabel("00:00")
        self.lbl_cronometro.setStyleSheet("font-size: 20px; font-weight: bold; color: #ff4757; font-family: monospace; padding-bottom: 5px;")
        self.lbl_cronometro.setAlignment(Qt.AlignCenter)
        layout_controles_tiempo.addWidget(self.lbl_cronometro)
        
        self.btn_start_focus = QPushButton("Iniciar Enfoque ⏱")
        self.btn_start_focus.setFont(QFont("Arial", 12, QFont.Bold))
        self.btn_start_focus.setStyleSheet("""
            QPushButton { background-color: #6366f1; color: white; padding: 14px; border-radius: 8px; }
            QPushButton:hover { background-color: #4f46e5; }
        """)
        self.btn_start_focus.clicked.connect(self.iniciar_enfoque_tarea)
        
        layout_controles_tiempo.addWidget(self.btn_start_focus)
        layout_tareas.addLayout(layout_controles_tiempo)
        grupo_tareas.setLayout(layout_tareas)
        
        self.grupo_armario = QGroupBox("Personalización y Tienda")
        layout_armario = QVBoxLayout()
        
        self.lbl_exp = QLabel("EXP: 0")
        self.lbl_exp.setStyleSheet("font-weight: bold; color: #6366f1; font-size: 15px;")
        layout_armario.addWidget(self.lbl_exp)
        
        self.tabs = QTabWidget()
        self.lista_hair = QListWidget()
        self.lista_hair.setIconSize(QSize(32, 32))
        self.lista_shirt = QListWidget()
        self.lista_shirt.setIconSize(QSize(32, 32))
        self.lista_accessory = QListWidget()
        self.lista_accessory.setIconSize(QSize(32, 32))
        self.lista_fondos = QListWidget()
        self.lista_fondos.setIconSize(QSize(32, 32))
        
        self.poblar_listas_personalizacion()
        
        self.lista_hair.itemClicked.connect(lambda it: self.pre_ver(it, "hair"))
        self.lista_shirt.itemClicked.connect(lambda it: self.pre_ver(it, "shirt"))
        self.lista_accessory.itemClicked.connect(lambda it: self.pre_ver(it, "accessory"))
        self.lista_fondos.itemClicked.connect(lambda it: self.pre_ver(it, "fondo"))
        
        self.tabs.addTab(self.lista_hair, QIcon(hair_icon), "")
        self.tabs.addTab(self.lista_shirt, QIcon(shirt_icon), "")
        self.tabs.addTab(self.lista_accessory, QIcon(accessory_icon), "")
        self.tabs.addTab(self.lista_fondos, QIcon(background_icon), "")
        layout_armario.addWidget(self.tabs)
        
        lay_preview = QHBoxLayout()
        self.lbl_preview = QLabel("Vista Previa")
        self.lbl_preview.setFixedSize(120, 120)
        self.lbl_preview.setStyleSheet("border: 2px dashed #334155; background: #1e293b;")
        self.lbl_preview.setAlignment(Qt.AlignCenter)
        
        vbox_btns = QVBoxLayout()
        self.btn_accion_armario = QPushButton("Equipar / Comprar")
        self.btn_accion_armario.clicked.connect(self.procesar_accion_armario)
        
        self.btn_draw = QPushButton("Dibujar Acc. (100 EXP)")
        self.btn_draw.clicked.connect(self.abrir_lienzo)
        
        self.btn_custom_bg = QPushButton("Subir Fondo Propio (300 XP)")
        self.btn_custom_bg.clicked.connect(self.subir_fondo_propio)
        
        vbox_btns.addWidget(self.btn_accion_armario)
        vbox_btns.addWidget(self.btn_draw)
        vbox_btns.addWidget(self.btn_custom_bg)
        
        lay_preview.addWidget(self.lbl_preview)
        lay_preview.addLayout(vbox_btns)
        layout_armario.addLayout(lay_preview)
        self.grupo_armario.setLayout(layout_armario)
        
        layout_inferior.addWidget(grupo_tareas, stretch=4)
        layout_inferior.addWidget(self.grupo_armario, stretch=3)
        layout_principal.addLayout(layout_inferior)

        # CARGAR DATOS GUARDADOS AL INICIAR LA APLICACIÓN
        self.cargar_datos()

    def centrar_ventana_en_pantalla(self):
        estructura_ventana = self.frameGeometry()
        centro_pantalla = QDesktopWidget().availableGeometry().center()
        estructura_ventana.moveCenter(centro_pantalla)
        self.move(estructura_ventana.topLeft())

    def poblar_listas_personalizacion(self):
        self.lista_hair.clear()
        self.lista_shirt.clear()
        self.lista_accessory.clear()
        self.lista_fondos.clear()
        
        for i in range(1, 5):
            item = QListWidgetItem(f"Haircut {i}")
            ruta = f"images/hairstyle/haircut{i}.png"
            if os.path.exists(ruta): item.setIcon(QIcon(ruta))
            self.lista_hair.addItem(item)
            
        for i in range(1, 5):
            item = QListWidgetItem(f"Shirt {i}")
            ruta = f"images/shirt/shirt{i}.png"
            if os.path.exists(ruta): item.setIcon(QIcon(ruta))
            self.lista_shirt.addItem(item)
            
        for i in range(1, 6):
            item = QListWidgetItem(f"Accessory {i}")
            ruta = f"images/accessory/accessory{i}.png"
            if os.path.exists(ruta): item.setIcon(QIcon(ruta))
            self.lista_accessory.addItem(item)

        # Cargar accesorios personalizados guardados previamente
        for acc_path in self.accesorios_creados:
            if os.path.exists(acc_path):
                nombre_acc = os.path.basename(acc_path).replace(".png", "")
                item_custom = QListWidgetItem(nombre_acc)
                item_custom.setIcon(QIcon(acc_path))
                item_custom.setData(Qt.UserRole, acc_path)
                self.lista_accessory.addItem(item_custom)
            
        fondos_def = [
            ("Predeterminado", "Gratis"),
            ("Bosque Mágico", "150 EXP"),
            ("Espacio Estelar", "150 EXP"),
            ("Oficina Zen", "150 EXP")
        ]
        for nombre, precio in fondos_def:
            texto_item = f"{nombre} ({precio})" if nombre not in self.fondos_comprados else f"{nombre} (Adquirido)"
            item = QListWidgetItem(texto_item)
            ruta_fondo = f"images/backgrounds/{nombre.lower().replace(' ', '_')}.png"
            if os.path.exists(ruta_fondo): item.setIcon(QIcon(ruta_fondo))
            self.lista_fondos.addItem(item)

    def crear_nueva_tarea(self):
        if self.lista_tareas.count() >= 10: return
        t = self.input_tarea.text().strip()
        if not t: return
        
        idx = self.combo_dif.currentIndex()
        exp = [10, 20, 50][idx]
        minutos = [5, 15, 25][idx]
        
        it = QListWidgetItem(f"{t} ({exp} EXP)")
        it.setData(Qt.UserRole, exp)
        it.setData(Qt.UserRole + 1, minutos * 60)
        it.setData(Qt.UserRole + 2, t) # Guardar texto base de la tarea
        
        self.lista_tareas.addItem(it)
        self.input_tarea.clear()
        self.guardar_datos()

    def eliminar_tarea_seleccionada(self):
        it = self.lista_tareas.currentItem()
        if it:
            fila = self.lista_tareas.row(it)
            self.lista_tareas.takeItem(fila)
            self.guardar_datos()

    def iniciar_enfoque_tarea(self):
        it = self.lista_tareas.currentItem()
        if not it:
            return
        
        self.tiempo_restante_segundos = it.data(Qt.UserRole + 1)
        if not self.tiempo_restante_segundos: self.tiempo_restante_segundos = 300
            
        self.actualizar_texto_cronometro()
        self.grupo_armario.setEnabled(False) 
        self.btn_start_focus.setEnabled(False)
        self.btn_eliminar_tarea.setEnabled(False)
        self.lista_tareas.setEnabled(False)
        
        self.cambiar_estado("emotion")
        
        self.pantalla_reloj_gigante.raise_()
        self.animacion_reloj = QPropertyAnimation(self.pantalla_reloj_gigante, b"geometry")
        self.animacion_reloj.setDuration(450)
        
        alto_enfoque = self.height() - 360
        self.animacion_reloj.setStartValue(QRect(self.width()//2, 360 + alto_enfoque//2, 0, 0))
        self.animacion_reloj.setEndValue(QRect(0, 360, self.width(), alto_enfoque))
        self.animacion_reloj.start()
        
        self.timer_enfoque.start()

    def tic_tac_temporizador(self):
        if self.tiempo_restante_segundos > 0:
            self.tiempo_restante_segundos -= 1
            self.actualizar_texto_cronometro()
        else:
            self.timer_enfoque.stop()
            self.ocultar_reloj_gigante()
            self.cambiar_estado("sad")
            self.finalizar_sesion_enfoque(remover_tarea=False)

    def actualizar_texto_cronometro(self):
        mins = self.tiempo_restante_segundos // 60
        segs = self.tiempo_restante_segundos % 60
        texto = f"{mins:02d}:{segs:02d}"
        self.lbl_cronometro.setText(texto)
        self.lbl_cronometro_gigante.setText(texto)

    def completar_tarea(self):
        self.timer_enfoque.stop()
        self.ocultar_reloj_gigante()
        it = self.lista_tareas.currentItem()
        if it:
            recompensa = it.data(Qt.UserRole)
            self.experiencia += recompensa
            self.experiencia_total_acumulada += recompensa
            
            self.lbl_exp.setText(f"EXP: {self.experiencia}")
            self.actualizar_nivel_y_edad()
            
            self.cambiar_estado("emotion")
            self.finalizar_sesion_enfoque(remover_tarea=True)

    def cancelar_enfoque_manual(self):
        self.timer_enfoque.stop()
        self.ocultar_reloj_gigante()
        self.cambiar_estado("sad")
        self.finalizar_sesion_enfoque(remover_tarea=False)

    def ocultar_reloj_gigante(self):
        self.animacion_reloj = QPropertyAnimation(self.pantalla_reloj_gigante, b"geometry")
        self.animacion_reloj.setDuration(300)
        alto_enfoque = self.height() - 360
        self.animacion_reloj.setStartValue(QRect(0, 360, self.width(), alto_enfoque))
        self.animacion_reloj.setEndValue(QRect(self.width()//2, 360 + alto_enfoque//2, 0, 0))
        self.animacion_reloj.start()

    def finalizar_sesion_enfoque(self, remover_tarea=False):
        if remover_tarea:
            it = self.lista_tareas.currentItem()
            if it:
                self.lista_tareas.takeItem(self.lista_tareas.row(it))
        self.grupo_armario.setEnabled(True)
        self.btn_start_focus.setEnabled(True)
        self.btn_eliminar_tarea.setEnabled(True)
        self.lista_tareas.setEnabled(True)
        self.lbl_cronometro.setText("00:00")
        self.guardar_datos()

    def actualizar_nivel_y_edad(self):
        nivel_actual = (self.experiencia_total_acumulada // 200) + 1
        exp_restante_nivel = self.experiencia_total_acumulada % 200
        
        if nivel_actual == 1: etapa = "Primeros pasos (nivel 1)"
        elif nivel_actual == 2: etapa = "Continuidad (nivel 2)"
        elif nivel_actual <= 4: etapa = "Enemigo de la procrastinación (nivel 3-4)"
        elif nivel_actual <= 7: etapa = "Dominio mental (nivel 5-7)"
        else: etapa = "🎓 Adulto Productivo"
            
        self.lbl_nivel_edad.setText(f"Etapa: {etapa} (Nivel {nivel_actual}) | Progreso: {exp_restante_nivel} / 200 EXP para crecer")

    def pre_ver(self, it, tipo):
        self.tipo_seleccionado = tipo
        txt = it.text()
        
        if tipo == "fondo":
            nombre_limpio = txt.split(" (")[0]
            self.accesorio_seleccionado_ruta = f"images/backgrounds/{nombre_limpio.lower().replace(' ', '_')}.png"
            if "Gratis" in txt or "Adquirido" in txt:
                self.btn_accion_armario.setText("Equipar Fondo")
            else:
                self.btn_accion_armario.setText("Comprar Fondo (150 EXP)")
        else:
            self.btn_accion_armario.setText("Equipar")
            ruta_custom = it.data(Qt.UserRole)
            if ruta_custom:
                self.accesorio_seleccionado_ruta = ruta_custom
            else:
                num = txt.split(" ")[1]
                if tipo == "hair": self.accesorio_seleccionado_ruta = f"images/hairstyle/haircut{num}.png"
                elif tipo == "shirt": self.accesorio_seleccionado_ruta = f"images/shirt/shirt{num}.png"
                else: self.accesorio_seleccionado_ruta = f"images/accessory/accessory{num}.png"
            
        if os.path.exists(self.accesorio_seleccionado_ruta):
            self.lbl_preview.setPixmap(QPixmap(self.accesorio_seleccionado_ruta).scaled(110, 110, Qt.KeepAspectRatio))
        else:
            self.lbl_preview.setText("[Sin Archivo]")

    def procesar_accion_armario(self):
        if not self.accesorio_seleccionado_ruta: return
        
        if self.tipo_seleccionado == "fondo":
            it = self.lista_fondos.currentItem()
            if not it: return
            texto_completo = it.text()
            nombre_fondo = texto_completo.split(" (")[0]
            
            if nombre_fondo in self.fondos_comprados:
                if os.path.exists(self.accesorio_seleccionado_ruta):
                    pix_fondo = QPixmap(self.accesorio_seleccionado_ruta).scaled(290, 310, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
                    self.lbl_capa_fondo.setPixmap(pix_fondo)
                    self.lbl_capa_fondo.setStyleSheet("")
            else:
                if self.experiencia >= 150:
                    self.experiencia -= 150
                    self.lbl_exp.setText(f"EXP: {self.experiencia}")
                    self.fondos_comprados.append(nombre_fondo)
                    self.poblar_listas_personalizacion()
                    self.guardar_datos()
        else:
            if not os.path.exists(self.accesorio_seleccionado_ruta): return
            pix = QPixmap(self.accesorio_seleccionado_ruta).scaled(290, 310, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            
            if "hairstyle" in self.accesorio_seleccionado_ruta: self.lbl_capa_hair.setPixmap(pix)
            elif "shirt" in self.accesorio_seleccionado_ruta: self.lbl_capa_shirt.setPixmap(pix)
            else: self.lbl_capa_accessory.setPixmap(pix)

    def subir_fondo_propio(self):
        if self.experiencia < 300:
            return
            
        archivo, _ = QFileDialog.getOpenFileName(self, "Selecciona tu fondo propio", "", "Imágenes (*.png *.jpg *.jpeg)")
        if archivo:
            self.experiencia -= 300
            self.lbl_exp.setText(f"EXP: {self.experiencia}")
            pix_propio = QPixmap(archivo).scaled(290, 310, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            self.lbl_capa_fondo.setPixmap(pix_propio)
            self.lbl_capa_fondo.setStyleSheet("")
            self.guardar_datos()

    def abrir_lienzo(self):
        if self.experiencia < 100:
            return
        
        # INSTANCIA DEL DIÁLOGO PERSONALIZADO IMPORTADO
        dlg = VentanaDibujo(self)
        if dlg.exec_() == VentanaDibujo.Accepted:
            self.experiencia -= 100
            self.lbl_exp.setText(f"EXP: {self.experiencia}")
            
            os.makedirs("images/accessory", exist_ok=True)
            num_custom = len(self.accesorios_creados) + 1
            path = f"images/accessory/accessory_custom_{num_custom}.png"
            dlg.image.save(path, "PNG")
            
            if path not in self.accesorios_creados:
                self.accesorios_creados.append(path)
            
            self.poblar_listas_personalizacion()
            
            self.accesorio_seleccionado_ruta = path
            self.lbl_preview.setPixmap(QPixmap(path).scaled(110, 110, Qt.KeepAspectRatio))
            self.tabs.setCurrentWidget(self.lista_accessory)
            self.guardar_datos()

    def cambiar_estado(self, s):
        self.estado_actual = s
        self.indice_fotograma = 1

    def actualizar_fotograma(self):
        conf = self.config_animaciones[self.estado_actual]
        path = os.path.join(conf['carpeta'], f"{conf['prefijo']}{self.indice_fotograma}.png")
        if os.path.exists(path):
            self.lbl_kori.setPixmap(QPixmap(path))
        self.indice_fotograma += 1
        if self.indice_fotograma > conf['total']:
            if self.estado_actual == "emotion": self.cambiar_estado("body")
            else: self.indice_fotograma = 1

    # --- FUNCIONES DE PERSISTENCIA (GUARDAR Y CARGAR) ---
    def guardar_datos(self):
        tareas = []
        for i in range(self.lista_tareas.count()):
            item = self.lista_tareas.item(i)
            tareas.append({
                "texto": item.data(Qt.UserRole + 2) or item.text(),
                "exp": item.data(Qt.UserRole),
                "segundos": item.data(Qt.UserRole + 1)
            })

        datos = {
            "experiencia": self.experiencia,
            "experiencia_total": self.experiencia_total_acumulada,
            "fondos_comprados": self.fondos_comprados,
            "accesorios_creados": self.accesorios_creados,
            "tareas": tareas
        }

        try:
            with open("datos_kori.json", "w", encoding="utf-8") as f:
                json.dump(datos, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Error al guardar datos: {e}")

    def cargar_datos(self):
        if not os.path.exists("datos_kori.json"):
            return

        try:
            with open("datos_kori.json", "r", encoding="utf-8") as f:
                datos = json.load(f)

            self.experiencia = datos.get("experiencia", 0)
            self.experiencia_total_acumulada = datos.get("experiencia_total", 0)
            self.fondos_comprados = datos.get("fondos_comprados", ["Predeterminado"])
            self.accesorios_creados = datos.get("accesorios_creados", [])

            self.lbl_exp.setText(f"EXP: {self.experiencia}")
            self.actualizar_nivel_y_edad()
            self.poblar_listas_personalizacion()

            self.lista_tareas.clear()
            for t in datos.get("tareas", []):
                it = QListWidgetItem(f"{t['texto']} ({t['exp']} EXP)")
                it.setData(Qt.UserRole, t['exp'])
                it.setData(Qt.UserRole + 1, t['segundos'])
                it.setData(Qt.UserRole + 2, t['texto'])
                self.lista_tareas.addItem(it)

        except Exception as e:
            print(f"Error al cargar datos: {e}")

    def closeEvent(self, event):
        # Evento nativo de PyQt que se activa al cerrar la ventana
        self.guardar_datos()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    v = AppMascota()
    v.show()
    sys.exit(app.exec_())