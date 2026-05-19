import customtkinter as ctk
from tkinter import (
    messagebox, Listbox, END, INSERT, TclError, 
    StringVar, DoubleVar, BooleanVar
)
import math
import unicodedata
import inspect
import difflib
from fractions import Fraction
import re
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# --- Importaciones de Lógica ---
from logica_calculadora import (
    # Utilidades
    convertir_valor,
    matriz_a_string,
    formatea_num,
    es_casi_cero,
    
    # Lógica de Matrices
    resolver_gauss_jordan,
    resolver_eliminacion_filas,
    calcular_operaciones_matrices,
    resolver_operaciones_cadena,
    verificar_distributividad,
    verificar_independencia_lineal,
    resolver_sistema_homogeneo,
    calcular_inversa,
    calcular_determinante_auto,
    resolver_cramer,
    construir_matriz_transformacion,
    
    # Lógica de Métodos Numéricos
    normalize_funcion,
    eval_funcion_escalar,
    eval_funcion_vectorial,
    resolver_biseccion,
    resolver_falsa_posicion_avanzado,
    resolver_newton_raphson,
    calcular_derivada_sympy,
    resolver_secante, 
    buscar_intervalo_signo,
)

# Comprobar si SymPy está disponible
try:
    import sympy
    sympy_disponible = True
except ImportError:
    sympy_disponible = False
    print("ADVERTENCIA: La biblioteca 'sympy' no está instalada.")
    print("La calculadora de derivadas estará deshabilitada.")


# ================================================================
#              CALCULADORA CIENTIFICA — MODO OSCURO
# ================================================================

class CalculadoraApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # ===========================================================
        #  Definición de Colores de la App
        # ===========================================================
        self.COLOR_BG = "#1e1e1e"
        self.COLOR_CARD = "#2b2b2b"
        self.COLOR_PRIMARY = "#00C8FF"     # Azul Neón
        self.COLOR_ACCENT = "#FF8C42"      # Naranja
        self.COLOR_DANGER = "#D9534F"      # Rojo Estándar
        self.COLOR_SUCCESS = "#4caf50"     # Verde Estándar
        self.COLOR_TEXT = "#f2f2f2"
        self.COLOR_SUB = "#bfbfbf"
        self.COLOR_LIGHT = "#3a3a3a"       # Gris claro para entradas
        self.COLOR_DARK = "#141414"        # Fondo más oscuro
        
        # --- COLORES PARA CONCLUSIONES (ESTILO ALERTA) ---
        self.STYLE_ERROR_BG = "#3a1c1c"
        self.STYLE_ERROR_BORDER = "#D9534F"
        self.STYLE_ERROR_TEXT = "#ff9999"

        self.STYLE_SUCCESS_BG = "#1c3a26"
        self.STYLE_SUCCESS_BORDER = "#4caf50"
        self.STYLE_SUCCESS_TEXT = "#a3ffac"

        self.STYLE_INFO_BG = "#1e2e3a"
        self.STYLE_INFO_BORDER = "#00C8FF"
        self.STYLE_INFO_TEXT = "#a3dfff"

        # ================================================================
        #   DICCIONARIO DE AYUDA (TEXTOS)
        # ================================================================
        self.INFO_AYUDA = {
            "Operaciones": {
                "titulo": "Suma, Multiplicación y Cadena",
                "math": "Realiza operaciones combinadas entre matrices.\n• Suma: C = A + B.\n• Multiplicación: C = A · B.\n• Escalar: kA (multiplica cada elemento).",
                "tuto": "1. Selecciona el modo (Suma o Multiplicación).\n2. Define dimensiones iniciales.\n3. Usa '+ Agregar Matriz' para encadenar.\n4. Asigna un escalar (k) si es necesario.\n5. El sistema bloquea filas/columnas incorrectas."
            },
            "Distributiva": {
                "titulo": "Ley Distributiva",
                "math": "Verifica la propiedad: A(u + v) = Au + Av.\nDemuestra que la transformación lineal se distribuye sobre la suma de vectores.",
                "tuto": "1. Ingresa la Matriz A y los Vectores u, v.\n2. El sistema calculará ambos lados de la ecuación.\n3. Comparará los resultados automáticamente."
            },
            "Gauss": {
                "titulo": "Eliminación de Gauss-Jordan",
                "math": "Transforma una matriz aumentada a su forma escalonada reducida (RREF) para resolver sistemas lineales.",
                "tuto": "1. Define el tamaño (ecuaciones x variables).\n2. Ingresa los coeficientes.\n3. Verás la reducción fila por fila."
            },
            "Eliminacion": {
                "titulo": "Eliminación de Filas",
                "math": "Aplica operaciones elementales de fila para simplificar una matriz (forma escalonada).",
                "tuto": "1. Define dimensiones.\n2. Ingresa la matriz.\n3. Observa el proceso de eliminación hacia abajo."
            },
            "Determinante": {
                "titulo": "Determinante",
                "math": "Valor escalar de una matriz cuadrada. Si es 0, la matriz es singular (sin inversa).",
                "tuto": "1. Ingresa el tamaño n.\n2. Llena la matriz.\n3. El sistema elige el mejor método (Sarrus, Cofactores, etc)."
            },
            "Inversa": {
                "titulo": "Matriz Inversa",
                "math": "Calcula A⁻¹ tal que A · A⁻¹ = I. Requiere det(A) ≠ 0.",
                "tuto": "1. Ingresa una matriz cuadrada.\n2. Se usará Gauss-Jordan [A|I] para hallar la inversa."
            },
            "Cramer": {
                "titulo": "Regla de Cramer",
                "math": "Resuelve sistemas lineales usando determinantes: xᵢ = det(Aᵢ) / det(A).",
                "tuto": "1. Ingresa A y b.\n2. El sistema calculará todos los determinantes necesarios."
            },
            "Transpuesta": {
                "titulo": "Transpuesta",
                "math": "Intercambia filas por columnas (Aᵀ).",
                "tuto": "1. Define dimensiones.\n2. Ingresa valores.\n3. Las filas se vuelven columnas."
            },
            "Independencia": {
                "titulo": "Independencia Lineal",
                "math": "Analiza si los vectores son linealmente independientes (ninguno es combinación de otros).",
                "tuto": "1. Ingresa los vectores como filas.\n2. Se contarán los pivotes tras la reducción."
            },
            "Linealidad": {
                "titulo": "Prueba de Linealidad",
                "math": "Verifica si T(x) = Ax + b es lineal. Para ser lineal, T(0) debe ser 0 (lo que implica b=0).",
                "tuto": "1. Ingresa A y b.\n2. El sistema evaluará T(0)."
            },
            "Sistema Homogeneo": {
                "titulo": "Sistema Homogéneo",
                "math": "Resuelve Ax = 0. Siempre tiene solución (trivial o infinitas).",
                "tuto": "1. Ingresa la matriz de coeficientes.\n2. Obtendrás la solución general paramétrica."
            }
        }
        
        # --- Configuración de la App ---
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue") 
        self.configure(fg_color=self.COLOR_BG)

        self.title("MatrixScholar — Proyecto Universitario")
        self.geometry("1100x750")
        self.minsize(980, 620)
        
        # --- Variables de instancia Generales ---
        self.metodo_actual = ""
        self.entradas_matriz = []
        self.entradas_matriz_a = []
        self.entradas_matriz_b = []
        self.entradas_matriz_t = []
        self.matrices_dinamicas = [] # Para operaciones en cadena
        self.filas_a = self.columnas_a = self.filas_b = self.columnas_b = 0
        
        # --- VARIABLE NUEVA PARA SELECCIÓN DE BOTONES ---
        self.btn_seleccionado = None
        
        # --- Variables para Métodos Numéricos ---
        self.vars_biseccion = {}
        self.canvas_biseccion = self.ax_biseccion = self.fig_biseccion = None
        self.entry_func_biseccion = self.txt_proc_biseccion = None
        
        self.vars_falsa_posicion = {}
        self.canvas_falsa_posicion = self.ax_falsa_posicion = self.fig_falsa_posicion = None
        self.entry_func_falsa_posicion = self.txt_proc_falsa_posicion = None
        
        self.vars_newton_raphson = {}
        self.canvas_nr = self.ax_nr = self.fig_nr = None
        self.entry_func_nr = self.entry_deriv_nr = self.txt_proc_nr = None
        
        self.vars_secante = {}
        self.canvas_secante = self.ax_secante = self.fig_secante = None
        self.entry_func_secante = self.txt_proc_secante = None

        # --- Variables de UI ---
        self.sidebar_visible = True 
        
        # --- Inicializar UI ---
        self._construir_shell()
        self.vista_menu()
        
    # ================================================================
    #                  ESTRUCTURA PRINCIPAL (SHELL)
    # ================================================================
    def _construir_shell(self):
        """Crea la estructura general con botón de menú."""
        # Barra Superior
        topbar = ctk.CTkFrame(self, fg_color="#242424", height=60, corner_radius=0)
        topbar.pack(side="top", fill="x")

        # Frame Izquierdo del Topbar
        topbar_left = ctk.CTkFrame(topbar, fg_color="transparent")
        topbar_left.pack(side="left", fill="x", expand=True, padx=10)

        # --- [NUEVO] Botón Hamburguesa ---
        self.btn_menu = ctk.CTkButton(
            topbar_left, 
            text="☰", 
            width=40, 
            height=40,
            fg_color="transparent", 
            text_color=self.COLOR_TEXT,
            hover_color=self.COLOR_LIGHT,
            font=("Segoe UI", 20),
            command=self.toggle_sidebar  # Llama a la función de ocultar/mostrar
        )
        self.btn_menu.pack(side="left", padx=(5, 10))

        # Título
        ctk.CTkLabel(topbar_left, text="MatrixScholar", text_color=self.COLOR_PRIMARY, font=("Segoe UI", 18, "bold")).pack(side="left", pady=12)

        # Barra de Búsqueda (Derecha)
        topbar_right = ctk.CTkFrame(topbar, fg_color="transparent")
        topbar_right.pack(side="right", padx=20)
        
        self.search_var = StringVar()
        search_frame = ctk.CTkFrame(topbar_right, fg_color="transparent")
        search_frame.pack(anchor="e", pady=10)
        
        search_entry = ctk.CTkEntry(search_frame, textvariable=self.search_var, font=("Segoe UI", 10),
            fg_color=self.COLOR_BG, border_color=self.COLOR_PRIMARY, placeholder_text="Buscar herramienta...", width=250)
        search_entry.pack(side="left")
        
        # Lógica de búsqueda (igual que tenías)
        self.suggestion_box = Listbox(self, bg=self.COLOR_BG, fg=self.COLOR_PRIMARY, font=("Segoe UI", 10),
            relief="flat", highlightthickness=1, highlightbackground=self.COLOR_PRIMARY, height=0)
        self.suggestion_box.place_forget() 

        self.search_var.trace("w", lambda *args: self._actualizar_sugerencias())
        search_entry.bind("<Down>", lambda e: self._mover_seleccion("down"))
        search_entry.bind("<Up>", lambda e: self._mover_seleccion("up"))
        search_entry.bind("<Return>", lambda e: self._confirmar_sugerencia())
        self.suggestion_box.bind("<ButtonRelease-1>", lambda e: self._confirmar_sugerencia())
        
        ctk.CTkButton(search_frame, text="🔍", font=("Segoe UI", 14), fg_color="#242424", width=40, command=self.buscar_herramienta).pack(side="left", padx=(8, 0))

        # --- Estructura Principal (Sidebar + Contenido) ---
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True)

        # Sidebar (Ancho fijo)
        self.sidebar = ctk.CTkScrollableFrame(self.main_frame, fg_color="#252525", width=320, corner_radius=0)
        self.sidebar.pack(side="left", fill="y") # Empaquetado a la izquierda

        # Contenido (Se expande)
        self.content_scrollable = ctk.CTkScrollableFrame(self.main_frame, fg_color=self.COLOR_BG, corner_radius=0)
        self.content_scrollable.pack(side="left", fill="both", expand=True) # Empaquetado a la izquierda pero expandiéndose

        self._construir_sidebar()
        
    def toggle_sidebar(self):
        """Oculta o muestra la barra lateral (Corregido para evitar TclError)."""
        if self.sidebar_visible:
            # OCULTAR SIDEBAR
            self.sidebar.pack_forget()
            self.sidebar_visible = False
            self.btn_menu.configure(fg_color=self.COLOR_LIGHT) # Visual: botón activo
        else:
            # MOSTRAR SIDEBAR
            # Truco para evitar el error de 'before':
            # 1. Quitamos momentáneamente el contenido principal
            self.content_scrollable.pack_forget()
            
            # 2. Empacamos el sidebar (se colocará a la izquierda automáticamente porque está vacío)
            self.sidebar.pack(side="left", fill="y")
            
            # 3. Volvemos a poner el contenido principal (se colocará a la derecha del sidebar)
            self.content_scrollable.pack(side="left", fill="both", expand=True)
            
            self.sidebar_visible = True
            self.btn_menu.configure(fg_color="transparent") # Visual: botón normal
            
    # ================================================================
    #   SISTEMA DE AYUDA VISUAL
    # ================================================================

    def _mostrar_ayuda_modal(self, clave):
        """Abre una ventana emergente con la ayuda solicitada."""
        info = self.INFO_AYUDA.get(clave, {"titulo": "Ayuda", "math": "...", "tuto": "..."})
        
        t = ctk.CTkToplevel(self)
        t.title("Ayuda y Tutorial")
        t.geometry("500x380")
        t.resizable(False, False)
        t.transient(self)
        t.grab_set()
        t.configure(fg_color="#1e1e1e")
        
        # Centrar ventana
        x = self.winfo_x() + (self.winfo_width()//2) - 250
        y = self.winfo_y() + (self.winfo_height()//2) - 190
        t.geometry(f"+{x}+{y}")

        # Título
        ctk.CTkLabel(t, text=f"📘 {info['titulo']}", font=("Segoe UI", 18, "bold"), text_color=self.COLOR_PRIMARY).pack(pady=(20, 10))
        
        # Sección Matemáticas
        f_math = ctk.CTkFrame(t, fg_color="#2b2b2b", corner_radius=8)
        f_math.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(f_math, text="Concepto Matemático:", font=("Segoe UI", 12, "bold"), text_color="#aaa").pack(anchor="w", padx=10, pady=(10, 2))
        ctk.CTkLabel(f_math, text=info['math'], font=("Segoe UI", 12), justify="left", wraplength=440).pack(anchor="w", padx=10, pady=(0, 10))

        # Sección Tutorial
        f_tuto = ctk.CTkFrame(t, fg_color="#2b2b2b", corner_radius=8)
        f_tuto.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(f_tuto, text="Cómo usar en la App:", font=("Segoe UI", 12, "bold"), text_color=self.COLOR_ACCENT).pack(anchor="w", padx=10, pady=(10, 2))
        ctk.CTkLabel(f_tuto, text=info['tuto'], font=("Segoe UI", 12), justify="left", wraplength=440).pack(anchor="w", padx=10, pady=(0, 10))

        ctk.CTkButton(t, text="Entendido", fg_color=self.COLOR_PRIMARY, text_color="black", command=t.destroy).pack(pady=10)

    def _crear_header_con_ayuda(self, parent, titulo_texto, clave_ayuda):
        """Crea un frame con el Título a la izquierda y el Botón de Ayuda a la derecha."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=22, pady=(18, 8))
        
        # Título
        lbl = ctk.CTkLabel(frame, text=titulo_texto, font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY)
        lbl.pack(side="left")
        
        # Botón de Ayuda (Pequeño y sutil)
        btn = ctk.CTkButton(
            frame, 
            text="?", 
            width=25, 
            height=25, 
            corner_radius=15,
            fg_color="transparent", 
            border_width=1, 
            border_color=self.COLOR_SUB,
            text_color=self.COLOR_TEXT,
            hover_color="#444",
            font=("Segoe UI", 14, "bold"),
            command=lambda: self._mostrar_ayuda_modal(clave_ayuda)
        )
        btn.pack(side="left", padx=(10, 0), pady=2) # Pegado al título
        
        # Etiqueta "Ayuda" opcional al lado
        ctk.CTkLabel(frame, text="Ayuda", font=("Segoe UI", 10), text_color="gray").pack(side="left", padx=5)
            
    # ================================================================
    #                  FUNCIONALIDAD DE BÚSQUEDA (ACTUALIZADA)
    # ================================================================
    
    def buscar_herramienta(self):
        """Búsqueda inteligente para todas las herramientas."""
        consulta_original = self.search_var.get().strip()
        consulta = unicodedata.normalize('NFD', consulta_original).encode('ascii', 'ignore').decode('utf-8').lower()
        if not consulta:
            return

        # --- Diccionario de herramientas ACTUALIZADO ---
        herramientas = {
            "gauss": lambda: self.preparar_matriz_unica("Gauss-Jordan"),
            "jordan": lambda: self.preparar_matriz_unica("Gauss-Jordan"),
            "eliminacion": lambda: self.preparar_matriz_unica("Eliminacion"),
            "filas": lambda: self.preparar_matriz_unica("Eliminacion"),
            "cramer": self.preparar_cramer,
            "homogeneo": self.preparar_matriz_homogeneo,
            "suma": self.preparar_matrices_operaciones,
            "resta": self.preparar_matrices_operaciones,
            "multiplicacion": self.preparar_matrices_operaciones,
            "operaciones": self.preparar_matrices_operaciones,
            "transpuesta": self.preparar_matriz_transpuesta,
            "traspuesta": self.preparar_matriz_transpuesta,
            "inversa": self.preparar_inversa_matriz,
            "determinante": self.preparar_determinante,
            "independencia": self.preparar_vectores_independencia,
            "linealidad": self.preparar_linealidad,
            "biseccion": self._mostrar_vista_biseccion,
            "falsa posicion": self._mostrar_vista_falsa_posicion,
            "newton": self._mostrar_vista_newton_raphson,
            "raphson": self._mostrar_vista_newton_raphson,
            "secante": self._mostrar_vista_secante,
            "raiz": self._mostrar_vista_biseccion,
            "cerrar": self.destroy,
            "salir": self.destroy
        }

        # --- Buscar coincidencias ---
        for palabra, funcion in herramientas.items():
            if palabra in consulta and funcion:
                funcion()
                self.suggestion_box.place_forget()
                return

        # Búsqueda por similitud
        claves_sugeridas = self._obtener_lista_sugerencias()
        mejor_coincidencia = difflib.get_close_matches(consulta_original, claves_sugeridas, n=1, cutoff=0.6)
        
        if mejor_coincidencia and mejor_coincidencia[0] != "Cerrar Aplicación":
            if messagebox.askyesno("Sugerencia", f"No se encontró '{consulta_original}'.\n¿Quisiste decir '{mejor_coincidencia[0]}'?"):
                self.search_var.set(mejor_coincidencia[0])
                self.buscar_herramienta()
                return

        messagebox.showinfo("Sin resultados", f"No se encontró ninguna herramienta que coincida con '{consulta_original}'.")

    def _obtener_lista_sugerencias(self):
        """Helper para obtener la lista de herramientas para el autocompletado."""
        return [
            "Gauss-Jordan", "Eliminación de Filas", "Método de Cramer",
            "Sistema Homogéneo", "Suma y Multiplicación", "Transpuesta",
            "Inversa", "Determinante", "Independencia Lineal",
            "Probar Linealidad", "Método de Bisección",
            "Método Falsa Posición", "Método Newton-Raphson",
            "Método de la Secante", "Cerrar Aplicación"
        ]

    def _actualizar_sugerencias(self):
        """Actualiza las sugerencias de autocompletado en tiempo real."""
        texto = self.search_var.get().lower()
        sugerencias = []
        herramientas = self._obtener_lista_sugerencias()

        if texto:
            sugerencias = [h for h in herramientas if texto in h.lower()]

        self.suggestion_box.delete(0, END)
        if sugerencias:
            for item in sugerencias:
                self.suggestion_box.insert(END, item)
            
            try:
                widget = self.focus_get()
                if widget:
                    x = widget.winfo_rootx() - self.winfo_rootx()
                    y = widget.winfo_rooty() - self.winfo_rooty() + widget.winfo_height()
                    self.suggestion_box.place(x=x, y=y, width=widget.winfo_width())
                    self.suggestion_box.lift()
                    self.suggestion_box.config(height=min(len(sugerencias), 5))
            except TclError:
                pass # El widget puede ser destruido durante el tecleo
        else:
            self.suggestion_box.place_forget()

    def _mover_seleccion(self, direccion):
        """Permite navegar con flechas ↑ y ↓ dentro del Listbox."""
        size = self.suggestion_box.size()
        if size == 0: return
        seleccion = self.suggestion_box.curselection()
        if not seleccion:
            index = 0 if direccion == "down" else size - 1
        else:
            index = (seleccion[0] + (1 if direccion == "down" else -1)) % size
        self.suggestion_box.selection_clear(0, END)
        self.suggestion_box.selection_set(index)
        self.suggestion_box.activate(index)

    def _confirmar_sugerencia(self):
        """Inserta la sugerencia seleccionada y ejecuta la búsqueda."""
        seleccion = self.suggestion_box.curselection()
        if seleccion:
            texto = self.suggestion_box.get(seleccion[0])
            self.search_var.set(texto)
        self.suggestion_box.place_forget()
        self.buscar_herramienta()

    # ================================================================
    #      SIDEBAR DE NAVEGACION (Acordeón)
    # ================================================================
    def _construir_sidebar(self):
        """Sidebar scrollable con acordeones colapsables y selección visual."""

        def crear_boton_nav(parent, texto, comando, icono="•", hover_color=None):
            hover_color = hover_color or self.COLOR_PRIMARY
            
            # Definimos el botón (aún sin comando final)
            btn = ctk.CTkButton(
                parent, 
                text=f" {icono}   {texto}", 
                font=("Segoe UI", 11), 
                text_color=self.COLOR_TEXT,
                fg_color="transparent", 
                hover_color=hover_color,
                anchor="w", 
                height=44
            )
            
            # Función interna para manejar el clic y el cambio visual
            def on_click():
                # 1. Resetear el botón anterior (si existe)
                if self.btn_seleccionado is not None:
                    try:
                        self.btn_seleccionado.configure(fg_color="transparent", text_color=self.COLOR_TEXT)
                    except: 
                        pass # Por si el botón anterior fue destruido
                
                # 2. Marcar el nuevo botón como seleccionado
                # Usamos un gris claro de fondo y el color primario (azul) para el texto
                btn.configure(fg_color=self.COLOR_LIGHT, text_color=self.COLOR_PRIMARY)
                self.btn_seleccionado = btn
                
                # 3. Ejecutar la función real (cambiar de pantalla)
                comando()

            # Asignamos la función visual al comando del botón
            btn.configure(command=on_click)
            btn.pack(fill="x", padx=15, pady=3)
            return btn

        def crear_acordeon(parent, titulo, items, empezar_abierto=False):
            acordeon = ctk.CTkFrame(parent, fg_color="transparent")
            acordeon.pack(fill="x", pady=(10, 0))

            header_frame = ctk.CTkFrame(acordeon, fg_color="#2c2c2c", height=35, corner_radius=4, cursor="hand2")
            header_frame.pack(fill="x", padx=15)
            header_frame.pack_propagate(False)

            icono_texto = "▲" if empezar_abierto else "▼"
            icon = ctk.CTkLabel(header_frame, text=icono_texto, text_color=self.COLOR_PRIMARY, font=("Segoe UI", 10))
            icon.pack(side="right", padx=10)

            lbl_titulo = ctk.CTkLabel(header_frame, text=titulo, font=("Segoe UI", 9, "bold"), text_color=self.COLOR_SUB)
            lbl_titulo.pack(side="left", fill="x", expand=True, padx=15)

            contenido = ctk.CTkFrame(acordeon, fg_color="transparent")
            if empezar_abierto:
                contenido.pack(fill="x", pady=(5,0))
            
            abierto = BooleanVar(value=empezar_abierto)

            def toggle(event=None):
                if abierto.get():
                    contenido.pack_forget()
                    icon.configure(text="▼")
                    abierto.set(False)
                else:
                    contenido.pack(fill="x", pady=(5,0))
                    icon.configure(text="▲")
                    abierto.set(True)

            widgets_clickeables = [header_frame, lbl_titulo, icon]
            def on_enter(e): header_frame.configure(fg_color=self.COLOR_LIGHT)
            def on_leave(e): header_frame.configure(fg_color="#2c2c2c")
            for w in widgets_clickeables:
                w.bind("<Button-1>", toggle)
                w.bind("<Enter>", on_enter)
                w.bind("<Leave>", on_leave)

            for texto, comando, icono_btn in items:
                crear_boton_nav(contenido, texto, comando, icono_btn)

        # --- Construyendo el Sidebar ---
        
        # Espaciador superior
        ctk.CTkFrame(self.sidebar, fg_color="transparent", height=20).pack()

        # Botón Inicio
        crear_boton_nav(self.sidebar, "Inicio", self.vista_menu, "🏠")

        # --- CAMBIO AQUÍ: empezar_abierto=False ---
        crear_acordeon(self.sidebar, "SISTEMAS LINEALES", [
            ("Gauss-Jordan", lambda: self.preparar_matriz_unica("Gauss-Jordan"), "⚡"),
            ("Eliminación de Filas", lambda: self.preparar_matriz_unica("Eliminacion"), "🔍"),
            ("Método de Cramer", self.preparar_cramer, "🧮"),
            ("Sistema Homogéneo", self.preparar_matriz_homogeneo, "⚖️"),
        ], empezar_abierto=False) # <--- AHORA ESTÁ CERRADO AL INICIO

        crear_acordeon(self.sidebar, "OPERACIONES MATRICIALES", [
            ("Suma y Multiplicación", self.preparar_matrices_operaciones, "➕"),
            ("Transpuesta", self.preparar_matriz_transpuesta, "🔄"),
            ("Inversa", self.preparar_inversa_matriz, "🔺"),
            ("Determinantes", self.preparar_determinante, "📐"),
        ])

        crear_acordeon(self.sidebar, "VECTORES Y TRANSFORMACIONES", [
            ("Independencia Lineal", self.preparar_vectores_independencia, "📊"),
            ("Probar Linealidad", self.preparar_linealidad, "📈"),
        ])
        
        crear_acordeon(self.sidebar, "MÉTODOS NUMÉRICOS", [
            ("Método de Bisección", self._mostrar_vista_biseccion, "📉"),
            ("Método Falsa Posición", self._mostrar_vista_falsa_posicion, "📈"),
            ("Método Newton-Raphson", self._mostrar_vista_newton_raphson, "⚡"),
            ("Método de la Secante", self._mostrar_vista_secante, "📐")
        ])
        
        ctk.CTkFrame(self.sidebar, fg_color="#303030", height=1).pack(fill="x", pady=(15, 10))
        crear_boton_nav(self.sidebar, "Cerrar Aplicación", self.destroy, "🚪", hover_color=self.COLOR_DANGER)
        
        # Pie de página
        ctk.CTkLabel(self.sidebar, text="v2.3 Final • Proyecto Académico",
                       text_color="#7f7f7f", font=("Segoe UI", 8)).pack(side="bottom", pady=(10, 10))

    # ================================================================
    #               UTILIDADES VISUALES (ESTANDARIZADAS)
    # ================================================================
    def clear_content(self):
        """Limpia todo el contenido del area central scrollable."""
        for w in self.content_scrollable.winfo_children():
            w.destroy()
        return self.content_scrollable

    def card(self, parent=None, **kwargs):
        """Crea una tarjeta CTk moderna."""
        parent = parent or self.content_scrollable
        frame = ctk.CTkFrame(
            parent,
            fg_color=self.COLOR_CARD,
            corner_radius=10,
            border_width=1,
            border_color=self.COLOR_LIGHT,
            **kwargs
        )
        frame.pack(padx=20, pady=10, fill="x")
        return frame

    def grid_inputs(self, parent, filas, columnas, width=None):
        """
        Crea una cuadrícula de entradas con estilo normalizado, más grande y espaciado.
        """
        entradas = []
        g = ctk.CTkFrame(parent, fg_color="transparent")
        g.pack(pady=10) # Espacio externo alrededor de toda la cuadrícula
        
        # Ancho fijo en píxeles para uniformidad (aprox 65px)
        ancho_celda = 65 
        
        for i in range(filas):
            row = []
            for j in range(columnas):
                e = ctk.CTkEntry(
                    g, 
                    width=ancho_celda, 
                    height=35,             # Hacemos la caja más alta
                    justify="center",
                    font=("Consolas", 14), # Letra más grande y legible
                    fg_color=self.COLOR_LIGHT,
                    text_color=self.COLOR_TEXT,
                    border_color="#555555",
                    border_width=1
                )
                # padx/pady aquí separan cada celda individualmente
                e.grid(row=i, column=j, padx=6, pady=6) 
                row.append(e)
            entradas.append(row)
        return entradas
    
    # ================================================================
    #  NUEVOS COMPONENTES DE RESULTADOS (CON PADDING NORMALIZADO)
    # ================================================================

    def crear_caja_matriz(self, parent, texto_matriz):
        """
        Crea un contenedor gris con la matriz dentro, pero con BUEN ESPACIADO interno
        para que los corchetes no toquen los bordes.
        """
        # 1. El marco (Fondo gris)
        frame = ctk.CTkFrame(parent, fg_color=self.COLOR_LIGHT, corner_radius=6)
        frame.pack(fill="x", padx=15, pady=10)

        # 2. La etiqueta (Texto) - Aquí aplicamos el padding interno (padx/pady)
        label = ctk.CTkLabel(
            frame, 
            text=texto_matriz, 
            font=("Consolas", 14), # Fuente monoespaciada un poco más grande
            justify="left",
            text_color=self.COLOR_PRIMARY
        )
        # IMPORTANTE: Este padx/pady es el que separa el texto del borde gris
        label.pack(padx=20, pady=15, anchor="w") 
        return frame

    def crear_caja_pasos(self, parent, texto_pasos):
        """
        Crea una caja de texto para los pasos (scrollable) con padding interno real.
        """
        # Usamos un frame externo para el borde si quisiéramos, pero CTkTextbox ya tiene borde.
        # El truco para el padding interno en CTkTextbox es configurar el widget subyacente.
        
        box = ctk.CTkTextbox(
            parent, 
            height=200, 
            font=("Consolas", 12), 
            fg_color="#1a1a1a", 
            text_color="#e0e0e0",
            border_width=0,
            corner_radius=6
        )
        box.pack(fill="x", padx=15, pady=10)
        
        # Configuración AVANZADA: Padding interno real del widget de texto
        # Esto separa el texto del borde negro de la caja
        box._textbox.configure(padx=15, pady=15) 
        
        box.insert("0.0", texto_pasos)
        box.configure(state="disabled") # Hacerlo de solo lectura
        return box

    def mostrar_conclusion_estilizada(self, parent, titulo, texto, tipo="info"):
        """
        Crea la tarjeta de conclusión estilo ALERTA (Fondo color + Borde brillante).
        """
        if tipo == "exito":
            bg, border, text_c, icon = self.STYLE_SUCCESS_BG, self.STYLE_SUCCESS_BORDER, self.STYLE_SUCCESS_TEXT, "✅"
        elif tipo == "error":
            bg, border, text_c, icon = self.STYLE_ERROR_BG, self.STYLE_ERROR_BORDER, self.STYLE_ERROR_TEXT, "❌"
        else: # info
            bg, border, text_c, icon = self.STYLE_INFO_BG, self.STYLE_INFO_BORDER, self.STYLE_INFO_TEXT, "ℹ️"

        frame = ctk.CTkFrame(parent, fg_color=bg, corner_radius=8, border_width=2, border_color=border)
        frame.pack(padx=15, pady=(20, 10), fill="x") # Un poco más de margen arriba

        # Título
        ctk.CTkLabel(frame, text=f"{icon} {titulo}", font=("Segoe UI", 15, "bold"), text_color=border, anchor="w").pack(fill="x", padx=20, pady=(15, 5))

        # Texto
        ctk.CTkLabel(frame, text=texto, font=("Consolas", 13), text_color=text_c, justify="left", anchor="w").pack(fill="x", padx=20, pady=(0, 15))
        
    # ================================================================
    #               MENU PRINCIPAL (ESTANDARIZADO)
    # ================================================================
    def vista_menu(self):
        """Pantalla inicial con tarjetas CTk."""
        content = self.clear_content()
        
        header_frame = ctk.CTkFrame(content, fg_color="transparent")
        header_frame.pack(fill="x", padx=22, pady=(25, 15))
        ctk.CTkLabel(header_frame, text="Panel Principal", text_color=self.COLOR_PRIMARY,
                     font=("Segoe UI", 28, "bold")).pack(anchor="w", pady=(0, 4))
        sub_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        sub_frame.pack(anchor="w", fill="x")
        ctk.CTkLabel(sub_frame,
                     text="Selecciona una opción en la barra lateral o desde las tarjetas inferiores",
                     text_color=self.COLOR_SUB, font=("Segoe UI", 11)).pack(side="left")

        cards = [
            ("Método Gauss-Jordan", "Resuelve sistemas y muestra pasos detallados", "⚡",
             lambda: self.preparar_matriz_unica("Gauss-Jordan")),
            ("Eliminación de Filas", "Aplica transformaciones elementales a matrices", "🔍",
             lambda: self.preparar_matriz_unica("Eliminacion")),
            ("Suma y Multiplicación", "Opera entre dos matrices con validación dimensional", "➕",
             self.preparar_matrices_operaciones),
            ("Independencia Lineal", "Analiza vectores y determina su independencia", "📊",
             self.preparar_vectores_independencia),
            ("Transpuesta de Matriz", "Calcula la transpuesta y muestra el proceso", "🔄",
             self.preparar_matriz_transpuesta),
            ("Sistema Homogéneo", "Resuelve sistemas Ax=0 con solución paramétrica", "⚖️",
             self.preparar_matriz_homogeneo),
        ]

        columns_frame = ctk.CTkFrame(content, fg_color="transparent")
        columns_frame.pack(fill="both", expand=True, padx=12, pady=10)
        columns_frame.columnconfigure(0, weight=1)
        columns_frame.columnconfigure(1, weight=1)

        for i, (titulo, desc, icono, comando) in enumerate(cards):
            col = i % 2
            c = ctk.CTkFrame(columns_frame, fg_color=self.COLOR_CARD, corner_radius=10, border_width=1, border_color=self.COLOR_LIGHT)
            c.grid(row=i//2, column=col, padx=8, pady=8, sticky="nsew")
            
            card_header = ctk.CTkFrame(c, fg_color="transparent")
            card_header.pack(fill="x", padx=15, pady=(12, 8))
            icon_label = ctk.CTkLabel(card_header, text=icono, text_color=self.COLOR_PRIMARY, font=("Segoe UI", 20))
            icon_label.pack(side="left", padx=(0, 10))
            
            title_frame = ctk.CTkFrame(card_header, fg_color="transparent")
            title_frame.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(title_frame, text=titulo, font=("Segoe UI", 14, "bold"), text_color=self.COLOR_TEXT).pack(anchor="w")
            ctk.CTkLabel(title_frame, text=desc, text_color=self.COLOR_SUB, font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))
            
            btn_frame = ctk.CTkFrame(c, fg_color="transparent")
            btn_frame.pack(fill="x", padx=15, pady=(8, 12))
            ctk.CTkButton(
                btn_frame, text="Abrir herramienta", fg_color=self.COLOR_PRIMARY,
                text_color="black", hover_color="#33D1FF",
                font=("Segoe UI", 11, "bold"), command=comando
            ).pack(side="right")
        
        footer_card = ctk.CTkFrame(content, fg_color="transparent") 
        footer_card.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(footer_card, 
                     text="💡 Tip: Usa el menú lateral para acceder a todas las herramientas disponibles",
                     text_color=self.COLOR_SUB, font=("Segoe UI", 10, "italic")).pack(side="left")
        
    # ================================================================
    #               METODOS DE MATRICES (ESTANDARIZADOS)
    # ================================================================

    
    # --- 1. Gauss-Jordan / Eliminación de Filas ---
    
    def preparar_matriz_unica(self, metodo):
        """Paso 1: Pedir dimensiones para Gauss, Eliminación."""
        self.metodo_actual = metodo
        content = self.clear_content()

        ctk.CTkLabel(content, text=f"Método: {metodo}", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensiones de la matriz aumentada (m x n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))

        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)

        ctk.CTkLabel(f, text="Filas (m):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_filas = ctk.CTkEntry(
            f, width=100, font=("Segoe UI", 13), justify="center",
            fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a"
        )
        self.entrada_filas.grid(row=0, column=1, padx=10)

        ctk.CTkLabel(f, text="Columnas (n):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=2, padx=10)
        self.entrada_columnas = ctk.CTkEntry(
            f, width=100, font=("Segoe UI", 13), justify="center",
            fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a"
        )
        self.entrada_columnas.grid(row=0, column=3, padx=10)

        ctk.CTkButton(
            c, text="Crear Matriz", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF",
            command=self.crear_interfaz_matriz_unica
        ).pack(anchor="center", pady=(20, 10))

    def crear_interfaz_matriz_unica(self):
        """Paso 2: Crear cuadrícula para Gauss, Eliminación."""
        try:
            filas = int(self.entrada_filas.get())
            columnas = int(self.entrada_columnas.get())
            if filas <= 0 or columnas <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese valores validos para filas y columnas.")
            return

        content = self.clear_content()
        ctk.CTkLabel(content, text="Ingrese los valores de la matriz aumentada", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        self.entradas_matriz = self.grid_inputs(c, filas, columnas)
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Resolver Sistema", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_sistema).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=lambda: self.preparar_matriz_unica(self.metodo_actual)).pack(side="left")

    def resolver_sistema(self):
        """Paso 3: Leer datos, llamar a la lógica (Gauss/Eliminación) y mostrar."""
        try:
            datos = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz]
        except ValueError as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return

        if self.metodo_actual == "Gauss-Jordan":
            resultados = resolver_gauss_jordan(datos)
            self.mostrar_resultados_gauss_jordan(resultados, datos)
        else:
            resultados = resolver_eliminacion_filas(datos)
            self.mostrar_resultados_eliminacion(resultados)

    def mostrar_resultados_eliminacion(self, resultados):
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Eliminación de Filas", font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)
        
        c_pasos = self.card(content)
        ctk.CTkLabel(c_pasos, text="Proceso paso a paso:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10, 0))
        self.crear_caja_pasos(c_pasos, "\n".join(resultados["pasos"]))

        ctk.CTkLabel(content, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
        tipo = resultados['tipo_solucion']
        
        if tipo == "Única":
            self.mostrar_conclusion_estilizada(content, "Solución Única", "\n".join(f"x{i+1} = {v}" for i, v in enumerate(resultados['solucion'])), "exito")
        elif tipo == "Infinita":
            self.mostrar_conclusion_estilizada(content, "Infinitas Soluciones", "El sistema tiene infinitas soluciones.", "info")
        else:
            self.mostrar_conclusion_estilizada(content, "Sistema Inconsistente", "El sistema no tiene solución.", "error")
            
        ctk.CTkButton(content, text="Volver", command=lambda: self.preparar_matriz_unica("Eliminacion"), fg_color=self.COLOR_DANGER).pack(pady=20)
        
        
    def mostrar_resultados_gauss_jordan(self, resultados, matriz_original):
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Gauss-Jordan", font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)

        # Matriz Original
        c_orig = self.card(content)
        ctk.CTkLabel(c_orig, text="Matriz Original:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10, 0))
        self.crear_caja_matriz(c_orig, matriz_a_string(matriz_original, True))

        # Pasos
        c_pasos = self.card(content)
        ctk.CTkLabel(c_pasos, text="Proceso de resolución:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10, 0))
        self.crear_caja_pasos(c_pasos, "\n".join(resultados["pasos"]))

        # Conclusión
        ctk.CTkLabel(content, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
        tipo = resultados['tipo_solucion']
        
        if tipo == "Única":
            titulo = "Solución Única"
            texto = "El sistema es consistente.\n\n" + "\n".join(f"x{i+1} = {v}" for i, v in enumerate(resultados['solucion']))
            self.mostrar_conclusion_estilizada(content, titulo, texto, "exito")
        elif tipo == "Infinita":
            titulo = "Infinitas Soluciones"
            texto = f"El sistema es dependiente.\nVariables libres: {', '.join(resultados['variables_libres'])}"
            self.mostrar_conclusion_estilizada(content, titulo, texto, "info")
        else:
            titulo = "Sistema Inconsistente"
            texto = "No existe solución. Se encontró una contradicción."
            self.mostrar_conclusion_estilizada(content, titulo, texto, "error")

        # Botones
        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(pady=20)
        ctk.CTkButton(btn_frame, text="Resolver otro", command=lambda: self.preparar_matriz_unica("Gauss-Jordan"), fg_color=self.COLOR_PRIMARY, text_color="black").pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Volver al Inicio", command=self.vista_menu, fg_color=self.COLOR_DANGER).pack(side="left", padx=10)
    # --- 2. Sistema Homogéneo ---

    def preparar_matriz_homogeneo(self):
        """Paso 1: Pedir dimensiones para Sistema Homogéneo."""
        self.metodo_actual = "Sistema Homogeneo"
        content = self.clear_content()
        ctk.CTkLabel(content, text="Sistema Homogeneo (Ax = 0)", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensiones de la matriz de coeficientes (m x n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="Filas (ecuaciones):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_filas = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_filas.grid(row=0, column=1, padx=10)
        ctk.CTkLabel(f, text="Columnas (variables):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=2, padx=10)
        self.entrada_columnas = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_columnas.grid(row=0, column=3, padx=10)
        ctk.CTkButton(c, text="Crear Matriz", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_matriz_homogeneo).pack(anchor="center", pady=(20, 10))

    def crear_interfaz_matriz_homogeneo(self):
        """Paso 2: Crear cuadrícula para Sistema Homogéneo."""
        try:
            filas = int(self.entrada_filas.get())
            columnas = int(self.entrada_columnas.get())
            if filas <= 0 or columnas <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese valores validos para filas y columnas.")
            return

        content = self.clear_content()
        ctk.CTkLabel(content, text="Ingrese los coeficientes de la matriz (Ax = 0)", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        self.entradas_matriz = self.grid_inputs(c, filas, columnas)
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Resolver Sistema Homogeneo", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_sistema_homogeneo_visual).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_matriz_homogeneo).pack(side="left")

    def resolver_sistema_homogeneo_visual(self):
        """Paso 3: Leer datos, llamar a la lógica (Homogéneo) y mostrar."""
        try:
            matriz_coef = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz]
        except ValueError as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return
        
        matriz_aumentada = [fila + [0.0] for fila in matriz_coef]
        resultados = resolver_sistema_homogeneo(matriz_aumentada)
        self.mostrar_resultados_homogeneo(resultados, matriz_coef)
        
    def mostrar_resultados_homogeneo(self, resultados, matriz_original):
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Sistema Homogéneo", font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)
        
        c_orig = self.card(content)
        ctk.CTkLabel(c_orig, text="Matriz de Coeficientes:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10, 0))
        self.crear_caja_matriz(c_orig, matriz_a_string(matriz_original))

        c_pasos = self.card(content)
        ctk.CTkLabel(c_pasos, text="Proceso de reducción:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10, 0))
        self.crear_caja_pasos(c_pasos, "\n".join(resultados["pasos"]))

        ctk.CTkLabel(content, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
        if resultados["tipo_solucion"] == "Única (trivial)":
            self.mostrar_conclusion_estilizada(content, "Solución Trivial", "x = 0 (Todas las variables son cero).", "exito")
        else:
            texto = f"Variables libres: {', '.join(resultados['variables_libres'])}\n\nSolución Paramétrica:\n"
            for i, vec in enumerate(resultados["solucion_parametrica"]):
                t = resultados["parametros"][i]
                texto += f"• Para parámetro {t}:\n"
                for idx, coef in enumerate(vec):
                    if not es_casi_cero(coef):
                        val_str = formatea_num(coef)
                        if val_str == "1": linea = f"   x{idx+1} = {t}"
                        elif val_str == "-1": linea = f"   x{idx+1} = -{t}"
                        else: linea = f"   x{idx+1} = {val_str}{t}"
                        texto += linea + "\n"
            self.mostrar_conclusion_estilizada(content, "Infinitas Soluciones", texto, "info")

        ctk.CTkButton(content, text="Volver", command=self.preparar_matriz_homogeneo, fg_color=self.COLOR_DANGER).pack(pady=20)
        
        
    # --- 3. Transpuesta ---
    
    def preparar_matriz_transpuesta(self):
        """Paso 1: Pedir dimensiones para Transpuesta."""
        content = self.clear_content()
        ctk.CTkLabel(content, text="Transpuesta de una Matriz", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensiones de la matriz (m x n)", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="Filas:", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_filas_t = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_filas_t.grid(row=0, column=1, padx=10)
        ctk.CTkLabel(f, text="Columnas:", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=2, padx=10)
        self.entrada_columnas_t = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_columnas_t.grid(row=0, column=3, padx=10)
        ctk.CTkButton(c, text="Crear Matriz", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_matriz_transpuesta).pack(anchor="center", pady=(20, 10))

    def crear_interfaz_matriz_transpuesta(self):
        """Paso 2: Crear cuadrícula para Transpuesta."""
        try:
            filas = int(self.entrada_filas_t.get())
            cols = int(self.entrada_columnas_t.get())
            if filas <= 0 or cols <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese numeros enteros positivos.")
            return
        content = self.clear_content()
        ctk.CTkLabel(content, text="Valores de la Matriz", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        self.entradas_matriz_t = self.grid_inputs(c, filas, cols)
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Calcular Transpuesta", fg_color=self.COLOR_ACCENT, text_color="black", hover_color="#FF9F5E", command=self.resolver_transpuesta).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_matriz_transpuesta).pack(side="left")

    def resolver_transpuesta(self):
        """Paso 3: Leer datos, llamar a la lógica (Transpuesta) y mostrar."""
        try:
            matriz = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz_t]
        except ValueError as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return
        resultado = calcular_operaciones_matrices(matriz, None, "transpuesta")
        self.mostrar_resultado_transpuesta(matriz, resultado)

    def mostrar_resultado_transpuesta(self, matriz, resultado):
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Transpuesta", font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)

        c_orig = self.card(content)
        ctk.CTkLabel(c_orig, text="Matriz Original:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_matriz(c_orig, matriz_a_string(matriz))
        
        c_pasos = self.card(content)
        ctk.CTkLabel(c_pasos, text="Proceso:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_pasos(c_pasos, "\n".join(resultado["pasos"]))

        ctk.CTkLabel(content, text="Resultado Final", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
        if resultado.get("error"):
            self.mostrar_conclusion_estilizada(content, "Error", resultado["error"], "error")
        else:
            self.mostrar_conclusion_estilizada(content, "Matriz Transpuesta", matriz_a_string(resultado["resultado"]), "exito")

        ctk.CTkButton(content, text="Volver", command=self.preparar_matriz_transpuesta, fg_color=self.COLOR_DANGER).pack(pady=20)

   # ================================================================
    #   4. Operaciones Dinámicas (Suma, Mult y Distributiva)
    # ================================================================
    def preparar_matrices_operaciones(self):
        """Paso 1: Configuración inicial."""
        self.metodo_actual = "Operaciones"
        self.matrices_dinamicas = []
        
        content = self.clear_content()
        
        # --- CAMBIO: Volvemos al título normal sin botón ---
        ctk.CTkLabel(content, text="Operaciones Matriciales", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        # ---------------------------------------------------

        c = self.card(content)
        ctk.CTkLabel(c, text="Configuración", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 5))
        
        # Selección de Operación
        f_op = ctk.CTkFrame(c, fg_color="transparent")
        f_op.pack(pady=5)
        ctk.CTkLabel(f_op, text="Modo:", font=("Segoe UI", 13)).pack(side="left", padx=10)
        
        self.combo_operacion = ctk.CTkComboBox(
            f_op, 
            values=["Suma / Resta", "Multiplicación"], 
            state="readonly", 
            width=160
        )
        self.combo_operacion.pack(side="left", padx=10)
        self.combo_operacion.set("Suma / Resta") 

        # Dimensiones
        ctk.CTkLabel(c, text="Dimensiones Matriz A (m x n)", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="center", pady=(15, 5))
        f_dim = ctk.CTkFrame(c, fg_color="transparent")
        f_dim.pack(pady=5)
        
        ctk.CTkLabel(f_dim, text="Filas:", font=("Segoe UI", 13)).grid(row=0, column=0, padx=5)
        self.entrada_filas_din = ctk.CTkEntry(f_dim, width=60, justify="center")
        self.entrada_filas_din.grid(row=0, column=1, padx=5)
        self.entrada_filas_din.insert(0, "2")
        
        ctk.CTkLabel(f_dim, text="Columnas:", font=("Segoe UI", 13)).grid(row=0, column=2, padx=5)
        self.entrada_cols_din = ctk.CTkEntry(f_dim, width=60, justify="center")
        self.entrada_cols_din.grid(row=0, column=3, padx=5)
        self.entrada_cols_din.insert(0, "2")

        ctk.CTkButton(c, text="Comenzar", fg_color=self.COLOR_PRIMARY, text_color="black", command=self.iniciar_workspace_operaciones).pack(pady=20)

    def iniciar_workspace_operaciones(self):
        """Paso 2: Crea el área de trabajo."""
        try:
            filas = int(self.entrada_filas_din.get())
            cols = int(self.entrada_cols_din.get())
            if filas <= 0 or cols <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Dimensiones inválidas.")
            return

        self.modo_op = self.combo_operacion.get()
        self.next_rows = filas
        self.next_cols = cols
        
        content = self.clear_content()
        titulo = f"Modo: {self.modo_op}"
        
        # --- CAMBIO: Título normal sin ayuda ---
        ctk.CTkLabel(content, text=titulo, font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        # ---------------------------------------
        
        self.area_matrices = ctk.CTkFrame(content, fg_color="transparent")
        self.area_matrices.pack(fill="both", expand=True, padx=10)
        
        self.frame_controles = ctk.CTkFrame(content, fg_color=self.COLOR_CARD, height=60)
        self.frame_controles.pack(fill="x", side="bottom", padx=20, pady=20)
        
        if self.modo_op == "Ley Distributiva":
            ctk.CTkButton(self.frame_controles, text="Verificar Propiedad", fg_color=self.COLOR_ACCENT, text_color="black", command=self.resolver_operaciones_dinamicas).pack(side="right", padx=20, pady=10)
            self.agregar_matriz_dinamica(override_name="Matriz A")
            self.agregar_matriz_dinamica(override_name="Vector u")
            self.agregar_matriz_dinamica(override_name="Vector v")
        else:
            ctk.CTkButton(self.frame_controles, text="+ Agregar Matriz", fg_color=self.COLOR_ACCENT, text_color="black", command=self.agregar_matriz_dinamica).pack(side="left", padx=20, pady=10)
            ctk.CTkButton(self.frame_controles, text="Calcular Total", fg_color=self.COLOR_PRIMARY, text_color="black", command=self.resolver_operaciones_dinamicas).pack(side="right", padx=20, pady=10)
            self.agregar_matriz_dinamica(inicial=True)
            
        ctk.CTkButton(self.frame_controles, text="Reiniciar", fg_color=self.COLOR_DANGER, width=80, command=self.preparar_matrices_operaciones).pack(side="right", padx=5)

    def agregar_matriz_dinamica(self, inicial=False, override_name=None):
        """Añade una matriz con interfaz mejorada para dimensiones."""
        
        filas_actuales = self.next_rows
        cols_actuales = self.next_cols
        nombre = f"Matriz {len(self.matrices_dinamicas) + 1}"
        
        # Lógica especial para Distributiva
        if self.modo_op == "Ley Distributiva":
            if override_name == "Vector u" or override_name == "Vector v":
                filas_actuales = self.next_cols 
                cols_actuales = 1
            nombre = override_name or nombre
            
        elif not inicial and self.modo_op == "Multiplicación":
            # --- AQUÍ ESTÁ EL CAMBIO ---
            # Llamamos a nuestra ventana personalizada con dos cuadrículas
            cols_nuevas = self._pedir_dimensiones_custom(self.next_cols)
            
            if cols_nuevas is None: return # Si el usuario canceló o cerró
            
            filas_actuales = self.next_cols
            cols_actuales = cols_nuevas
            
            # Actualizamos para la siguiente
            self.next_rows = filas_actuales
            self.next_cols = cols_actuales

        # Crear el contenedor (Tarjeta)
        frame_mat = ctk.CTkFrame(self.area_matrices, fg_color=self.COLOR_CARD, border_width=1, border_color="#444")
        frame_mat.pack(fill="x", pady=5, padx=5)
        
        # Cabecera de la matriz
        head = ctk.CTkFrame(frame_mat, fg_color="transparent")
        head.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(head, text=f"{nombre} ({filas_actuales}x{cols_actuales})", font=("Segoe UI", 12, "bold"), text_color=self.COLOR_PRIMARY).pack(side="left")

        # Escalar a la DERECHA
        entry_scalar = None
        if self.modo_op != "Ley Distributiva":
            f_esc = ctk.CTkFrame(head, fg_color="transparent")
            f_esc.pack(side="right") 
            ctk.CTkLabel(f_esc, text="Escalar (k):", font=("Segoe UI", 12)).pack(side="left", padx=(0, 5))
            entry_scalar = ctk.CTkEntry(f_esc, width=60, justify="center")
            entry_scalar.insert(0, "1")
            entry_scalar.pack(side="left")

        # Grilla de entradas
        grid_entries = self.grid_inputs(frame_mat, filas_actuales, cols_actuales)
        
        self.matrices_dinamicas.append({
            "grid": grid_entries,
            "scalar": entry_scalar,
            "filas": filas_actuales, 
            "cols": cols_actuales
        })

    def resolver_operaciones_dinamicas(self):
        """Decide qué lógica usar según el modo."""
        lista_datos = []
        try:
            for item in self.matrices_dinamicas:
                k = convertir_valor(item['scalar'].get()) if item['scalar'] else 1.0
                m = [[convertir_valor(e.get()) for e in fila] for fila in item['grid']]
                lista_datos.append({'matriz': m, 'escalar': k})
        except ValueError:
            messagebox.showerror("Error", "Revise los valores ingresados.")
            return

        # RUTEO DE LÓGICA
        if self.modo_op == "Ley Distributiva":
            resultado = verificar_distributividad(lista_datos) # Llama a la nueva lógica
        else:
            tipo = "Suma" if "Suma" in self.modo_op else "Multiplicacion"
            resultado = resolver_operaciones_cadena(lista_datos, tipo) # Lógica anterior
        
        if "error" in resultado:
            messagebox.showerror("Error", resultado["error"])
        else:
            self.mostrar_resultado_operaciones_dinamicas(resultado)
            
    def mostrar_resultado_operaciones_dinamicas(self, resultado_data):
        # ... (Este método déjalo igual que en mi respuesta anterior, es compatible)
        # Solo asegúrate de copiarlo si lo borraste.
        content = self.clear_content()
        # ... (resto del código de mostrar resultado) ...
        # (Si necesitas el código completo de este método pídemelo, pero es el mismo de antes)
        # Solo una pequeña mejora para el título:
        titulo = "Verificación Completa" if self.modo_op == "Ley Distributiva" else "Resultado Final"
        
        ctk.CTkLabel(content, text=titulo, font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)
        c_pasos = self.card(content)
        self.crear_caja_pasos(c_pasos, "\n".join(resultado_data["pasos"]))
        
        # Mostrar matriz final si existe
        if "resultado" in resultado_data:
             ctk.CTkLabel(content, text="Resultado (Lado Izquierdo / Acumulado)", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
             self.mostrar_conclusion_estilizada(content, "Cálculo Realizado", matriz_a_string(resultado_data["resultado"]), "exito")

        # Botones de retorno...
        btn_frame = ctk.CTkFrame(content, fg_color="transparent"); btn_frame.pack(pady=20)
        ctk.CTkButton(btn_frame, text="Nueva Operación", command=self.preparar_matrices_operaciones, fg_color=self.COLOR_PRIMARY, text_color="black").pack(side="left", padx=10)
        
    def _pedir_dimensiones_custom(self, filas_fijas):
        """
        Abre una ventana emergente personalizada con estilo 'App'.
        CORREGIDO: Altura aumentada para asegurar que se vea el botón.
        """
        dialog = ctk.CTkToplevel(self)
        dialog.title("Dimensiones")
        dialog.resizable(False, False)
        dialog.transient(self) # Se mantiene encima
        dialog.grab_set()      # Bloquea la ventana de fondo
        
        # --- CAMBIO IMPORTANTE: Aumentamos altura de 180 a 260 ---
        w, h = 360, 260
        x = self.winfo_x() + (self.winfo_width() // 2) - (w // 2)
        y = self.winfo_y() + (self.winfo_height() // 2) - (h // 2)
        dialog.geometry(f"{w}x{h}+{x}+{y}")
        dialog.configure(fg_color="#2b2b2b") 

        # Título
        ctk.CTkLabel(dialog, text="Nueva Matriz en la Cadena", font=("Segoe UI", 16, "bold"), text_color="white").pack(pady=(25, 20))
        
        # Frame para las entradas
        frame_inputs = ctk.CTkFrame(dialog, fg_color="transparent")
        frame_inputs.pack(pady=10)

        # --- Cuadrícula 1: FILAS (Fija) ---
        f_rows = ctk.CTkFrame(frame_inputs, fg_color="transparent")
        f_rows.pack(side="left", padx=15)
        ctk.CTkLabel(f_rows, text="Filas", font=("Segoe UI", 12), text_color="gray").pack()
        entry_rows = ctk.CTkEntry(f_rows, width=70, height=35, justify="center", fg_color="#1a1a1a", border_color="#444", font=("Consolas", 14))
        entry_rows.insert(0, str(filas_fijas))
        entry_rows.configure(state="disabled")
        entry_rows.pack(pady=5)

        # Signo de multiplicación "X"
        ctk.CTkLabel(frame_inputs, text="×", font=("Segoe UI", 20, "bold"), text_color="#666").pack(side="left", pady=15)

        # --- Cuadrícula 2: COLUMNAS (Editable) ---
        f_cols = ctk.CTkFrame(frame_inputs, fg_color="transparent")
        f_cols.pack(side="left", padx=15)
        ctk.CTkLabel(f_cols, text="Columnas", font=("Segoe UI", 12, "bold"), text_color=self.COLOR_PRIMARY).pack()
        entry_cols = ctk.CTkEntry(f_cols, width=70, height=35, justify="center", border_color=self.COLOR_PRIMARY, font=("Consolas", 14))
        entry_cols.pack(pady=5)
        entry_cols.focus_set()

        # Variable para guardar el resultado
        self.cols_seleccionadas = None

        def confirmar(event=None): # Soporta Enter
            val = entry_cols.get()
            if val.isdigit() and int(val) > 0:
                self.cols_seleccionadas = int(val)
                dialog.destroy()
            else:
                entry_cols.configure(border_color=self.COLOR_DANGER) # Rojo si es inválido

        # Vincular tecla Enter para confirmar rápido
        dialog.bind('<Return>', confirmar)

        # --- BOTÓN DE CONFIRMACIÓN ---
        ctk.CTkButton(
            dialog, 
            text="Agregar Matriz", 
            command=confirmar, 
            fg_color=self.COLOR_PRIMARY, 
            text_color="black", 
            hover_color="#33D1FF",
            height=40,
            width=200,
            font=("Segoe UI", 13, "bold")
        ).pack(side="bottom", pady=25) # Pack al fondo con padding generoso
        
        self.wait_window(dialog)
        return self.cols_seleccionadas
        
     # ================================================================
    #   5. Independencia Lineal
    # ================================================================
    
    def preparar_vectores_independencia(self):
        """Paso 1: Pedir dimensiones para Independencia Lineal."""
        content = self.clear_content()
        ctk.CTkLabel(content, text="Independencia Lineal", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensiones de la matriz de vectores (m x n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="Número de vectores (m):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_filas_indep = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_filas_indep.grid(row=0, column=1, padx=10)
        ctk.CTkLabel(f, text="Dimensión de vectores (n):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=2, padx=10)
        self.entrada_columnas_indep = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_columnas_indep.grid(row=0, column=3, padx=10)
        ctk.CTkButton(c, text="Crear Matriz de Vectores", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_independencia).pack(anchor="center", pady=(20, 10))
        
    def crear_interfaz_independencia(self):
        """Paso 2: Crear cuadrícula para Independencia Lineal."""
        try:
            filas = int(self.entrada_filas_indep.get()) 
            columnas = int(self.entrada_columnas_indep.get())
            if filas <= 0 or columnas <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese valores válidos para filas y columnas.")
            return

        content = self.clear_content()
        ctk.CTkLabel(content, text=f"Ingrese los vectores (cada fila es un vector en R^{columnas})", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Matriz de vectores (cada fila = un vector):", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        self.entradas_matriz_indep = self.grid_inputs(c, filas, columnas)
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Verificar Independencia", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_independencia).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_vectores_independencia).pack(side="left", padx=8)
        
    def resolver_independencia(self):
        """Paso 3: Leer datos, llamar a la lógica (Independencia) y mostrar."""
        try:
            vectores = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz_indep]
        except ValueError as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return
        resultado = verificar_independencia_lineal(vectores)
        self.mostrar_resultado_independencia(vectores, resultado)
        
    def mostrar_resultado_independencia(self, vectores_originales, resultado):
        """Paso 4: Mostrar resultados de Independencia Lineal."""
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Independencia Lineal", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        matriz_card = self.card(content)
        ctk.CTkLabel(matriz_card, text="Matriz original de vectores:", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        ctk.CTkLabel(matriz_card, text=matriz_a_string(vectores_originales), fg_color=self.COLOR_LIGHT, text_color=self.COLOR_PRIMARY, font=("Consolas", 12), justify="left", anchor="w", corner_radius=6).pack(fill="x", padx=10, pady=10)
        
        if "pasos" in resultado and resultado["pasos"]:
            pasos_card = self.card(content)
            ctk.CTkLabel(pasos_card, text="Proceso de verificación:", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
            box = ctk.CTkTextbox(pasos_card, height=12*10, font=("Consolas", 11), fg_color=self.COLOR_DARK, text_color="#E0E0E0", border_width=0)
            box.pack(fill="both", expand=True, padx=10, pady=(0, 10))
            for paso in resultado["pasos"]: box.insert(END, paso + "\n")
            box.configure(state="disabled")

        resumen_card = self.card(content)
        ctk.CTkLabel(resumen_card, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        if resultado.get("independientes", False):
            mensaje = "✅ Los vectores son LINEALMENTE INDEPENDIENTES\n\n"
            mensaje += f"Se encontraron {len(resultado.get('pivotes', []))} pivotes."
            color = self.COLOR_SUCCESS
        else:
            mensaje = "❌ Los vectores son LINEALMENTE DEPENDIENTES\n\n"
            mensaje += f"Se encontraron {len(resultado.get('pivotes', []))} pivotes.\n"
            mensaje += f"Vectores dependientes (filas no pivote): {resultado.get('dependientes', [])}"
            color = self.COLOR_DANGER
        ctk.CTkLabel(resumen_card, text=mensaje, fg_color=self.COLOR_LIGHT, text_color=color, font=("Consolas", 12, "bold"), justify="left", anchor="w", corner_radius=6).pack(fill="x", padx=10, pady=10)

        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(fill="x", padx=15, pady=10)
        ctk.CTkButton(btn_frame, text="Analizar otros vectores", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.preparar_vectores_independencia).pack(side="left", padx=8, pady=20)
        ctk.CTkButton(btn_frame, text="Volver al Inicio", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.vista_menu).pack(side="left", padx=8, pady=20)

    # --- 6. Probar Linealidad (T(x) = Ax + b) ---
    
    def preparar_linealidad(self):
        """Paso 1: Pedir dimensiones para T(x) = Ax + b."""
        content = self.clear_content()
        self.metodo_actual = "Linealidad"
        ctk.CTkLabel(content, text="Probar Linealidad de T(x) = A·x + b", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensiones de la matriz A (m × n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="Filas (m):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_filas_lineal = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_filas_lineal.grid(row=0, column=1, padx=10)
        ctk.CTkLabel(f, text="Columnas (n):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=2, padx=10)
        self.entrada_columnas_lineal = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_columnas_lineal.grid(row=0, column=3, padx=10)
        ctk.CTkButton(c, text="Crear Matrices A y b", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_linealidad).pack(anchor="center", pady=(20, 10))

    def crear_interfaz_linealidad(self):
        """Paso 2: Crear cuadrículas para A y b."""
        try:
            m = int(self.entrada_filas_lineal.get())
            n = int(self.entrada_columnas_lineal.get())
            if m <= 0 or n <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese valores válidos para m y n.")
            return

        content = self.clear_content()
        ctk.CTkLabel(content, text="Ingrese los valores de A y b", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        cont = ctk.CTkFrame(c, fg_color="transparent")
        cont.pack(pady=10)

        frameA = ctk.CTkFrame(cont, fg_color="transparent")
        frameA.pack(side="left", padx=20)
        ctk.CTkLabel(frameA, text=f"Matriz A ({m}x{n})", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        self.entradas_matriz_a = self.grid_inputs(frameA, m, n)

        frameB = ctk.CTkFrame(cont, fg_color="transparent")
        frameB.pack(side="left", padx=20)
        ctk.CTkLabel(frameB, text=f"Vector b ({m}x1)", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        self.entradas_vector_b = []
        for i in range(m):
            e = ctk.CTkEntry(
                frameB, width=80, justify="center", font=("Consolas", 12),
                fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a"
            )
            e.pack(padx=4, pady=4)
            self.entradas_vector_b.append(e)

        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Probar Linealidad", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_linealidad).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_linealidad).pack(side="left", padx=8)

    def resolver_linealidad(self):
        """Paso 3: Leer datos, llamar a la lógica (Linealidad) y mostrar."""
        try:
            A = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz_a]
            b = [convertir_valor(e.get()) for e in self.entradas_vector_b]
        except ValueError as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return

        m, n = len(A), len(A[0])
        x0 = [0.0] * n
        Ax0 = [sum(A[i][j] * x0[j] for j in range(n)) for i in range(m)]
        T0 = [Ax0[i] + b[i] for i in range(m)]
        es_lineal = all(es_casi_cero(val) for val in T0)
        
        pasos = [
            f"Definimos T(x) = A·x + b",
            f"\nMatriz A:\n{matriz_a_string(A)}",
            f"\nVector b:\n{b}",
            f"\nSe prueba la condición T(0) = 0:",
            f"T(0) = A·(0) + b = 0 + b = {b}",
            f"\nResultado: T(0) = {T0}"
        ]
        if es_lineal:
            pasos.append("\nComo T(0) = 0, T ES una transformación lineal ✅")
        else:
            pasos.append(f"\nComo T(0) = {T0} (que no es el vector 0), T NO es una transformación lineal ❌")

        self.mostrar_resultado_linealidad(pasos, es_lineal)

    def mostrar_resultado_linealidad(self, pasos, es_lineal):
        """Paso 4: Mostrar resultados de Linealidad."""
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Linealidad de T(x) = A·x + b", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        pasos_card = self.card(content)
        ctk.CTkLabel(pasos_card, text="Pasos del proceso", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        box = ctk.CTkTextbox(pasos_card, height=18*10, font=("Consolas", 12), fg_color=self.COLOR_DARK, text_color="#E0E0E0", border_width=0)
        box.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        for p in pasos: box.insert(END, p + "\n")
        box.configure(state="disabled")

        resumen_card = self.card(content)
        ctk.CTkLabel(resumen_card, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        if es_lineal:
            conclusion, color = "✅ T ES una transformación lineal (porque b = 0)", self.COLOR_SUCCESS
        else:
            conclusion, color = "❌ T NO es una transformación lineal (porque b ≠ 0)", self.COLOR_DANGER
        ctk.CTkLabel(resumen_card, text=conclusion, fg_color=self.COLOR_LIGHT, text_color=color, font=("Consolas", 13, "bold"), justify="left", anchor="w", corner_radius=6).pack(fill="x", padx=10, pady=10)
        ctk.CTkButton(content, text="Volver al Menú Principal", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.vista_menu).pack(anchor="center", pady=20)
    
    # --- 7. Inversa de Matriz ---
    
    def preparar_inversa_matriz(self):
        """Paso 1: Pedir dimensiones para Inversa."""
        self.metodo_actual = "Inversa"
        content = self.clear_content()
        ctk.CTkLabel(content, text="Inversa de una Matriz", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensión de la matriz (n × n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="n:", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_n_inversa = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_n_inversa.grid(row=0, column=1, padx=10)
        ctk.CTkButton(c, text="Crear Matriz", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_inversa).pack(anchor="center", pady=(20, 10))
        
    def crear_interfaz_inversa(self):
        """Paso 2: Crear cuadrícula para Inversa."""
        try:
            n = int(self.entrada_n_inversa.get())
            if n <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese un valor valido para n.")
            return
        
        content = self.clear_content()
        ctk.CTkLabel(content, text="Ingrese los valores de la matriz A (n × n)", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        self.entradas_matriz_inversa = self.grid_inputs(c, n, n)
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Calcular Inversa", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_inversa_visual).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_inversa_matriz).pack(side="left")
        
    def resolver_inversa_visual(self):
        """Paso 3: Leer datos, llamar a la lógica (Inversa) y mostrar."""
        try:
            matriz = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz_inversa]
        except ValueError as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return
        resultado = calcular_inversa(matriz)
        self.mostrar_resultado_inversa(resultado, matriz)
        
    def mostrar_resultado_inversa(self, resultado, matriz_original):
        """Paso 4: Mostrar resultados de Inversa."""
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Inversa de Matriz", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        matriz_card = self.card(content)
        ctk.CTkLabel(matriz_card, text="Matriz original:", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        ctk.CTkLabel(matriz_card, text=matriz_a_string(matriz_original), fg_color=self.COLOR_LIGHT, text_color=self.COLOR_PRIMARY, font=("Consolas", 12), justify="left", anchor="w", corner_radius=6).pack(fill="x", padx=10, pady=10)

        pasos_card = self.card(content)
        ctk.CTkLabel(pasos_card, text="Pasos del proceso", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        box = ctk.CTkTextbox(pasos_card, height=18*10, font=("Consolas", 11), fg_color=self.COLOR_DARK, text_color="#E0E0E0", border_width=0)
        box.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        for p in resultado.get("pasos", []): box.insert(END, p + "\n")
        box.configure(state="disabled")

        resumen_card = self.card(content)
        ctk.CTkLabel(resumen_card, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        if not resultado["es_invertible"]:
            mensaje = f"❌ La matriz NO es invertible\n\nMotivo: {resultado.get('motivo', 'No tiene n pivotes.')}"
            color = self.COLOR_DANGER
        else:
            mensaje = f"✅ La matriz SÍ es invertible\n\nInversa A⁻¹:\n{matriz_a_string(resultado.get('inversa', []))}"
            color = self.COLOR_SUCCESS
        ctk.CTkLabel(resumen_card, text=mensaje, fg_color=self.COLOR_LIGHT, text_color=color, font=("Consolas", 12), justify="left", anchor="w", corner_radius=6).pack(fill="x", padx=10, pady=10)

        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(fill="x", padx=15, pady=10)
        ctk.CTkButton(btn_frame, text="Calcular otra inversa", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.preparar_inversa_matriz).pack(side="left", padx=8, pady=20)
        ctk.CTkButton(btn_frame, text="Volver al Inicio", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.vista_menu).pack(side="left", padx=8, pady=20)

    # --- 8. Determinante de Matriz ---
    
    def preparar_determinante(self):
        """Paso 1: Pedir dimensiones para Determinante."""
        self.metodo_actual = "Determinante"
        content = self.clear_content()
        ctk.CTkLabel(content, text="Determinante de una Matriz", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensión de la matriz (n × n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="n:", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_n_det = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_n_det.grid(row=0, column=1, padx=10)
        ctk.CTkButton(c, text="Crear Matriz", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_determinante).pack(anchor="center", pady=(20, 10))

    def crear_interfaz_determinante(self):
        """Paso 2: Crear cuadrícula para Determinante."""
        try:
            n = int(self.entrada_n_det.get())
            if n <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese un valor válido para n.")
            return

        content = self.clear_content()
        ctk.CTkLabel(content, text=f"Ingrese los valores de la matriz ({n}×{n})", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        self.entradas_matriz = self.grid_inputs(c, n, n)
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Calcular Determinante", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_determinante).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_determinante).pack(side="left", padx=8)

    def resolver_determinante(self):
        """Paso 3: Leer datos, llamar a la lógica (Determinante) y mostrar."""
        try:
            matriz = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz]
        except Exception as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return
        
        if len(matriz) != len(matriz[0]):
            messagebox.showerror("Error", "La matriz debe ser cuadrada para calcular el determinante.")
            return

        resultado = calcular_determinante_auto(matriz)
        self.mostrar_resultados_determinante(resultado, matriz)
    
    def mostrar_resultados_determinante(self, resultados, matriz_original):
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Determinante", font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)
        
        c_orig = self.card(content)
        ctk.CTkLabel(c_orig, text="Matriz Original:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_matriz(c_orig, matriz_a_string(matriz_original))

        c_pasos = self.card(content)
        ctk.CTkLabel(c_pasos, text=f"Método aplicado: {resultados['metodo']}", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_pasos(c_pasos, "\n".join(resultados["pasos"]))

        ctk.CTkLabel(content, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
        val = resultados['resultado']
        if es_casi_cero(val):
            self.mostrar_conclusion_estilizada(content, "Determinante Cero", f"det(A) = {formatea_num(val)}\nLa matriz es Singular (No Invertible).", "error")
        else:
            self.mostrar_conclusion_estilizada(content, "Determinante No Nulo", f"det(A) = {formatea_num(val)}\nLa matriz es No Singular (Invertible).", "exito")
        
        ctk.CTkButton(content, text="Volver", command=self.preparar_determinante, fg_color=self.COLOR_DANGER).pack(pady=20)
        
        
    # --- 9. Método de Cramer ---
    
    def preparar_cramer(self):
        """Paso 1: Pedir dimensiones para Cramer."""
        self.metodo_actual = "Cramer"
        content = self.clear_content()
        ctk.CTkLabel(content, text="Método de Cramer", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensión de la matriz A (n × n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="n:", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_n_cramer = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_n_cramer.grid(row=0, column=1, padx=10)
        ctk.CTkButton(c, text="Crear Matrices A y b", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_cramer).pack(anchor="center", pady=(20, 10))

    def crear_interfaz_cramer(self):
        """Paso 2: Crear cuadrículas para A y b."""
        try:
            n = int(self.entrada_n_cramer.get())
            if n <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese un valor válido para n.")
            return

        content = self.clear_content()
        ctk.CTkLabel(content, text=f"Ingrese los valores de A ({n}×{n}) y el vector b", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c1 = self.card(content)
        ctk.CTkLabel(c1, text="Matriz A:", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        self.matriz_A = self.grid_inputs(c1, n, n)
        c2 = self.card(content)
        ctk.CTkLabel(c2, text="Vector b:", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        self.vector_b_entries = self.grid_inputs(c2, n, 1) # Usar grid_inputs para consistencia
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Resolver por Cramer", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_cramer_visual).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_cramer).pack(side="left", padx=8)

    def resolver_cramer_visual(self):
        """Paso 3: Leer datos, llamar a la lógica (Cramer) y mostrar."""
        try:
            A = [[convertir_valor(e.get()) for e in fila] for fila in self.matriz_A]
            b = [convertir_valor(self.vector_b_entries[i][0].get()) for i in range(len(self.vector_b_entries))]
        except Exception as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return

        resultado = resolver_cramer(A, b)
        self.mostrar_resultado_cramer(resultado) # REFACTORIZADO

    def mostrar_resultado_cramer(self, resultado):
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Regla de Cramer", font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)

        # Pasos (Cálculo de determinantes)
        c_pasos = self.card(content)
        ctk.CTkLabel(c_pasos, text="Cálculo de Determinantes:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10, 0))
        self.crear_caja_pasos(c_pasos, "\n".join(resultado.get("pasos", [])))

        # Conclusión
        ctk.CTkLabel(content, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
        
        # Lógica para mostrar Fracción ≈ Decimal
        if resultado.get("solucion"):
            titulo = "Solución Única"
            
            lineas = []
            fracciones = resultado['solucion_fraccion']
            decimales = resultado['solucion']

            for i in range(len(decimales)):
                f_str = str(fracciones[i])      # Ej: "5/2" o "-3"
                d_val = float(decimales[i])     # Ej: 2.5   o -3.0
                
                # Si el decimal es entero (ej: -3.0) y la fracción es igual al entero (ej: "-3")
                # Solo mostramos uno para que no se vea "x1 = -3 ≈ -3.0000"
                if d_val.is_integer() and f_str == str(int(d_val)):
                    lineas.append(f"x{i+1} = {f_str}")
                else:
                    # Si son distintos (es decimal), mostramos la equivalencia
                    lineas.append(f"x{i+1} = {f_str} ≈ {d_val:.4f}")

            texto = "El sistema tiene solución única.\n\n" + "\n".join(lineas)
            self.mostrar_conclusion_estilizada(content, titulo, texto, "exito")
            
        else:
            titulo = "No aplicable"
            texto = "El determinante principal es 0.\nCramer solo funciona para sistemas con solución única."
            self.mostrar_conclusion_estilizada(content, titulo, texto, "error")

        # Botones (Igual que en tu código de Gauss)
        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(pady=20)
        ctk.CTkButton(btn_frame, text="Resolver otro", command=self.preparar_cramer, fg_color=self.COLOR_PRIMARY, text_color="black").pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Volver al Inicio", command=self.vista_menu, fg_color=self.COLOR_DANGER).pack(side="left", padx=10)
        
    # --- 5. Independencia Lineal ---
    
    def preparar_vectores_independencia(self):
        """Paso 1: Pedir dimensiones para Independencia Lineal."""
        content = self.clear_content()
        ctk.CTkLabel(content, text="Independencia Lineal", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensiones de la matriz de vectores (m x n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="Número de vectores (m):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_filas_indep = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_filas_indep.grid(row=0, column=1, padx=10)
        ctk.CTkLabel(f, text="Dimensión de vectores (n):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=2, padx=10)
        self.entrada_columnas_indep = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_columnas_indep.grid(row=0, column=3, padx=10)
        ctk.CTkButton(c, text="Crear Matriz de Vectores", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_independencia).pack(anchor="center", pady=(20, 10))
        
    def crear_interfaz_independencia(self):
        """Paso 2: Crear cuadrícula para Independencia Lineal."""
        try:
            filas = int(self.entrada_filas_indep.get()) 
            columnas = int(self.entrada_columnas_indep.get())
            if filas <= 0 or columnas <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese valores válidos para filas y columnas.")
            return

        content = self.clear_content()
        ctk.CTkLabel(content, text=f"Ingrese los vectores (cada fila es un vector en R^{columnas})", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Matriz de vectores (cada fila = un vector):", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        self.entradas_matriz_indep = self.grid_inputs(c, filas, columnas)
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Verificar Independencia", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_independencia).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_vectores_independencia).pack(side="left", padx=8)
        
    def resolver_independencia(self):
        """Paso 3: Leer datos, llamar a la lógica (Independencia) y mostrar."""
        try:
            vectores = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz_indep]
        except ValueError as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return
        resultado = verificar_independencia_lineal(vectores)
        self.mostrar_resultado_independencia(vectores, resultado)
        
    def mostrar_resultado_independencia(self, vectores_originales, resultado):
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Independencia Lineal", font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)
        
        c_orig = self.card(content)
        ctk.CTkLabel(c_orig, text="Vectores (Filas):", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_matriz(c_orig, matriz_a_string(vectores_originales))
        
        c_pasos = self.card(content)
        ctk.CTkLabel(c_pasos, text="Análisis de Pivotes:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_pasos(c_pasos, "\n".join(resultado.get("pasos", [])))

        ctk.CTkLabel(content, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
        if resultado.get("independientes"):
            self.mostrar_conclusion_estilizada(content, "Linealmente Independientes", f"Se encontraron {len(resultado.get('pivotes', []))} pivotes.", "exito")
        else:
            self.mostrar_conclusion_estilizada(content, "Linealmente Dependientes", f"Filas dependientes (sin pivote): {resultado.get('dependientes', [])}", "error")

        ctk.CTkButton(content, text="Volver", command=self.preparar_vectores_independencia, fg_color=self.COLOR_DANGER).pack(pady=20)
        
    # --- 6. Probar Linealidad (T(x) = Ax + b) ---
    
    def preparar_linealidad(self):
        """Paso 1: Pedir dimensiones para T(x) = Ax + b."""
        content = self.clear_content()
        self.metodo_actual = "Linealidad"
        ctk.CTkLabel(content, text="Probar Linealidad de T(x) = A·x + b", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensiones de la matriz A (m × n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="Filas (m):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_filas_lineal = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_filas_lineal.grid(row=0, column=1, padx=10)
        ctk.CTkLabel(f, text="Columnas (n):", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=2, padx=10)
        self.entrada_columnas_lineal = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_columnas_lineal.grid(row=0, column=3, padx=10)
        ctk.CTkButton(c, text="Crear Matrices A y b", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_linealidad).pack(anchor="center", pady=(20, 10))

    def crear_interfaz_linealidad(self):
        """Paso 2: Crear cuadrículas para A y b."""
        try:
            m = int(self.entrada_filas_lineal.get())
            n = int(self.entrada_columnas_lineal.get())
            if m <= 0 or n <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese valores válidos para m y n.")
            return

        content = self.clear_content()
        ctk.CTkLabel(content, text="Ingrese los valores de A y b", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        cont = ctk.CTkFrame(c, fg_color="transparent")
        cont.pack(pady=10)

        frameA = ctk.CTkFrame(cont, fg_color="transparent")
        frameA.pack(side="left", padx=20)
        ctk.CTkLabel(frameA, text=f"Matriz A ({m}x{n})", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        self.entradas_matriz_a = self.grid_inputs(frameA, m, n)

        frameB = ctk.CTkFrame(cont, fg_color="transparent")
        frameB.pack(side="left", padx=20)
        ctk.CTkLabel(frameB, text=f"Vector b ({m}x1)", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        self.entradas_vector_b = [] # Esta variable era diferente, la estandarizo
        for i in range(m):
            e = ctk.CTkEntry(
                frameB, width=80, justify="center", font=("Consolas", 12),
                fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a"
            )
            e.pack(padx=4, pady=4)
            self.entradas_vector_b.append(e) # Estandarizado

        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Probar Linealidad", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_linealidad).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_linealidad).pack(side="left", padx=8)

    def resolver_linealidad(self):
        """Paso 3: Leer datos, llamar a la lógica (Linealidad) y mostrar."""
        try:
            A = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz_a]
            b = [convertir_valor(e.get()) for e in self.entradas_vector_b] # Estandarizado
        except ValueError as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return

        m, n = len(A), len(A[0])
        x0 = [0.0] * n
        Ax0 = [sum(A[i][j] * x0[j] for j in range(n)) for i in range(m)]
        T0 = [Ax0[i] + b[i] for i in range(m)]
        es_lineal = all(es_casi_cero(val) for val in T0)
        
        pasos = [
            f"Definimos T(x) = A·x + b",
            f"\nMatriz A:\n{matriz_a_string(A)}",
            f"\nVector b:\n{b}",
            f"\nSe prueba la condición T(0) = 0:",
            f"T(0) = A·(0) + b = 0 + b = {b}",
            f"\nResultado: T(0) = {T0}"
        ]
        if es_lineal:
            pasos.append("\nComo T(0) = 0, T ES una transformación lineal ✅")
        else:
            pasos.append(f"\nComo T(0) = {T0} (que no es el vector 0), T NO es una transformación lineal ❌")

        self.mostrar_resultado_linealidad(pasos, es_lineal)

    def mostrar_resultado_linealidad(self, pasos, es_lineal):
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Prueba de Linealidad", font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)
        
        c_pasos = self.card(content)
        ctk.CTkLabel(c_pasos, text="Evaluación de T(0):", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_pasos(c_pasos, "\n".join(pasos))

        ctk.CTkLabel(content, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
        if es_lineal:
            self.mostrar_conclusion_estilizada(content, "Es Lineal", "T(0) = 0. Cumple la condición necesaria.", "exito")
        else:
            self.mostrar_conclusion_estilizada(content, "No es Lineal", "T(0) ≠ 0. Una transformación lineal debe mapear el cero al cero.", "error")
            
        ctk.CTkButton(content, text="Volver", command=self.preparar_linealidad, fg_color=self.COLOR_DANGER).pack(pady=20)
        
    # --- 7. Inversa de Matriz ---
    
    def preparar_inversa_matriz(self):
        """Paso 1: Pedir dimensiones para Inversa."""
        self.metodo_actual = "Inversa"
        content = self.clear_content()
        ctk.CTkLabel(content, text="Inversa de una Matriz", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensión de la matriz (n × n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="n:", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_n_inversa = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_n_inversa.grid(row=0, column=1, padx=10)
        ctk.CTkButton(c, text="Crear Matriz", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_inversa).pack(anchor="center", pady=(20, 10))
        
    def crear_interfaz_inversa(self):
        """Paso 2: Crear cuadrícula para Inversa."""
        try:
            n = int(self.entrada_n_inversa.get())
            if n <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese un valor valido para n.")
            return
        
        content = self.clear_content()
        ctk.CTkLabel(content, text="Ingrese los valores de la matriz A (n × n)", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        self.entradas_matriz = self.grid_inputs(c, n, n) # Estandarizado
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Calcular Inversa", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_inversa_visual).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_inversa_matriz).pack(side="left")
        
    def resolver_inversa_visual(self):
        """Paso 3: Leer datos, llamar a la lógica (Inversa) y mostrar."""
        try:
            matriz = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz] # Estandarizado
        except ValueError as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return
        resultado = calcular_inversa(matriz)
        self.mostrar_resultado_inversa(resultado, matriz)
        
    def mostrar_resultado_inversa(self, resultado, matriz_original):
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Inversa", font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)

        c_orig = self.card(content)
        ctk.CTkLabel(c_orig, text="Matriz Original:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_matriz(c_orig, matriz_a_string(matriz_original))

        c_pasos = self.card(content)
        ctk.CTkLabel(c_pasos, text="Cálculo detallado:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_pasos(c_pasos, "\n".join(resultado["pasos"]))

        ctk.CTkLabel(content, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
        if resultado["es_invertible"]:
            self.mostrar_conclusion_estilizada(content, "Matriz Invertible", f"A⁻¹ Resultante:\n\n{matriz_a_string(resultado['inversa'])}", "exito")
        else:
            self.mostrar_conclusion_estilizada(content, "No Invertible (Singular)", f"Motivo: {resultado.get('motivo')}", "error")

        ctk.CTkButton(content, text="Volver", command=self.preparar_inversa_matriz, fg_color=self.COLOR_DANGER).pack(pady=20)

    # --- 8. Determinante de Matriz ---
    
    def preparar_determinante(self):
        """Paso 1: Pedir dimensiones para Determinante."""
        self.metodo_actual = "Determinante"
        content = self.clear_content()
        ctk.CTkLabel(content, text="Determinante de una Matriz", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensión de la matriz (n × n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="n:", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_n_det = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_n_det.grid(row=0, column=1, padx=10)
        ctk.CTkButton(c, text="Crear Matriz", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_determinante).pack(anchor="center", pady=(20, 10))

    def crear_interfaz_determinante(self):
        """Paso 2: Crear cuadrícula para Determinante."""
        try:
            n = int(self.entrada_n_det.get())
            if n <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese un valor válido para n.")
            return

        content = self.clear_content()
        ctk.CTkLabel(content, text=f"Ingrese los valores de la matriz ({n}×{n})", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        self.entradas_matriz = self.grid_inputs(c, n, n)
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Calcular Determinante", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_determinante).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_determinante).pack(side="left", padx=8)

    def resolver_determinante(self):
        """Paso 3: Leer datos, llamar a la lógica (Determinante) y mostrar."""
        try:
            matriz = [[convertir_valor(e.get()) for e in fila] for fila in self.entradas_matriz]
        except Exception as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return
        
        if len(matriz) != len(matriz[0]):
            messagebox.showerror("Error", "La matriz debe ser cuadrada para calcular el determinante.")
            return

        resultado = calcular_determinante_auto(matriz)
        self.mostrar_resultados_determinante(resultado, matriz)
    
    def mostrar_resultados_determinante(self, resultados, matriz_original):
        content = self.clear_content()
        ctk.CTkLabel(content, text="Resultado — Determinante", font=("Segoe UI", 24, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=20, pady=20)
        
        c_orig = self.card(content)
        ctk.CTkLabel(c_orig, text="Matriz Original:", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_matriz(c_orig, matriz_a_string(matriz_original))

        c_pasos = self.card(content)
        ctk.CTkLabel(c_pasos, text=f"Método aplicado: {resultados['metodo']}", font=("Segoe UI", 12, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10,0))
        self.crear_caja_pasos(c_pasos, "\n".join(resultados["pasos"]))

        ctk.CTkLabel(content, text="Conclusión", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=25, pady=(10, 0))
        val = resultados['resultado']
        if es_casi_cero(val):
            self.mostrar_conclusion_estilizada(content, "Determinante Cero", f"det(A) = {formatea_num(val)}\nLa matriz es Singular (No Invertible).", "error")
        else:
            self.mostrar_conclusion_estilizada(content, "Determinante No Nulo", f"det(A) = {formatea_num(val)}\nLa matriz es No Singular (Invertible).", "exito")
        
        
        
    # --- 9. Método de Cramer ---
    
    def preparar_cramer(self):
        """Paso 1: Pedir dimensiones para Cramer."""
        self.metodo_actual = "Cramer"
        content = self.clear_content()
        ctk.CTkLabel(content, text="Método de Cramer", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c = self.card(content)
        ctk.CTkLabel(c, text="Dimensión de la matriz A (n × n)", font=("Segoe UI", 14, "bold")).pack(anchor="center", pady=(10, 15))
        f = ctk.CTkFrame(c, fg_color="transparent")
        f.pack(pady=15)
        ctk.CTkLabel(f, text="n:", text_color=self.COLOR_TEXT, font=("Segoe UI", 13)).grid(row=0, column=0, padx=10)
        self.entrada_n_cramer = ctk.CTkEntry(f, width=100, font=("Segoe UI", 13), justify="center", fg_color=self.COLOR_LIGHT, text_color=self.COLOR_TEXT, border_width=1, border_color="#4a4a4a")
        self.entrada_n_cramer.grid(row=0, column=1, padx=10)
        ctk.CTkButton(c, text="Crear Matrices A y b", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.crear_interfaz_cramer).pack(anchor="center", pady=(20, 10))

    def crear_interfaz_cramer(self):
        """Paso 2: Crear cuadrículas para A y b."""
        try:
            n = int(self.entrada_n_cramer.get())
            if n <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese un valor válido para n.")
            return

        content = self.clear_content()
        ctk.CTkLabel(content, text=f"Ingrese los valores de A ({n}×{n}) y el vector b", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 8))
        c1 = self.card(content)
        ctk.CTkLabel(c1, text="Matriz A:", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        self.matriz_A = self.grid_inputs(c1, n, n)
        c2 = self.card(content)
        ctk.CTkLabel(c2, text="Vector b:", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        self.vector_b_entries = self.grid_inputs(c2, n, 1) # Estandarizado
        a = ctk.CTkFrame(content, fg_color="transparent")
        a.pack(fill="x", padx=15, pady=0)
        ctk.CTkButton(a, text="Resolver por Cramer", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self.resolver_cramer_visual).pack(side="left", padx=8)
        ctk.CTkButton(a, text="Volver", fg_color=self.COLOR_DANGER, text_color="white", hover_color="#E46A6A", command=self.preparar_cramer).pack(side="left", padx=8)

    def resolver_cramer_visual(self):
        """Paso 3: Leer datos, llamar a la lógica (Cramer) y mostrar."""
        try:
            A = [[convertir_valor(e.get()) for e in fila] for fila in self.matriz_A]
            b = [convertir_valor(self.vector_b_entries[i][0].get()) for i in range(len(self.vector_b_entries))]
        except Exception as e:
            messagebox.showerror("Error", f"Dato inválido: {e}")
            return

        resultado = resolver_cramer(A, b)
        self.mostrar_resultado_cramer(resultado) # REFACTORIZADO

        
    # ================================================================
    #               MÉTODOS NUMÉRICOS (VISTAS DASHBOARD)
    # ================================================================
    
    # --- Vista Bisección (CORREGIDA: Casillas a la Derecha) ---
    def _mostrar_vista_biseccion(self):
        content = self.clear_content()
        self.vars_biseccion = {'funcion': ctk.StringVar(value="x**3 - x - 2"), 'a': ctk.DoubleVar(value=1.0), 'b': ctk.DoubleVar(value=2.0), 'tol': ctk.DoubleVar(value=1e-4), 'itmax': ctk.IntVar(value=100), 'resultado': ctk.StringVar(value="")}
        
        ctk.CTkLabel(content, text="Método: Bisección", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 5))
        top_card = ctk.CTkFrame(content, corner_radius=10, fg_color=self.COLOR_CARD)
        top_card.pack(fill="x", padx=20, pady=(5, 10))
        
        f_in = ctk.CTkFrame(top_card, fg_color="transparent")
        f_in.pack(fill="x", padx=15, pady=(15, 5))
        ctk.CTkLabel(f_in, text="f(x) =", font=("Segoe UI", 16, "bold")).pack(side="left", padx=(0, 10))
        self.entry_func_biseccion = ctk.CTkEntry(f_in, textvariable=self.vars_biseccion['funcion'], font=("Consolas", 16), height=35)
        self.entry_func_biseccion.pack(side="left", fill="x", expand=True)

        params = ctk.CTkFrame(top_card, fg_color="transparent")
        params.pack(pady=(5, 10), padx=20, anchor="e")
        def add_p(p, t, v): ctk.CTkLabel(p, text=t).pack(side="left", padx=(0,5)); ctk.CTkEntry(p, textvariable=v, width=80, justify="center").pack(side="left", padx=(0,25))
        add_p(params, "a =", self.vars_biseccion['a']); add_p(params, "b =", self.vars_biseccion['b']); add_p(params, "ε =", self.vars_biseccion['tol']); add_p(params, "Iter =", self.vars_biseccion['itmax'])
            
        # --- BOTONES DE ACCIÓN (GRANDES) ---
        actions = ctk.CTkFrame(top_card, fg_color="transparent")
        actions.pack(fill="x", padx=15, pady=(5, 15))
        btn_style = {"height": 35, "font": ("Segoe UI", 12, "bold")} # Estilo común
        
        ctk.CTkButton(actions, text="Calcular", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self._on_biseccion_calcular, **btn_style).pack(side="left", padx=(0, 10))
        ctk.CTkButton(actions, text="Graficar", fg_color=self.COLOR_DANGER, text_color="white", command=lambda: self._on_biseccion_graficar(None), **btn_style).pack(side="left", padx=(0, 10))
        ctk.CTkButton(actions, text="Limpiar", fg_color=self.COLOR_LIGHT, text_color="white", command=self._on_biseccion_limpiar, **btn_style).pack(side="left")
        
        # --- TECLADO MATEMÁTICO (GRANDES) ---
        k_card = ctk.CTkFrame(content, corner_radius=10, fg_color=self.COLOR_CARD)
        k_card.pack(fill="x", padx=20, pady=5)
        k_frame = ctk.CTkScrollableFrame(k_card, orientation="horizontal", height=45, fg_color="transparent") # Altura aumentada
        k_frame.pack(fill="x", padx=5, pady=5)
        tokens = [("x","x"), ("x²","**2"), ("x³","**3"), ("^","**"), ("(","("), (")",")"), ("|x|","abs("), ("√","sqrt("), ("exp","exp("), ("ln","ln("), ("log","log("), ("sin","sin("), ("cos","cos("), ("tan","tan("), ("π","pi"), ("e","e")]
        
        for t, i in tokens: 
            ctk.CTkButton(k_frame, text=t, font=("Segoe UI", 12, "bold"), width=50, height=35, fg_color="#3a3a3a", hover_color="#555", command=lambda x=i: self._biseccion_insert_token(x)).pack(side="left", padx=3)
        
        # --- RESULTADOS ---
        mid = ctk.CTkFrame(content, fg_color="transparent"); mid.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        mid.columnconfigure(0, weight=1); mid.columnconfigure(1, weight=1); mid.rowconfigure(0, weight=1)
        
        left = ctk.CTkFrame(mid, fg_color="transparent"); left.grid(row=0, column=0, padx=(0, 10), sticky="nsew"); left.rowconfigure(0, weight=1); left.columnconfigure(0, weight=1)
        p_card = ctk.CTkFrame(left, fg_color=self.COLOR_CARD); p_card.grid(row=0, column=0, sticky="nsew")
        ctk.CTkLabel(p_card, text="Procedimiento", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=5)
        self.txt_proc_biseccion = ctk.CTkTextbox(p_card, font=("Consolas", 12), wrap="none", state="disabled", fg_color=self.COLOR_BG); self.txt_proc_biseccion.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        r_card = ctk.CTkFrame(left, fg_color=self.COLOR_CARD); r_card.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        ctk.CTkLabel(r_card, textvariable=self.vars_biseccion['resultado'], font=("Consolas", 14, "bold"), text_color="#a6ffea", anchor="w").pack(fill="x", padx=15, pady=10)
        
        g_card = ctk.CTkFrame(mid, fg_color=self.COLOR_CARD); g_card.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        ctk.CTkLabel(g_card, text="Gráfica", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=5)
        self.fig_biseccion = Figure(figsize=(5, 4), dpi=100, facecolor=self.COLOR_CARD)
        self.ax_biseccion = self.fig_biseccion.add_subplot(111); self.ax_biseccion.set_facecolor(self.COLOR_BG)
        self.ax_biseccion.tick_params(colors=self.COLOR_TEXT); [s.set_color(self.COLOR_TEXT) for s in self.ax_biseccion.spines.values()]
        self.canvas_biseccion = FigureCanvasTkAgg(self.fig_biseccion, master=g_card); self.canvas_biseccion.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 10)); self.canvas_biseccion.draw()

    def _biseccion_insert_token(self, token: str):
        if self.entry_func_biseccion: 
            self.entry_func_biseccion.insert(ctk.END, token)
            self.entry_func_biseccion.focus_set()

    def _on_biseccion_calcular(self):
        try:
            expr = self.vars_biseccion['funcion'].get()
            a = self.vars_biseccion['a'].get()
            b = self.vars_biseccion['b'].get()
            tol = self.vars_biseccion['tol'].get()
            itmax = self.vars_biseccion['itmax'].get()
            
            resultado = resolver_biseccion(expr, a, b, tol, itmax)
            
            self.txt_proc_biseccion.configure(state="normal")
            self.txt_proc_biseccion.delete("1.0", ctk.END)
            
            if resultado.get('error_msg'):
                messagebox.showerror("Error de Cálculo", resultado['error_msg'])
                self.vars_biseccion['resultado'].set("ERROR")
                self.txt_proc_biseccion.configure(state="disabled")
                return
                
            self.txt_proc_biseccion.insert("1.0", "".join(resultado['pasos']))
            self.txt_proc_biseccion.configure(state="disabled")
            
            sol, iters, err = resultado['solucion'], resultado['iter'], resultado['error']
            self.vars_biseccion['resultado'].set(f"BISECCIÓN: x ≈ {sol:.8f} | Iter: {iters} | Error: {err:.2e}")
            self._on_biseccion_graficar(marcar_raiz=sol)
        except Exception as e: 
            messagebox.showerror("Error", f"Error inesperado: {e}")

    def _on_biseccion_graficar(self, marcar_raiz=None):
        try:
            expr = self.vars_biseccion['funcion'].get()
            a, b = self.vars_biseccion['a'].get(), self.vars_biseccion['b'].get()
            if a == b: a, b = a-1, b+1
            if a > b: a, b = b, a
            rango = b - a
            plot_a, plot_b = a - rango * 0.1, b + rango * 0.1
            if a >= 0 and plot_a < 0: plot_a = 0.0
            
            xs = np.linspace(plot_a, plot_b, 500)
            ys = eval_funcion_vectorial(expr, xs) # Llama a lógica UNIFICADA
            
            self.ax_biseccion.cla()
            self.ax_biseccion.set_title(f"f(x) en [{a:g}, {b:g}]", color=self.COLOR_TEXT)
            self.ax_biseccion.grid(True, linestyle='--', alpha=0.3, color="#555555")
            self.ax_biseccion.plot(xs, ys, linewidth=2, color=self.COLOR_PRIMARY, label='f(x)')
            self.ax_biseccion.axhline(0, color=self.COLOR_TEXT, linewidth=1, alpha=0.5, linestyle='--')
            
            if marcar_raiz is not None:
                try:
                    y_raiz = eval_funcion_escalar(expr, marcar_raiz) # Llama a lógica UNIFICADA
                    self.ax_biseccion.plot([marcar_raiz], [y_raiz], 'o', color=self.COLOR_DANGER, markersize=8, label=f'Raíz ≈ {marcar_raiz:.6f}')
                    self.ax_biseccion.axvline(marcar_raiz, color=self.COLOR_DANGER, linestyle=':', alpha=0.7)
                    legend = self.ax_biseccion.legend(facecolor=self.COLOR_CARD, labelcolor=self.COLOR_TEXT)
                    legend.get_frame().set_edgecolor(self.COLOR_LIGHT)
                except Exception: pass
            self.canvas_biseccion.draw()
        except Exception as e: 
            messagebox.showerror("Error al Graficar", f"{e}")

    def _on_biseccion_limpiar(self):
        self.vars_biseccion['resultado'].set("")
        self.txt_proc_biseccion.configure(state="normal"); self.txt_proc_biseccion.delete("1.0", ctk.END); self.txt_proc_biseccion.configure(state="disabled")
        self.ax_biseccion.cla(); self.ax_biseccion.set_title("f(x)", color=self.COLOR_TEXT); self.ax_biseccion.grid(True, linestyle='--', alpha=0.3, color="#555555"); self.canvas_biseccion.draw()

    # --- Vista Falsa Posición (REDISEÑADA) ---
    def _mostrar_vista_falsa_posicion(self):
        content = self.clear_content()
        self.vars_falsa_posicion = {'funcion': ctk.StringVar(value="x**3 - x - 2"), 'a': ctk.DoubleVar(value=1.0), 'b': ctk.DoubleVar(value=2.0), 'tol': ctk.DoubleVar(value=1e-4), 'itmax': ctk.IntVar(value=100), 'resultado': ctk.StringVar(value="")}
        
        ctk.CTkLabel(content, text="Método: Falsa Posición", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 5))
        top_card = ctk.CTkFrame(content, corner_radius=10, fg_color=self.COLOR_CARD); top_card.pack(fill="x", padx=20, pady=(5, 10))
        
        f_in = ctk.CTkFrame(top_card, fg_color="transparent"); f_in.pack(fill="x", padx=15, pady=(15, 5))
        ctk.CTkLabel(f_in, text="f(x) =", font=("Segoe UI", 16, "bold")).pack(side="left", padx=(0, 10))
        self.entry_func_falsa_posicion = ctk.CTkEntry(f_in, textvariable=self.vars_falsa_posicion['funcion'], font=("Consolas", 16), height=35); self.entry_func_falsa_posicion.pack(side="left", fill="x", expand=True)

        params = ctk.CTkFrame(top_card, fg_color="transparent"); params.pack(pady=(5, 10), padx=20, anchor="e")
        def add_p(p, t, v): ctk.CTkLabel(p, text=t).pack(side="left", padx=(0,5)); ctk.CTkEntry(p, textvariable=v, width=80, justify="center").pack(side="left", padx=(0,25))
        add_p(params, "a =", self.vars_falsa_posicion['a']); add_p(params, "b =", self.vars_falsa_posicion['b']); add_p(params, "ε =", self.vars_falsa_posicion['tol']); add_p(params, "Iter =", self.vars_falsa_posicion['itmax'])
            
        # --- BOTONES DE ACCIÓN (GRANDES) ---
        actions = ctk.CTkFrame(top_card, fg_color="transparent"); actions.pack(fill="x", padx=15, pady=(5, 15))
        btn_style = {"height": 35, "font": ("Segoe UI", 12, "bold")}
        
        ctk.CTkButton(actions, text="Calcular", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self._on_falsa_posicion_calcular, **btn_style).pack(side="left", padx=(0, 10))
        ctk.CTkButton(actions, text="Graficar", fg_color=self.COLOR_DANGER, text_color="white", command=lambda: self._on_falsa_posicion_graficar(None), **btn_style).pack(side="left", padx=(0, 10))
        ctk.CTkButton(actions, text="Limpiar", fg_color=self.COLOR_LIGHT, text_color="white", command=self._on_falsa_posicion_limpiar, **btn_style).pack(side="left")
        
        # --- TECLADO MATEMÁTICO (GRANDES) ---
        k_card = ctk.CTkFrame(content, corner_radius=10, fg_color=self.COLOR_CARD); k_card.pack(fill="x", padx=20, pady=5)
        k_frame = ctk.CTkScrollableFrame(k_card, orientation="horizontal", height=45, fg_color="transparent"); k_frame.pack(fill="x", padx=5, pady=5)
        tokens = [("x","x"), ("x²","**2"), ("x³","**3"), ("^","**"), ("(","("), (")",")"), ("|x|","abs("), ("√","sqrt("), ("exp","exp("), ("ln","ln("), ("log","log("), ("sin","sin("), ("cos","cos("), ("tan","tan("), ("π","pi"), ("e","e")]
        for t, i in tokens: 
            ctk.CTkButton(k_frame, text=t, font=("Segoe UI", 12, "bold"), width=50, height=35, fg_color="#3a3a3a", hover_color="#555", command=lambda x=i: self._falsa_posicion_insert_token(x)).pack(side="left", padx=3)
        
        # --- RESULTADOS ---
        mid = ctk.CTkFrame(content, fg_color="transparent"); mid.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        mid.columnconfigure(0, weight=1); mid.columnconfigure(1, weight=1); mid.rowconfigure(0, weight=1)
        left = ctk.CTkFrame(mid, fg_color="transparent"); left.grid(row=0, column=0, padx=(0, 10), sticky="nsew"); left.rowconfigure(0, weight=1); left.columnconfigure(0, weight=1)
        p_card = ctk.CTkFrame(left, fg_color=self.COLOR_CARD); p_card.grid(row=0, column=0, sticky="nsew")
        ctk.CTkLabel(p_card, text="Procedimiento", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=5)
        self.txt_proc_falsa_posicion = ctk.CTkTextbox(p_card, font=("Consolas", 12), wrap="none", state="disabled", fg_color=self.COLOR_BG); self.txt_proc_falsa_posicion.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        r_card = ctk.CTkFrame(left, fg_color=self.COLOR_CARD); r_card.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        ctk.CTkLabel(r_card, textvariable=self.vars_falsa_posicion['resultado'], font=("Consolas", 14, "bold"), text_color="#a6ffea", anchor="w").pack(fill="x", padx=15, pady=10)
        g_card = ctk.CTkFrame(mid, fg_color=self.COLOR_CARD); g_card.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        ctk.CTkLabel(g_card, text="Gráfica", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=5)
        self.fig_falsa_posicion = Figure(figsize=(5, 4), dpi=100, facecolor=self.COLOR_CARD); self.ax_falsa_posicion = self.fig_falsa_posicion.add_subplot(111); self.ax_falsa_posicion.set_facecolor(self.COLOR_BG); self.ax_falsa_posicion.tick_params(colors=self.COLOR_TEXT); [s.set_color(self.COLOR_TEXT) for s in self.ax_falsa_posicion.spines.values()]
        self.canvas_falsa_posicion = FigureCanvasTkAgg(self.fig_falsa_posicion, master=g_card); self.canvas_falsa_posicion.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 10)); self.canvas_falsa_posicion.draw()
        
    def _falsa_posicion_insert_token(self, token: str):
        if self.entry_func_falsa_posicion: 
            self.entry_func_falsa_posicion.insert(ctk.END, token)
            self.entry_func_falsa_posicion.focus_set()

    def _on_falsa_posicion_calcular(self):
        try:
            expr, a, b, tol, itmax = (self.vars_falsa_posicion[k].get() for k in ['funcion', 'a', 'b', 'tol', 'itmax'])
            
            resultado = resolver_falsa_posicion_avanzado(expr, a, b, tol, itmax) # Llama a lógica
            
            self.txt_proc_falsa_posicion.configure(state="normal")
            self.txt_proc_falsa_posicion.delete("1.0", ctk.END)
            
            if resultado.get('error_msg'):
                messagebox.showerror("Error de Cálculo", resultado['error_msg'])
                self.vars_falsa_posicion['resultado'].set("ERROR")
                self.txt_proc_falsa_posicion.configure(state="disabled")
                return
                
            self.txt_proc_falsa_posicion.insert("1.0", "".join(resultado['pasos']))
            self.txt_proc_falsa_posicion.configure(state="disabled")
            
            sol, iters, fx = resultado['solucion'], resultado['iter'], resultado['error_fx']
            self.vars_falsa_posicion['resultado'].set(f"FALSA POSICIÓN: x ≈ {sol:.8f} | Iter: {iters} | f(x) = {fx:.2e}")
            self._on_falsa_posicion_graficar(marcar_raiz=sol)
        except Exception as e: 
            messagebox.showerror("Error", f"Error inesperado: {e}")

    def _on_falsa_posicion_graficar(self, marcar_raiz=None):
        try:
            expr, a, b = (self.vars_falsa_posicion[k].get() for k in ['funcion', 'a', 'b'])
            if a == b: a, b = a-1, b+1
            if a > b: a, b = b, a
            rango = b - a
            plot_a, plot_b = a - rango * 0.1, b + rango * 0.1
            if a >= 0 and plot_a < 0: plot_a = 0.0
            
            xs = np.linspace(plot_a, plot_b, 500)
            ys = eval_funcion_vectorial(expr, xs) # Llama a lógica UNIFICADA
            
            self.ax_falsa_posicion.cla()
            self.ax_falsa_posicion.set_title(f"f(x) en [{a:g}, {b:g}]", color=self.COLOR_TEXT)
            self.ax_falsa_posicion.grid(True, linestyle='--', alpha=0.3, color="#555555")
            self.ax_falsa_posicion.plot(xs, ys, linewidth=2, color=self.COLOR_PRIMARY, label='f(x)')
            self.ax_falsa_posicion.axhline(0, color=self.COLOR_TEXT, linewidth=1, alpha=0.5, linestyle='--')
            
            if marcar_raiz is not None:
                try:
                    y_raiz = eval_funcion_escalar(expr, marcar_raiz) # Llama a lógica UNIFICADA
                    self.ax_falsa_posicion.plot([marcar_raiz], [y_raiz], 'o', color=self.COLOR_DANGER, markersize=8, label=f'Raíz ≈ {marcar_raiz:.6f}')
                    self.ax_falsa_posicion.axvline(marcar_raiz, color=self.COLOR_DANGER, linestyle=':', alpha=0.7)
                    legend = self.ax_falsa_posicion.legend(facecolor=self.COLOR_CARD, labelcolor=self.COLOR_TEXT)
                    legend.get_frame().set_edgecolor(self.COLOR_LIGHT)
                except Exception: pass
            self.canvas_falsa_posicion.draw()
        except Exception as e: 
            messagebox.showerror("Error al Graficar", f"{e}")

    def _on_falsa_posicion_limpiar(self):
        self.vars_falsa_posicion['resultado'].set("")
        self.txt_proc_falsa_posicion.configure(state="normal"); self.txt_proc_falsa_posicion.delete("1.0", ctk.END); self.txt_proc_falsa_posicion.configure(state="disabled")
        self.ax_falsa_posicion.cla(); self.ax_falsa_posicion.set_title("f(x)", color=self.COLOR_TEXT); self.ax_falsa_posicion.grid(True, linestyle='--', alpha=0.3, color="#555555"); self.canvas_falsa_posicion.draw()

    # --- Vista Newton-Raphson ---
    def _mostrar_vista_newton_raphson(self):
        content = self.clear_content()
        self.vars_newton_raphson = {
            'funcion_f': ctk.StringVar(value="x**3 - 2*x - 5"), 
            'funcion_df': ctk.StringVar(value="3*x**2 - 2"), 
            'x0': ctk.DoubleVar(value=2.0), 
            'tol': ctk.DoubleVar(value=1e-6), 
            'itmax': ctk.IntVar(value=50), 
            'plot_a': ctk.DoubleVar(value=0.0), 
            'plot_b': ctk.DoubleVar(value=3.0), 
            'resultado': ctk.StringVar(value="")
        }
        
        # --- (Sin cambios en esta sección) ---
        top_card = ctk.CTkFrame(content, corner_radius=10, fg_color=self.COLOR_CARD)
        top_card.pack(fill="x", padx=20, pady=(20, 10))
        top_card.grid_columnconfigure(0, weight=1); top_card.grid_columnconfigure(1, weight=0)
        
        entries_frame = ctk.CTkFrame(top_card, fg_color="transparent")
        entries_frame.grid(row=0, column=0, padx=20, pady=(10, 0), sticky="nsew")
        entries_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(entries_frame, text="f(x) =", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, padx=(0, 10), pady=(10, 5), sticky="e")
        self.entry_func_nr = ctk.CTkEntry(entries_frame, textvariable=self.vars_newton_raphson['funcion_f'], font=("Consolas", 16), height=40)
        self.entry_func_nr.grid(row=0, column=1, columnspan=2, padx=(0, 0), pady=(10, 5), sticky="ew")
        
        ctk.CTkLabel(entries_frame, text="f'(x) =", font=("Segoe UI", 16, "bold")).grid(row=1, column=0, padx=(0, 10), pady=(5, 10), sticky="e")
        self.entry_deriv_nr = ctk.CTkEntry(entries_frame, textvariable=self.vars_newton_raphson['funcion_df'], font=("Consolas", 16), height=40)
        self.entry_deriv_nr.grid(row=1, column=1, padx=(0, 10), pady=(5, 10), sticky="ew")
        
        self.btn_calc_deriv_nr = ctk.CTkButton(
            entries_frame, text="[fx?]", font=("Consolas", 12, "bold"), width=40, height=40,
            fg_color=self.COLOR_LIGHT, text_color="white", hover_color=self.COLOR_ACCENT,
            command=self._on_nr_abrir_calculadora_derivada
        )
        self.btn_calc_deriv_nr.grid(row=1, column=2, padx=(0, 0), pady=(5, 10), sticky="w")
        if not sympy_disponible: self.btn_calc_deriv_nr.configure(state="disabled", text="[X]")
        
        params_frame = ctk.CTkFrame(top_card, fg_color="transparent")
        params_frame.grid(row=0, column=1, rowspan=2, padx=20, pady=10, sticky="ne")
        params_calc = [("x0 =", 'x0'), ("ε =", 'tol'), ("Iter máx =", 'itmax')]
        for i, (label, key) in enumerate(params_calc):
            ctk.CTkLabel(params_frame, text=label, font=("Segoe UI", 12)).grid(row=i, column=0, padx=(5, 5), pady=5, sticky="e")
            ctk.CTkEntry(params_frame, textvariable=self.vars_newton_raphson[key], font=("Consolas", 12), width=100).grid(row=i, column=1, padx=(0, 5), pady=5, sticky="w")
        params_plot = [("Plot a =", 'plot_a'), ("Plot b =", 'plot_b')]
        for i, (label, key) in enumerate(params_plot):
            ctk.CTkLabel(params_frame, text=label, font=("Segoe UI", 12)).grid(row=i, column=2, padx=(15, 5), pady=5, sticky="e")
            ctk.CTkEntry(params_frame, textvariable=self.vars_newton_raphson[key], font=("Consolas", 12), width=100).grid(row=i, column=3, padx=(0, 5), pady=5, sticky="w")
            
        # --- [CAMBIO 1] BOTONES DE ACCIÓN (Estilo unificado) ---
        action_frame = ctk.CTkFrame(top_card, fg_color="transparent")
        action_frame.grid(row=2, column=0, columnspan=2, padx=20, pady=(10, 20), sticky="w")
        
        btn_style = {"height": 35, "font": ("Segoe UI", 12, "bold")}
        
        ctk.CTkButton(action_frame, text="Calcular (Newton-Raphson)", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=self._on_nr_calcular, **btn_style).pack(side="left", padx=(0, 8))
        ctk.CTkButton(action_frame, text="Graficar", fg_color=self.COLOR_DANGER, text_color="white", command=lambda: self._on_nr_graficar(None), **btn_style).pack(side="left", padx=(0, 8))
        ctk.CTkButton(action_frame, text="Limpiar", fg_color=self.COLOR_LIGHT, text_color="white", command=self._on_nr_limpiar, **btn_style).pack(side="left", padx=(0, 8))
        
        # --- [CAMBIO 2] TECLADO MATEMÁTICO (Estilo unificado) ---
        kbd_card = ctk.CTkFrame(content, corner_radius=10, fg_color=self.COLOR_CARD)
        kbd_card.pack(fill="x", padx=20, pady=10)
        
        kbd_frame = ctk.CTkScrollableFrame(kbd_card, orientation="horizontal", height=45, fg_color="transparent") # Altura 45
        kbd_frame.pack(fill="x", padx=10, pady=10)
        
        tokens_row1 = [("x", "x"), ("x²", "**2"), ("x³", "**3"), ("^", "**"), ("(", "("), (")", ")"), ("|x|", "abs("), ("√", "sqrt("), ("exp", "exp("), ("ln", "ln("), ("log", "log("), ("sin(", "sin("), ("cos(", "cos("), ("tan(", "tan("), ("π", "pi"), ("e", "e")]
        
        for txt, ins in tokens_row1: 
            ctk.CTkButton(
                kbd_frame, 
                text=txt, 
                font=("Segoe UI", 12, "bold"), # Fuente negrita
                width=50,                      # Ancho 50
                height=35,                     # Alto 35
                fg_color="#3a3a3a",            # Color Gris Oscuro
                hover_color="#555",
                command=lambda t=ins: self._nr_insert_token(t)
            ).pack(side="left", padx=3)
        
        # --- (Sin cambios en esta sección de resultados/gráfica) ---
        middle_frame = ctk.CTkFrame(content, fg_color="transparent")
        middle_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        middle_frame.grid_columnconfigure(0, weight=1); middle_frame.grid_columnconfigure(1, weight=1); middle_frame.grid_rowconfigure(0, weight=1)
        
        left_frame = ctk.CTkFrame(middle_frame, fg_color="transparent")
        left_frame.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        left_frame.grid_rowconfigure(0, weight=1); left_frame.grid_columnconfigure(0, weight=1)
        
        proc_card = ctk.CTkFrame(left_frame, corner_radius=10, fg_color=self.COLOR_CARD)
        proc_card.grid(row=0, column=0, sticky="nsew")
        ctk.CTkLabel(proc_card, text="Procedimiento", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        self.txt_proc_nr = ctk.CTkTextbox(proc_card, font=("Consolas", 12), wrap="none", state="disabled", fg_color=self.COLOR_BG)
        self.txt_proc_nr.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        res_card = ctk.CTkFrame(left_frame, corner_radius=10, fg_color=self.COLOR_CARD)
        res_card.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        ctk.CTkLabel(res_card, text="Resultado", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        ctk.CTkLabel(res_card, textvariable=self.vars_newton_raphson['resultado'], font=("Consolas", 14, "bold"), text_color="#a6ffea", anchor="w", justify="left").pack(fill="x", padx=15, pady=(0, 15))
        
        graf_card = ctk.CTkFrame(middle_frame, corner_radius=10, fg_color=self.COLOR_CARD)
        graf_card.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        ctk.CTkLabel(graf_card, text="Gráfica de f(x)", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        
        self.fig_nr = Figure(figsize=(5, 4), dpi=100, facecolor=self.COLOR_CARD)
        self.ax_nr = self.fig_nr.add_subplot(111)
        self.ax_nr.set_facecolor(self.COLOR_BG)
        self.ax_nr.tick_params(axis='x', colors=self.COLOR_TEXT); self.ax_nr.tick_params(axis='y', colors=self.COLOR_TEXT)
        for spine in self.ax_nr.spines.values(): spine.set_color(self.COLOR_TEXT)
        self.ax_nr.set_title("f(x)", color=self.COLOR_TEXT)
        self.ax_nr.grid(True, linestyle='--', alpha=0.3, color="#555555")
        self.fig_nr.tight_layout()
        
        self.canvas_nr = FigureCanvasTkAgg(self.fig_nr, master=graf_card)
        self.canvas_nr.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.canvas_nr.draw()

    def _nr_insert_token(self, token: str):
        try:
            widget = self.focus_get()
            if widget in (self.entry_func_nr, self.entry_deriv_nr): 
                widget.insert(ctk.END, token)
                widget.focus_set()
            else: 
                self.entry_func_nr.insert(ctk.END, token)
                self.entry_func_nr.focus_set()
        except Exception: 
            if self.entry_func_nr:
                self.entry_func_nr.insert(ctk.END, token)
                self.entry_func_nr.focus_set()

    def _on_nr_abrir_calculadora_derivada(self):
        if not sympy_disponible:
            messagebox.showerror("Error", "La biblioteca 'sympy' no está instalada.")
            return
            
        win = ctk.CTkToplevel(self)
        win.title("Calculadora de Derivada"); win.configure(fg_color=self.COLOR_CARD); win.resizable(False, False)
        win_w, win_h = 500, 280
        x, y = (self.winfo_screenwidth() // 2) - (win_w // 2), (self.winfo_screenheight() // 2) - (win_h // 2)
        win.geometry(f'{win_w}x{win_h}+{x}+{y}'); win.transient(self); win.grab_set()
        
        ctk.CTkLabel(win, text="Función f(x):", font=("Segoe UI", 12, "bold")).pack(pady=(20, 5), padx=20, anchor="w")
        f_var = ctk.StringVar(value=self.vars_newton_raphson['funcion_f'].get())
        f_entry = ctk.CTkEntry(win, textvariable=f_var, font=("Consolas", 14), height=40)
        f_entry.pack(fill="x", padx=20); f_entry.focus_set(); f_entry.icursor(ctk.END)
        
        ctk.CTkLabel(win, text="Derivada f'(x):", font=("Segoe UI", 12, "bold")).pack(pady=(15, 5), padx=20, anchor="w")
        deriv_var = ctk.StringVar()
        deriv_entry = ctk.CTkEntry(win, textvariable=deriv_var, font=("Consolas", 14), state="readonly", fg_color=self.COLOR_BG, height=40)
        deriv_entry.pack(fill="x", padx=20)
        
        btn_frame = ctk.CTkFrame(win, fg_color="transparent"); btn_frame.pack(fill="x", padx=20, pady=20, side="bottom")
        btn_frame.grid_columnconfigure(0, weight=1); btn_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkButton(btn_frame, text="Calcular Derivada", fg_color=self.COLOR_LIGHT, text_color="white", command=lambda: self._on_nr_calc_deriv_sympy(f_var, deriv_var, win)).grid(row=0, column=0, padx=(0, 5), sticky="ew")
        
        def _usar_y_cerrar(): 
            self.vars_newton_raphson['funcion_df'].set(deriv_var.get())
            win.destroy()
        ctk.CTkButton(btn_frame, text="Usar y Cerrar", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", command=_usar_y_cerrar).grid(row=0, column=1, padx=(5, 0), sticky="ew")

    def _on_nr_calc_deriv_sympy(self, f_var, deriv_var, parent_win):
        try:
            resultado = calcular_derivada_sympy(f_var.get()) # Llama a lógica
            if "Error" in resultado: 
                messagebox.showerror("Error de SymPy", resultado, parent=parent_win)
                deriv_var.set("")
            else: 
                deriv_var.set(resultado)
        except Exception as e: 
            messagebox.showerror("Error", f"Error inesperado: {e}", parent=parent_win)
            deriv_var.set("")

    def _on_nr_calcular(self):
        try:
            expr_f, expr_df, x0, tol, itmax = (self.vars_newton_raphson[k].get() for k in ['funcion_f', 'funcion_df', 'x0', 'tol', 'itmax'])
            
            resultado = resolver_newton_raphson(expr_f, expr_df, x0, tol, itmax) # Llama a lógica
            
            self.txt_proc_nr.configure(state="normal"); self.txt_proc_nr.delete("1.0", ctk.END)
            
            if resultado.get('error_msg'):
                messagebox.showerror("Error de Cálculo", resultado['error_msg'])
                self.txt_proc_nr.insert("1.0", "".join(resultado.get('pasos', [])))
                self.vars_newton_raphson['resultado'].set("ERROR")
                self.txt_proc_nr.configure(state="disabled")
                return
                
            self.txt_proc_nr.insert("1.0", "".join(resultado['pasos']))
            self.txt_proc_nr.configure(state="disabled")
            
            sol, iters, err = resultado['solucion'], resultado['iter'], resultado['error_final']
            self.vars_newton_raphson['resultado'].set(f"NEWTON: x ≈ {sol:.8f} | Iter: {iters} | Error: {err:.2e}")
            
            self.vars_newton_raphson['plot_a'].set(sol - 2.0); self.vars_newton_raphson['plot_b'].set(sol + 2.0)
            self._on_nr_graficar(marcar_raiz=sol)
        except Exception as e: 
            messagebox.showerror("Error", f"Error inesperado en la interfaz: {e}")

    def _on_nr_graficar(self, marcar_raiz=None):
        try:
            expr, a, b = (self.vars_newton_raphson[k].get() for k in ['funcion_f', 'plot_a', 'plot_b'])
            if a == b: x0 = self.vars_newton_raphson['x0'].get(); a, b = x0 - 2.0, x0 + 2.0; self.vars_newton_raphson['plot_a'].set(a); self.vars_newton_raphson['plot_b'].set(b)
            if a > b: a, b = b, a
            rango = b - a; plot_a, plot_b = a - rango * 0.1, b + rango * 0.1
            if a >= 0 and plot_a < 0: plot_a = 0.0
            
            xs = np.linspace(plot_a, plot_b, 500)
            ys = eval_funcion_vectorial(expr, xs) # Llama a lógica UNIFICADA
            
            self.ax_nr.cla()
            self.ax_nr.set_title(f"f(x) en [{a:g}, {b:g}]", color=self.COLOR_TEXT); self.ax_nr.grid(True, linestyle='--', alpha=0.3, color="#555555")
            self.ax_nr.plot(xs, ys, linewidth=2, color=self.COLOR_PRIMARY, label='f(x)')
            self.ax_nr.axhline(0, color=self.COLOR_TEXT, linewidth=1, alpha=0.5, linestyle='--')
            
            if marcar_raiz is not None:
                try:
                    y_raiz = eval_funcion_escalar(expr, marcar_raiz) # Llama a lógica UNIFICADA
                    self.ax_nr.plot([marcar_raiz], [y_raiz], 'o', color=self.COLOR_DANGER, markersize=8, label=f'Raíz ≈ {marcar_raiz:.6f}')
                    self.ax_nr.axvline(marcar_raiz, color=self.COLOR_DANGER, linestyle=':', alpha=0.7)
                    legend = self.ax_nr.legend(facecolor=self.COLOR_CARD, labelcolor=self.COLOR_TEXT); legend.get_frame().set_edgecolor(self.COLOR_LIGHT)
                except Exception: pass
            self.canvas_nr.draw()
        except Exception as e: 
            messagebox.showerror("Error al Graficar", f"{e}")

    def _on_nr_limpiar(self):
        self.vars_newton_raphson['resultado'].set(""); self.vars_newton_raphson['funcion_f'].set(""); self.vars_newton_raphson['funcion_df'].set("")
        self.vars_newton_raphson['x0'].set(0.0); self.vars_newton_raphson['plot_a'].set(0.0); self.vars_newton_raphson['plot_b'].set(0.0)
        self.txt_proc_nr.configure(state="normal"); self.txt_proc_nr.delete("1.0", ctk.END); self.txt_proc_nr.configure(state="disabled")
        self.ax_nr.cla(); self.ax_nr.set_title("f(x)", color=self.COLOR_TEXT); self.ax_nr.grid(True, linestyle='--', alpha=0.3, color="#555555"); self.canvas_nr.draw()

    # --- Vista Secante ---
    def _mostrar_vista_secante(self):
        content = self.clear_content()
        self.vars_secante = {
            'funcion_f': ctk.StringVar(value="exp(-x) - x"), 
            'x0': ctk.DoubleVar(value=0.0), 
            'x1': ctk.DoubleVar(value=1.0), 
            'tol': ctk.DoubleVar(value=1e-6), 
            'itmax': ctk.IntVar(value=50), 
            'plot_a': ctk.DoubleVar(value=-1.0), 
            'plot_b': ctk.DoubleVar(value=2.0), 
            'resultado': ctk.StringVar(value="")
        }
        
        ctk.CTkLabel(content, text="Método: Secante", font=("Segoe UI", 22, "bold"), text_color=self.COLOR_PRIMARY).pack(anchor="w", padx=22, pady=(18, 5))
        top_card = ctk.CTkFrame(content, corner_radius=10, fg_color=self.COLOR_CARD)
        top_card.pack(fill="x", padx=20, pady=(20, 10))
        
        f_frame = ctk.CTkFrame(top_card, fg_color="transparent")
        f_frame.pack(fill="x", padx=20, pady=(20, 10))
        ctk.CTkLabel(f_frame, text="f(x) =", font=("Segoe UI", 16, "bold")).pack(side="left", padx=(0, 10))
        self.entry_func_secante = ctk.CTkEntry(f_frame, textvariable=self.vars_secante['funcion_f'], font=("Consolas", 16), height=40)
        self.entry_func_secante.pack(side="left", fill="x", expand=True)
        
        controls_frame = ctk.CTkFrame(top_card, fg_color="transparent")
        controls_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        def create_param_entry(parent, label_text, var_key, width):
            ctk.CTkLabel(parent, text=label_text, font=("Segoe UI", 12)).pack(side="left", padx=(10, 2))
            ctk.CTkEntry(parent, textvariable=self.vars_secante[var_key], font=("Consolas", 12), width=width).pack(side="left")
            
        create_param_entry(controls_frame, "x₀ =", 'x0', 80); create_param_entry(controls_frame, "x₁ =", 'x1', 80); create_param_entry(controls_frame, "ε =", 'tol', 80); create_param_entry(controls_frame, "Iter máx =", 'itmax', 60); create_param_entry(controls_frame, "Plot a =", 'plot_a', 80); create_param_entry(controls_frame, "Plot b =", 'plot_b', 80)
        
        # --- [CAMBIO 1] BOTONES DE ACCIÓN (Estilo unificado) ---
        buttons_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        buttons_frame.pack(side="right", fill="x", expand=True, padx=(10, 0))
        
        btn_style = {"height": 35, "font": ("Segoe UI", 12, "bold")}
        
        ctk.CTkButton(buttons_frame, text="Limpiar", fg_color=self.COLOR_LIGHT, text_color="white", width=80, command=self._on_secante_limpiar, **btn_style).pack(side="right", padx=(5, 0))
        ctk.CTkButton(buttons_frame, text="Graficar", fg_color=self.COLOR_DANGER, text_color="white", width=80, command=lambda: self._on_secante_graficar(None), **btn_style).pack(side="right", padx=(5, 0))
        ctk.CTkButton(buttons_frame, text="Sugerir", fg_color=self.COLOR_SUCCESS, text_color="white", width=80, command=self._on_secante_sugerir, **btn_style).pack(side="right", padx=(5, 0))
        ctk.CTkButton(buttons_frame, text="Calcular", fg_color=self.COLOR_PRIMARY, text_color="black", hover_color="#33D1FF", width=80, command=self._on_secante_calcular, **btn_style).pack(side="right", padx=(5, 0))
        
        # --- [CAMBIO 2] TECLADO MATEMÁTICO (Estilo unificado) ---
        kbd_card = ctk.CTkFrame(content, corner_radius=10, fg_color=self.COLOR_CARD)
        kbd_card.pack(fill="x", padx=20, pady=10)
        
        kbd_frame = ctk.CTkScrollableFrame(kbd_card, orientation="horizontal", height=45, fg_color="transparent") # Altura 45
        kbd_frame.pack(fill="x", padx=10, pady=10)
        
        tokens_row1 = [("x", "x"), ("x²", "**2"), ("x³", "**3"), ("^", "**"), ("(", "("), (")", ")"), ("|x|", "abs("), ("√", "sqrt("), ("exp", "exp("), ("ln", "ln("), ("log", "log("), ("sin(", "sin("), ("cos(", "cos("), ("tan(", "tan("), ("π", "pi"), ("e", "e")]
        
        for txt, ins in tokens_row1: 
            ctk.CTkButton(
                kbd_frame, 
                text=txt, 
                font=("Segoe UI", 12, "bold"), # Fuente negrita
                width=50,                      # Ancho 50
                height=35,                     # Alto 35
                fg_color="#3a3a3a",            # Color Gris Oscuro
                hover_color="#555",
                command=lambda t=ins: self._secante_insert_token(t)
            ).pack(side="left", padx=3)
        
        # --- (Sin cambios en esta sección de resultados/gráfica) ---
        middle_frame = ctk.CTkFrame(content, fg_color="transparent")
        middle_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        middle_frame.grid_columnconfigure(0, weight=1); middle_frame.grid_columnconfigure(1, weight=1); middle_frame.grid_rowconfigure(0, weight=1)
        
        left_frame = ctk.CTkFrame(middle_frame, fg_color="transparent")
        left_frame.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        left_frame.grid_rowconfigure(0, weight=1); left_frame.grid_columnconfigure(0, weight=1)
        
        proc_card = ctk.CTkFrame(left_frame, corner_radius=10, fg_color=self.COLOR_CARD)
        proc_card.grid(row=0, column=0, sticky="nsew")
        ctk.CTkLabel(proc_card, text="Procedimiento", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        self.txt_proc_secante = ctk.CTkTextbox(proc_card, font=("Consolas", 12), wrap="none", state="disabled", fg_color=self.COLOR_BG)
        self.txt_proc_secante.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        res_card = ctk.CTkFrame(left_frame, corner_radius=10, fg_color=self.COLOR_CARD)
        res_card.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        ctk.CTkLabel(res_card, text="Resultado", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        ctk.CTkLabel(res_card, textvariable=self.vars_secante['resultado'], font=("Consolas", 14, "bold"), text_color="#a6ffea", anchor="w", justify="left").pack(fill="x", padx=15, pady=(0, 15))
        
        graf_card = ctk.CTkFrame(middle_frame, corner_radius=10, fg_color=self.COLOR_CARD)
        graf_card.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        ctk.CTkLabel(graf_card, text="Gráfica de f(x)", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        
        self.fig_secante = Figure(figsize=(5, 4), dpi=100, facecolor=self.COLOR_CARD)
        self.ax_secante = self.fig_secante.add_subplot(111)
        self.ax_secante.set_facecolor(self.COLOR_BG)
        self.ax_secante.tick_params(axis='x', colors=self.COLOR_TEXT); self.ax_secante.tick_params(axis='y', colors=self.COLOR_TEXT)
        for spine in self.ax_secante.spines.values(): spine.set_color(self.COLOR_TEXT)
        self.ax_secante.set_title("f(x)", color=self.COLOR_TEXT)
        self.ax_secante.grid(True, linestyle='--', alpha=0.3, color="#555555")
        self.fig_secante.tight_layout()
        
        self.canvas_secante = FigureCanvasTkAgg(self.fig_secante, master=graf_card)
        self.canvas_secante.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.canvas_secante.draw()

    def _secante_insert_token(self, token: str):
        if self.entry_func_secante: 
            self.entry_func_secante.insert(ctk.END, token)
            self.entry_func_secante.focus_set()

    def _on_secante_sugerir(self):
        try:
            expr, a, b = (self.vars_secante[k].get() for k in ['funcion_f', 'plot_a', 'plot_b'])
            resultado = buscar_intervalo_signo(expr, a, b) # Llama a lógica
            if resultado['encontrado']:
                self.vars_secante['x0'].set(resultado['x0']); self.vars_secante['x1'].set(resultado['x1'])
                messagebox.showinfo("Valores Encontrados", resultado['msg'])
            else: 
                messagebox.showwarning("Búsqueda Sin Éxito", resultado['msg'])
        except Exception as e: 
            messagebox.showerror("Error en Búsqueda", f"Error inesperado: {e}")

    def _on_secante_calcular(self):
        try:
            expr_f, x0, x1, tol, itmax = (self.vars_secante[k].get() for k in ['funcion_f', 'x0', 'x1', 'tol', 'itmax'])
            
            resultado = resolver_secante(expr_f, x0, x1, tol, itmax) # Llama a lógica
            
            self.txt_proc_secante.configure(state="normal"); self.txt_proc_secante.delete("1.0", ctk.END)
            
            if resultado.get('error_msg'):
                messagebox.showerror("Error de Cálculo", resultado['error_msg'])
                self.txt_proc_secante.insert("1.0", "".join(resultado.get('pasos', [])))
                self.vars_secante['resultado'].set("ERROR")
                self.txt_proc_secante.configure(state="disabled")
                return
                
            self.txt_proc_secante.insert("1.0", "".join(resultado['pasos']))
            self.txt_proc_secante.configure(state="disabled")
            
            sol, iters, err = resultado['solucion'], resultado['iter'], resultado['error_final']
            self.vars_secante['resultado'].set(f"SECANTE: x ≈ {sol:.8f} | Iter: {iters} | Error: {err:.2e}")
            self._on_secante_graficar(marcar_raiz=sol)
        except Exception as e: 
            messagebox.showerror("Error", f"Error inesperado en la interfaz: {e}")

    def _on_secante_graficar(self, marcar_raiz=None):
        try:
            expr, a, b = (self.vars_secante[k].get() for k in ['funcion_f', 'plot_a', 'plot_b'])
            if a == b: x0 = self.vars_secante['x0'].get(); a, b = x0 - 2.0, x0 + 2.0; self.vars_secante['plot_a'].set(a); self.vars_secante['plot_b'].set(b)
            if a > b: a, b = b, a
            rango = b - a; plot_a, plot_b = a - rango * 0.1, b + rango * 0.1
            if a >= 0 and plot_a < 0: plot_a = 0.0
            
            xs = np.linspace(plot_a, plot_b, 500)
            ys = eval_funcion_vectorial(expr, xs) # Llama a lógica UNIFICADA
            
            self.ax_secante.cla()
            self.ax_secante.set_title(f"f(x) en [{a:g}, {b:g}]", color=self.COLOR_TEXT); self.ax_secante.grid(True, linestyle='--', alpha=0.3, color="#555555")
            self.ax_secante.plot(xs, ys, linewidth=2, color=self.COLOR_PRIMARY, label='f(x)')
            self.ax_secante.axhline(0, color=self.COLOR_TEXT, linewidth=1, alpha=0.5, linestyle='--')
            
            if marcar_raiz is not None:
                try:
                    y_raiz = eval_funcion_escalar(expr, marcar_raiz) # Llama a lógica UNIFICADA
                    self.ax_secante.plot([marcar_raiz], [y_raiz], 'o', color=self.COLOR_DANGER, markersize=8, label=f'Raíz ≈ {marcar_raiz:.6f}')
                    self.ax_secante.axvline(marcar_raiz, color=self.COLOR_DANGER, linestyle=':', alpha=0.7)
                    legend = self.ax_secante.legend(facecolor=self.COLOR_CARD, labelcolor=self.COLOR_TEXT); legend.get_frame().set_edgecolor(self.COLOR_LIGHT)
                except Exception: pass
            self.canvas_secante.draw()
        except Exception as e: 
            messagebox.showerror("Error al Graficar", f"{e}")

    def _on_secante_limpiar(self):
        self.vars_secante['resultado'].set(""); self.vars_secante['funcion_f'].set(""); self.vars_secante['x0'].set(0.0); self.vars_secante['x1'].set(1.0); self.vars_secante['plot_a'].set(0.0); self.vars_secante['plot_b'].set(0.0)
        self.txt_proc_secante.configure(state="normal"); self.txt_proc_secante.delete("1.0", ctk.END); self.txt_proc_secante.configure(state="disabled")
        self.ax_secante.cla(); self.ax_secante.set_title("f(x)", color=self.COLOR_TEXT); self.ax_secante.grid(True, linestyle='--', alpha=0.3, color="#555555"); self.canvas_secante.draw()


# ================================================================
#                        EJECUCION PRINCIPAL
# ================================================================
if __name__ == "__main__":
    app = CalculadoraApp()
    app.mainloop()