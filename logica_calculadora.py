from fractions import Fraction
import math
import numpy as np
import re
import sympy # <-- Se importa aquí para la función de derivada

# ============================================================================
#
#  SECCIÓN 1: UTILIDADES Y PARSEO DE FUNCIONES
#  Funciones auxiliares generales usadas en todo el archivo.
#
# ============================================================================

# ----------------------------------------------------------------------------
#  Sub-sección 1.1: Utilidades de Matrices y Números
# ----------------------------------------------------------------------------

def es_casi_cero(numero, tolerancia=1e-9):
    """Verifica si un número es prácticamente cero."""
    return abs(numero) < tolerancia

def formatea_num(numero, tolerancia=1e-9):
    """Formatea un número para impresión clara en pantalla."""
    if es_casi_cero(numero, tolerancia):
        return "0"
    entero = int(round(numero))
    if abs(numero - entero) < tolerancia:
        return str(entero)
    return f"{numero:.4f}"

def formatea_fraccion(numero, tolerancia=1e-9):
    """
    Formatea un número mostrando su fracción si es decimal.
    Ejemplo: 1.5 -> "3/2 ≈ 1.5000"
    """
    # Si es cero
    if es_casi_cero(numero, tolerancia):
        return "0"
    
    # Si es entero
    entero = int(round(numero))
    if abs(numero - entero) < tolerancia:
        return str(entero)
    
    # Si es decimal, intentamos fracción
    try:
        # limit_denominator encuentra la fracción más cercana con un denominador razonable
        frac = Fraction(numero).limit_denominator(10000)
        # Si encontró una fracción "bonita" (denominador no muy gigante)
        if frac.denominator < 10000:
            return f"{frac.numerator}/{frac.denominator} ≈ {numero:.4f}"
    except:
        pass
        
    # Si falla o es un decimal muy raro, devolvemos solo el decimal
    return f"{numero:.4f}"

def copia_profunda(matriz):
    """Crea una copia PROFUNDA de la matriz."""
    return [fila[:] for fila in matriz]

def matriz_a_string(matriz, is_system=False):
    """Convierte una matriz en un texto legible."""
    if not matriz:
        return "[ ]"
        
    filas = len(matriz)
    columnas = 0
    if filas > 0:
        columnas = len(matriz[0])
    
    if columnas == 0:
         return "[]" # Matriz vacía o fila vacía

    salida = []

    for i in range(filas):
        if is_system and columnas > 1:
            izquierda = " ".join(formatea_num(matriz[i][j]) for j in range(columnas - 1))
            derecha = formatea_num(matriz[i][columnas - 1])
            salida.append(f"[ {izquierda} | {derecha} ]")
        else:
            fila_str = " ".join(formatea_num(matriz[i][j]) for j in range(columnas))
            salida.append(f"[ {fila_str} ]")

    return "\n".join(salida)

def convertir_valor(texto):
    """
    Convierte texto a número con inteligencia para ecuaciones.
    Soporta:
    - "4x" -> 4.0
    - "-2y" -> -2.0
    - "x" -> 1.0
    - "-z" -> -1.0
    - "" (vacío) -> 0.0
    - Fracciones "1/2x" -> 0.5
    """
    # 1. Limpieza básica
    texto = str(texto).strip().lower()
    
    # 2. Si la celda está vacía, asumimos que es 0 (como en la foto)
    if not texto:
        return 0.0

    # 3. Manejo de coeficientes implícitos (cuando solo escribes la letra)
    # Ejemplo: "x", "y", "z" -> es un 1
    if texto.isalpha() and len(texto) == 1:
        return 1.0
    
    # Ejemplo: "-x", "-y" -> es un -1
    if texto.startswith("-") and len(texto) == 2 and texto[1].isalpha():
        return -1.0
        
    # Ejemplo: "+x" -> es un 1
    if texto.startswith("+") and len(texto) == 2 and texto[1].isalpha():
        return 1.0

    # 4. Eliminar las letras (a-z) para dejar solo el número
    # Esto convierte "4x" en "4", "-2y" en "-2", "1/2z" en "1/2"
    texto_limpio = re.sub(r'[a-z]', '', texto)

    # Si después de limpiar queda algo raro (ej: solo un signo "-"), devolvemos error o 0
    if not texto_limpio or texto_limpio == "-" or texto_limpio == "+":
         # Caso borde: si el usuario escribió algo como "2x +", ignoramos errores complejos y retornamos 0 o fallamos.
         # Para robustez, intentaremos seguir, si falla el float lanzará el error abajo.
         pass 

    # 5. Conversión numérica (Mantiene tu lógica original de fracciones y floats)
    if "/" in texto_limpio:
        try:
            numerador, denominador = texto_limpio.split("/")
            num = float(numerador)
            den = float(denominador)
            if den == 0:
                raise ValueError("División por cero en fracción.")
            return num / den
        except Exception:
            raise ValueError(f"Fracción inválida: {texto}")
    
    try:
        return float(texto_limpio)
    except ValueError:
        # Esto captura errores si el usuario escribe cosas como "hola" o "x+y" en una sola celda
        raise ValueError(f"Valor numérico inválido: {texto}")

# ----------------------------------------------------------------------------
#  Sub-sección 1.2: Parseo y Evaluación de Funciones f(x)
#  (CONJUNTO ÚNICO Y UNIFICADO para todos los métodos numéricos)
# ----------------------------------------------------------------------------

def normalize_funcion(expr: str) -> str:
    """
    Normaliza/expande la expresión de usuario para permitir escritura flexible.
    (VERSIÓN UNIFICADA Y CORREGIDA)
    """
    if expr is None:
        return ""
    expr = str(expr).strip()

    # 0) Reemplazos básicos de caracteres y Unicode
    expr = (expr.replace("π", "pi").replace("√", "sqrt")
                .replace("×", "*").replace("÷", "/").replace("−", "-").replace("·", "*"))
    expr = expr.replace("^", "**")
    expr = expr.replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-")
    expr = re.sub(r"[\u00A0\u2007\u202F\u2009\u200A\u200B\u200C\u200D]", "", expr)

    # 1) Manejo de Superíndices (x² -> x**2)
    supers = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
    def _sup_to_pow(match):
        base = match.group(1)
        sup = match.group(2).translate(supers)
        return f"{base}**{sup}"
    expr = re.sub(r"([A-Za-z0-9\)])([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)", _sup_to_pow, expr)

    # 2) PROTECCIÓN DE FUNCIONES Y CONSTANTES
    # Usamos placeholders únicos para evitar que la lógica de multiplicación implícita
    # rompa palabras como "exp" (e*x*p) o "cos" (c*o*s).
    placeholders = {
        "sin": "##SIN##", "cos": "##COS##", "tan": "##TAN##",
        "asin": "##ASIN##", "acos": "##ACOS##", "atan": "##ATAN##",
        "sinh": "##SINH##", "cosh": "##COSH##", "tanh": "##TANH##",
        "ln": "##LN##", "log10": "##LOG10##", "log2": "##LOG2##", "log": "##LOG##",
        "exp": "##EXP##", "sqrt": "##SQRT##", "abs": "##ABS##",
        "floor": "##FLOOR##", "ceil": "##CEIL##",
        "pi": "##PI##" # Protegemos pi también
        # Nota: 'e' se maneja con cuidado abajo
    }
    
    # Reemplazar nombres de funciones por placeholders
    # Ordenamos por longitud descendente para que "log10" se reemplace antes que "log"
    for func, holder in sorted(placeholders.items(), key=lambda x: -len(x[0])):
        expr = re.sub(rf'\b{func}\b', holder, expr)

    # 3) Multiplicación Implícita (Aplicar SOLO sobre lo que queda: números, 'x', 'e', paréntesis)
    
    # a) Número seguido de variable 'x', constante 'e' o paréntesis: 2x -> 2*x, 2( -> 2*(
    #    Ojo: 'e' solo si es la constante, no parte de un placeholder (los placeholders tienen #)
    expr = re.sub(r'(?<=\d)\s*(?=[xe(])', '*', expr)
    
    # b) 'x' o 'e' seguido de número o paréntesis: x2 -> x*2, e( -> e*(
    expr = re.sub(r'(?<=[xe])\s*(?=[0-9(])', '*', expr)
    
    # c) Paréntesis de cierre seguido de número, variable o paréntesis de apertura: )x -> )*x
    expr = re.sub(r'\)\s*(?=[0-9xe(])', ')*', expr)

    # d) Variable/Número/Cierre seguido de Placeholder (función): xsin -> x*sin
    #    Detectamos el inicio del placeholder "##"
    expr = re.sub(r'(?<=[0-9xe)])\s*(?=##)', '*', expr)

    # 4) RESTAURACIÓN Y FORMATO FINAL
    
    # Restaurar los nombres de las funciones
    for func, holder in placeholders.items():
        expr = expr.replace(holder, func)

    # Asegurar paréntesis en funciones si faltan (ej: sqrt x -> sqrt(x))
    # Esto es más seguro hacerlo AHORA que los nombres están restaurados
    funcs_pattern = "|".join(placeholders.keys())
    # Regex: busca función seguida de espacio y algo que NO sea un paréntesis de apertura
    expr = re.sub(rf'\b({funcs_pattern})\s+([a-zA-Z0-9_.]+)', r'\1(\2)', expr)

    # Manejo especial para la constante 'e' vs 'exp'
    # Si queda una 'e' sola que no es parte de 'exp' (ya restaurado), es la constante de Euler
    # Pero como ya protegimos 'exp', cualquier 'e' suelta es la constante o variable.
    # Python entiende 'math.e', pero eval usa 'e' del contexto. 
    # Generalmente no necesitamos cambiar 'e' a 'math.e' si el entorno de eval tiene 'e'.
    
    return expr

def eval_funcion_escalar(expr_str: str, x_val):
    """
    Evalúa la expresión normalizada para un solo valor 'x'.
    (VERSIÓN UNIFICADA)
    """
    expr = normalize_funcion(expr_str)
    if not expr.strip():
        raise ValueError("Ingrese una función f(x).")
    
    env = {
        "sin": math.sin, "cos": math.cos, "tan": math.tan,
        "asin": math.asin, "acos": math.acos, "atan": math.atan,
        "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
        "log": math.log, "ln": math.log, "log10": math.log10, "log2": math.log2,
        "exp": math.exp, "sqrt": math.sqrt, "abs": abs, "pow": pow,
        "pi": math.pi, "e": math.e, "floor": math.floor, "ceil": math.ceil,
        "degrees": math.degrees, "radians": math.radians,
        "x": x_val, "math": math
    }
    
    try:
        return eval(expr, {"__builtins__": None}, env)
    except Exception as e:
        raise ValueError(f"Error al evaluar f({x_val}): {e}\nExpresión normalizada: '{expr}'")

def eval_funcion_vectorial(expr_str: str, xs: np.ndarray):
    """
    Evalúa la expresión normalizada para un vector 'x' (para gráficas).
    (VERSIÓN UNIFICADA)
    """
    expr = normalize_funcion(expr_str)
    if not expr.strip():
        raise ValueError("Ingrese una función f(x).")
    
    env = {
        "sin": np.sin, "cos": np.cos, "tan": np.tan,
        "asin": np.arcsin, "acos": np.arccos, "atan": np.arctan,
        "sinh": np.sinh, "cosh": np.cosh, "tanh": np.tanh,
        "log": np.log, "ln": np.log, "log10": np.log10, "log2": np.log2,
        "exp": np.exp, "sqrt": np.sqrt, "abs": np.abs, "pow": np.power,
        "pi": np.pi, "e": np.e, "floor": np.floor, "ceil": np.ceil,
        "degrees": np.degrees, "radians": np.radians,
        "x": xs, "np": np
    }
    
    try:
        with np.errstate(divide='ignore', invalid='ignore'):
            resultado = eval(expr, {"__builtins__": None}, env)
            if isinstance(resultado, (int, float)):
                return np.full_like(xs, resultado, dtype=float)
            return np.asarray(resultado, dtype=float)
    except Exception as e:
        raise ValueError(f"Error al evaluar vector: {e}\nExpresión normalizada: '{expr}'")


# ============================================================================
#
#  SECCIÓN 2: OPERACIONES BÁSICAS DE MATRICES
#
# ============================================================================

def calcular_operaciones_matrices(matriz_a, matriz_b, operacion):
    """Realiza la suma, resta, multiplicación o transpuesta de matrices."""

    # ================== SUMA / RESTA ==================
    if operacion in ("Suma", "Resta"):
        if len(matriz_a) != len(matriz_b) or len(matriz_a[0]) != len(matriz_b[0]):
            return {"error": "Las matrices deben tener las mismas dimensiones para la suma/resta."}

        filas = len(matriz_a)
        columnas = len(matriz_a[0])
        
        if operacion == "Suma":
            resultado = [
                [matriz_a[i][j] + matriz_b[i][j] for j in range(columnas)]
                for i in range(filas)
            ]
        else: # Resta
             resultado = [
                [matriz_a[i][j] - matriz_b[i][j] for j in range(columnas)]
                for i in range(filas)
            ]
        return {"resultado": resultado}

    # ================== MULTIPLICACIÓN ==================
    elif operacion == "Multiplicacion":
        if len(matriz_a[0]) != len(matriz_b):
            return {"error": "El número de columnas de A debe ser igual al número de filas de B."}

        filas_a = len(matriz_a)
        columnas_a = len(matriz_a[0])
        columnas_b = len(matriz_b[0])

        resultado = [
            [
                sum(matriz_a[i][k] * matriz_b[k][j] for k in range(columnas_a))
                for j in range(columnas_b)
            ]
            for i in range(filas_a)
        ]
        return {"resultado": resultado}

    # ================== TRANSPUESTA ==================
    elif operacion == "transpuesta":
        if matriz_a is None or not matriz_a:
            return {"error": "Debes proporcionar una matriz válida."}

        filas = len(matriz_a)
        columnas = len(matriz_a[0])

        pasos = []
        pasos.append("Matriz original A:\n" + matriz_a_string(matriz_a))
        pasos.append("Regla: (Las filas de A se convierten en columnas).")

        transpuesta = [[matriz_a[j][i] for j in range(filas)] for i in range(columnas)]

        for i in range(columnas):
            fila_original = [matriz_a[j][i] for j in range(filas)]
            pasos.append(f"Fila {i+1} = Columna {i+1} de A → {fila_original}")

        pasos.append("Resultado final:\n" + matriz_a_string(transpuesta))
        return {"resultado": transpuesta, "pasos": pasos}

    else:
        return {"error": "Operación no reconocida."}
    
# ============================================================================
#  NUEVAS FUNCIONES PARA ESCALARES Y CADENA 
# ============================================================================

def multiplicar_matriz_escalar(matriz, escalar):
    """Multiplica cada elemento de una matriz por un escalar."""
    filas = len(matriz)
    columnas = len(matriz[0])
    resultado = []
    for i in range(filas):
        fila_nueva = []
        for j in range(columnas):
            val = matriz[i][j] * escalar
            # Corrección de -0.0 visual
            if es_casi_cero(val): val = 0.0
            fila_nueva.append(val)
        resultado.append(fila_nueva)
    return resultado

def resolver_operaciones_cadena(lista_matrices_data, tipo_operacion):
    """
    Resuelve una operación en cadena con escalares.
    lista_matrices_data: Lista de tuplas/diccionarios [{'matriz': M, 'escalar': k}, ...]
    tipo_operacion: 'Suma' (incluye restas si escalar es negativo) o 'Multiplicacion'
    """
    if not lista_matrices_data:
        return {"error": "No hay matrices para operar."}

    pasos = ["=== Operación en Cadena ==="]
    
    # 1. Aplicar escalares a todas las matrices primero
    matrices_procesadas = []
    for idx, item in enumerate(lista_matrices_data):
        m = item['matriz']
        k = item['escalar']
        
        if not es_casi_cero(k - 1.0): # Si el escalar no es 1
            pasos.append(f"\nAplicando escalar {formatea_num(k)} a Matriz {idx+1}:")
            m_escalada = multiplicar_matriz_escalar(m, k)
            pasos.append(matriz_a_string(m_escalada))
            matrices_procesadas.append(m_escalada)
        else:
            matrices_procesadas.append(m)

    # 2. Realizar la operación acumulativa
    resultado_acumulado = matrices_procesadas[0]
    
    for i in range(1, len(matrices_procesadas)):
        matriz_siguiente = matrices_procesadas[i]
        
        if tipo_operacion == "Suma":
            pasos.append(f"\nSumando Resultado Parcial + Matriz {i+1}:")
            # Validación dimensional
            if (len(resultado_acumulado) != len(matriz_siguiente) or 
                len(resultado_acumulado[0]) != len(matriz_siguiente[0])):
                return {"error": f"Dimensiones incompatibles en el paso {i+1} (Suma)."}
                
            res_op = calcular_operaciones_matrices(resultado_acumulado, matriz_siguiente, "Suma")
            
        elif tipo_operacion == "Multiplicacion":
            pasos.append(f"\nMultiplicando Resultado Parcial * Matriz {i+1}:")
            # Validación dimensional (Col A == Fil B)
            if len(resultado_acumulado[0]) != len(matriz_siguiente):
                return {"error": f"Dimensiones incompatibles en el paso {i+1}: ({len(resultado_acumulado)}x{len(resultado_acumulado[0])}) * ({len(matriz_siguiente)}x{len(matriz_siguiente[0])})."}
                
            res_op = calcular_operaciones_matrices(resultado_acumulado, matriz_siguiente, "Multiplicacion")
            
        if "error" in res_op:
            return res_op
            
        resultado_acumulado = res_op["resultado"]
        pasos.append(matriz_a_string(resultado_acumulado))

    return {"resultado": resultado_acumulado, "pasos": pasos}


# ============================================================================
#
#  SECCIÓN 3: SISTEMAS DE ECUACIONES LINEALES
#
# ============================================================================
# ----------------------------------------------------------------------------
#  3.1: Método de Eliminación de Filas (Forma Escalonada)
# ----------------------------------------------------------------------------
def resolver_eliminacion_filas(matriz_entrada):
    """Resuelve un sistema de ecuaciones por eliminación de filas (Echelon)."""
    matriz = copia_profunda(matriz_entrada)
    filas = len(matriz)
    columnas = len(matriz[0]) - 1
    pasos = [f"Matriz original:\n{matriz_a_string(matriz, is_system=True)}"]

    fila_pivote = 0
    for indice_columna in range(columnas):
        if fila_pivote >= filas:
            break

        # 1) Buscar pivote
        mejor_fila = fila_pivote
        while mejor_fila < filas and es_casi_cero(matriz[mejor_fila][indice_columna]):
            mejor_fila += 1

        if mejor_fila == filas:
            pasos.append(f"Paso: La columna {indice_columna+1} es cero. Se salta.")
            continue

        # 2) Intercambiar
        if mejor_fila != fila_pivote:
            matriz[fila_pivote], matriz[mejor_fila] = matriz[mejor_fila], matriz[fila_pivote]
            pasos.append(f"Paso: F{fila_pivote+1} <-> F{mejor_fila+1}")
            pasos.append(matriz_a_string(matriz, is_system=True))

        # 3) Normalizar pivote a 1
        pivote = matriz[fila_pivote][indice_columna]
        if not es_casi_cero(pivote) and not es_casi_cero(pivote - 1):
            pasos.append(f"Paso: F{fila_pivote+1} := F{fila_pivote+1} / {formatea_num(pivote)}")
            for j in range(indice_columna, columnas + 1):
                matriz[fila_pivote][j] /= pivote
            pasos.append(matriz_a_string(matriz, is_system=True))

        # 4) Eliminar hacia ABAJO
        for indice_fila in range(fila_pivote + 1, filas):
            factor = matriz[indice_fila][indice_columna]
            if not es_casi_cero(factor):
                signo = "-" if factor >= 0 else "+"
                factor_absoluto = formatea_num(abs(factor))
                pasos.append(f"Paso: F{indice_fila+1} := F{indice_fila+1} {signo} {factor_absoluto} * F{fila_pivote+1}")
                for indice_j in range(indice_columna, columnas + 1):
                    matriz[indice_fila][indice_j] -= factor * matriz[fila_pivote][indice_j]
                pasos.append(matriz_a_string(matriz, is_system=True))

        fila_pivote += 1

    pasos.append("\nMatriz en forma escalonada (Echelon):\n" + matriz_a_string(matriz, is_system=True))

    inconsistente = False
    for indice_fila in range(filas):
        fila_ceros = all(es_casi_cero(matriz[indice_fila][j]) for j in range(columnas))
        if fila_ceros and not es_casi_cero(matriz[indice_fila][columnas]):
            inconsistente = True
            break

    if inconsistente:
        return {"tipo_solucion": "Inconsistente", "solucion": None, "pasos": pasos}

    conteo_pivotes = 0
    for indice_fila in range(filas):
        if any(not es_casi_cero(matriz[indice_fila][j]) for j in range(columnas)):
            conteo_pivotes += 1

    if conteo_pivotes < columnas:
        return {"tipo_solucion": "Infinita", "solucion": None, "pasos": pasos}

    solucion = [0.0] * columnas
    for i in range(columnas - 1, -1, -1):
        solucion[i] = matriz[i][columnas]
        for j in range(i + 1, columnas):
            solucion[i] -= matriz[i][j] * solucion[j]
        
        if not es_casi_cero(matriz[i][i]):
            solucion[i] /= matriz[i][i]

    # --- CAMBIO AQUÍ: Usamos formatea_fraccion en el retorno ---
    return {
        "tipo_solucion": "Única", 
        "solucion": [formatea_fraccion(s) for s in solucion], 
        "pasos": pasos
    }
# ----------------------------------------------------------------------------
#  3.2: Método de Gauss-Jordan (Forma RREF)
# ----------------------------------------------------------------------------
def resolver_gauss_jordan(matriz_entrada):
    """Resuelve un sistema por Gauss-Jordan (RREF) enseñando sus pasos."""
    matriz = copia_profunda(matriz_entrada)
    filas = len(matriz)
    columnas = len(matriz[0]) - 1
    pasos = [f"Matriz original:\n{matriz_a_string(matriz, is_system=True)}"]
    columnas_pivote = []

    fila_pivote = 0
    for indice_columna in range(columnas):
        if fila_pivote >= filas:
            break
        
        mejor_fila = fila_pivote
        maximo_absoluto = abs(matriz[mejor_fila][indice_columna])
        for indice_fila in range(fila_pivote + 1, filas):
            if abs(matriz[indice_fila][indice_columna]) > maximo_absoluto:
                maximo_absoluto = abs(matriz[indice_fila][indice_columna])
                mejor_fila = indice_fila

        if es_casi_cero(maximo_absoluto):
            pasos.append(f"\nColumna {indice_columna+1}: No hay pivote (todos ceros). Variable libre: x{indice_columna+1}.")
            continue

        if mejor_fila != fila_pivote:
            pasos.append(f"\nPaso: F{fila_pivote+1} <-> F{mejor_fila+1}")
            matriz[fila_pivote], matriz[mejor_fila] = matriz[mejor_fila], matriz[fila_pivote]
            pasos.append(matriz_a_string(matriz, is_system=True))

        pivote = matriz[fila_pivote][indice_columna]
        if not es_casi_cero(pivote - 1):
            pasos.append(f"\nPaso: F{fila_pivote+1} := (1/{formatea_num(pivote)}) * F{fila_pivote+1}")
            for j in range(indice_columna, columnas + 1):
                matriz[fila_pivote][j] /= pivote
            pasos.append(matriz_a_string(matriz, is_system=True))

        pasos.append(f"\nPaso: Anulando otras entradas en la columna {indice_columna+1}.")
        for indice_fila in range(filas):
            if indice_fila == fila_pivote:
                continue
            factor = matriz[indice_fila][indice_columna]
            if not es_casi_cero(factor):
                signo = "-" if factor >= 0 else "+"
                factor_absoluto = formatea_num(abs(factor))
                pasos.append(f"  F{indice_fila+1} := F{indice_fila+1} {signo} {factor_absoluto} * F{fila_pivote+1}")
                for indice_j in range(indice_columna, columnas + 1):
                    matriz[indice_fila][indice_j] -= factor * matriz[fila_pivote][indice_j]
        pasos.append(matriz_a_string(matriz, is_system=True))

        columnas_pivote.append(indice_columna)
        fila_pivote += 1

    for i in range(filas):
        for j in range(columnas + 1):
            if es_casi_cero(matriz[i][j]):
                matriz[i][j] = 0.0

    inconsistente = any(
        all(es_casi_cero(matriz[i][j]) for j in range(columnas))
        and not es_casi_cero(matriz[i][columnas])
        for i in range(filas)
    )

    if inconsistente:
        tipo = "Inconsistente"
        solucion = None
    elif len(columnas_pivote) == columnas:
        tipo = "Única"
        # --- CAMBIO AQUÍ: Usamos formatea_fraccion ---
        solucion = [formatea_fraccion(matriz[i][columnas]) for i in range(columnas)]
    else:
        tipo = "Infinita"
        solucion = None

    return {
        "matriz_rref": matriz,                   
        "pasos": pasos,                             
        "columnas_pivote": [c + 1 for c in columnas_pivote],  
        "variables_libres": [f"x{c+1}" for c in range(columnas) if c not in columnas_pivote],
        "tipo_solucion": tipo,
        "solucion": solucion,                        
    }


# ----------------------------------------------------------------------------
#  3.3: Sistema Homogéneo (Ax = 0)
# ----------------------------------------------------------------------------
def resolver_sistema_homogeneo(matriz_entrada):
    """Resuelve un sistema homogéneo Ax = 0 usando Gauss-Jordan."""
    # ... (La lógica de esta función ya era robusta y correcta, se mantiene) ...
    if not matriz_entrada or not isinstance(matriz_entrada, list):
        return {"tipo_solucion": "Error", "pasos": ["La matriz está vacía."]}

    matriz = copia_profunda(matriz_entrada)
    filas = len(matriz)
    columnas_totales = len(matriz[0])

    if columnas_totales < 1:
        return {"tipo_solucion": "Error", "pasos": ["La matriz no tiene columnas."]}

    columnas = columnas_totales - 1
    pasos = [f"Matriz original (sistema homogéneo):\n{matriz_a_string(matriz, is_system=True)}"]
    fila_pivote = 0
    columnas_pivote = []

    for col in range(columnas):
        if fila_pivote >= filas:
            break
        mejor_fila = fila_pivote
        while mejor_fila < filas and es_casi_cero(matriz[mejor_fila][col]):
            mejor_fila += 1
        if mejor_fila == filas:
            pasos.append(f"Columna {col+1}: Sin pivote, variable libre: x{col+1}")
            continue
        if mejor_fila != fila_pivote:
            pasos.append(f"Paso: F{fila_pivote+1} <-> F{mejor_fila+1}")
            matriz[fila_pivote], matriz[mejor_fila] = matriz[mejor_fila], matriz[fila_pivote]
            pasos.append(matriz_a_string(matriz, is_system=True))
        pivote = matriz[fila_pivote][col]
        if not es_casi_cero(pivote - 1):
            pasos.append(f"Paso: F{fila_pivote+1} := F{fila_pivote+1} / {formatea_num(pivote)}")
            for j in range(col, columnas + 1):
                matriz[fila_pivote][j] /= pivote
            pasos.append(matriz_a_string(matriz, is_system=True))
        for f in range(filas):
            if f != fila_pivote and not es_casi_cero(matriz[f][col]):
                factor = matriz[f][col]
                pasos.append(f"Paso: F{f+1} := F{f+1} - {formatea_num(factor)} * F{fila_pivote+1}")
                for j in range(col, columnas + 1):
                    matriz[f][j] -= factor * matriz[fila_pivote][j]
                pasos.append(matriz_a_string(matriz, is_system=True))
        columnas_pivote.append(col)
        fila_pivote += 1

    pasos.append("\nMatriz en RREF:\n" + matriz_a_string(matriz, is_system=True))
    pivotes = columnas_pivote
    libres = [c for c in range(columnas) if c not in pivotes]

    if not libres:
        pasos.append("\nNo hay variables libres → solución única (trivial): x = 0")
        return {
            "tipo_solucion": "Única (trivial)", "pasos": pasos, "variables_libres": [],
            "pivotes": [p+1 for p in pivotes], "solucion_parametrica": [],
            "parametros": [], "matriz_rref": matriz
        }

    pasos.append(f"\nVariables pivote: {', '.join('x'+str(p+1) for p in pivotes)}")
    pasos.append(f"Variables libres: {', '.join('x'+str(l+1) for l in libres)}")
    coeficientes = []
    parametros = []

    for idx, col_libre in enumerate(libres):
        t = f"t{idx+1}"
        parametros.append(t)
        vector_param = [0] * columnas
        vector_param[col_libre] = 1
        for i, p in enumerate(pivotes):
            valor = matriz[i][col_libre]
            vector_param[p] = -valor if not es_casi_cero(valor) else 0
        coeficientes.append(vector_param)

    pasos.append("\nSolución general:")
    for idx, vec in enumerate(coeficientes):
        t = parametros[idx]
        for var_index, coef in enumerate(vec):
            if not es_casi_cero(coef):
                pasos.append(f"x{var_index+1} = {formatea_num(coef)} * {t}")

    return {
        "tipo_solucion": "Infinitas", "pasos": pasos,
        "variables_libres": [f"x{l+1}" for l in libres],
        "pivotes": [p+1 for p in pivotes], "solucion_parametrica": coeficientes,
        "parametros": parametros, "matriz_rref": matriz
    }


# ============================================================================
#
#  SECCIÓN 4: INVERSA, DETERMINANTES Y CRAMER
#
# ============================================================================

# ----------------------------------------------------------------------------
#  4.1: Cálculo de Inversa (OPTIMIZADO)
# ----------------------------------------------------------------------------
def calcular_inversa(matriz_original):
    """
    Calcula la inversa de una matriz cuadrada A usando Gauss-Jordan [A|I] -> [I|A⁻¹].
    (VERSIÓN OPTIMIZADA: hace el cálculo una sola vez)
    """
    pasos = []
    A = copia_profunda(matriz_original)
    n = len(A)

    if any(len(fila) != n for fila in A):
        pasos.append("La matriz no es cuadrada, por lo tanto no es invertible.")
        return {"es_invertible": False, "inversa": None, "motivo": "La matriz no es cuadrada.", "pasos": pasos}

    pasos.append("Matriz original A:\n" + matriz_a_string(A))

    # --- CASO 2x2: Sigue siendo más rápido usar la fórmula ---
    if n == 2:
        pasos.append("Matriz 2x2: se aplica la fórmula de la inversa.")
        a, b, c, d = A[0][0], A[0][1], A[1][0], A[1][1]
        det = a * d - b * c
        pasos.append(f"Determinante = ad - bc = {formatea_num(det)}")

        if es_casi_cero(det):
            pasos.append("El determinante es 0 → la matriz es singular, NO es invertible.")
            return {"es_invertible": False, "inversa": None, "motivo": "Determinante = 0.", "pasos": pasos}

        inv_det = 1 / det
        inversa = [[d * inv_det, -b * inv_det], [-c * inv_det, a * inv_det]]
        pasos.append("Se aplica (1/det) * [d, -b; -c, a]:\n" + matriz_a_string(inversa))
        return {"es_invertible": True, "inversa": inversa, "motivo": "", "pasos": pasos}

    # --- CASO n>=3: Usar Gauss-Jordan [A|I] ---
    pasos.append("Matriz de tamaño >= 3: se aplica Gauss-Jordan con [A|I].")
    
    identidad = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    aumentada = [A[i] + identidad[i] for i in range(n)]

    pasos.append("Matriz aumentada [A | I]:\n" + matriz_a_string(aumentada))

    matriz = copia_profunda(aumentada)
    columnas_totales = 2 * n

    for i in range(n):
        # Buscar pivote
        if es_casi_cero(matriz[i][i]):
            encontrado = False
            for k in range(i + 1, n):
                if not es_casi_cero(matriz[k][i]):
                    pasos.append(f"F{i+1} <-> F{k+1}")
                    matriz[i], matriz[k] = matriz[k], matriz[i]
                    pasos.append(matriz_a_string(matriz))
                    encontrado = True
                    break
            if not encontrado:
                pasos.append("No se encontró pivote. La matriz es singular (no invertible).")
                return {"es_invertible": False, "inversa": None, "motivo": "No tiene n pivotes.", "pasos": pasos}

        # Normalizar pivote a 1
        pivote = matriz[i][i]
        if not es_casi_cero(pivote - 1):
            pasos.append(f"F{i+1} := F{i+1} / {formatea_num(pivote)}")
            for j in range(i, columnas_totales):
                matriz[i][j] /= pivote
            pasos.append(matriz_a_string(matriz))

        # Eliminar arriba y abajo
        for k in range(n):
            if k != i:
                factor = matriz[k][i]
                if not es_casi_cero(factor):
                    pasos.append(f"F{k+1} := F{k+1} - {formatea_num(factor)} * F{i+1}")
                    for j in range(i, columnas_totales):
                        matriz[k][j] -= factor * matriz[i][j]
                    pasos.append(matriz_a_string(matriz))

    # Limpiar ceros
    for i in range(n):
        for j in range(columnas_totales):
            if es_casi_cero(matriz[i][j]):
                matriz[i][j] = 0.0
    
    # Verificar si la parte izquierda es la identidad
    parte_izquierda = [fila[:n] for fila in matriz]
    identidad_check = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    
    if parte_izquierda != identidad_check:
        pasos.append("La reducción no resultó en [I | A⁻¹]. La matriz es singular.")
        return {"es_invertible": False, "inversa": None, "motivo": "Matriz singular.", "pasos": pasos}

    inversa = [fila[n:] for fila in matriz]
    pasos.append("Matriz final [I | A⁻¹]:\n" + matriz_a_string(matriz))
    pasos.append("Inversa A⁻¹:\n" + matriz_a_string(inversa))

    return {"es_invertible": True, "inversa": inversa, "motivo": "", "pasos": pasos}


# ----------------------------------------------------------------------------
#  4.2: Cálculo de Determinantes (CON LÓGICA CORREGIDA)
# ----------------------------------------------------------------------------

def det_2x2(matriz):
    """Calcula el determinante 2x2."""
    a, b, c, d = matriz[0][0], matriz[0][1], matriz[1][0], matriz[1][1]
    resultado = a*d - b*c
    pasos = [
        f"Usando la fórmula: det(A) = a·d - b·c",
        f"det(A) = ({a} * {d}) - ({b} * {c}) = {resultado}"
    ]
    return {"resultado": resultado, "pasos": pasos, "metodo": "Fórmula 2x2"}

def det_sarrus(matriz):
    """Calcula el determinante 3x3 por Sarrus."""
    a, b, c = matriz[0]
    d, e, f = matriz[1]
    g, h, i = matriz[2]
    pasos = ["Aplicando la Regla de Sarrus:"]
    pasos.append("det(A) = (a·e·i + b·f·g + c·d·h) - (c·e·g + a·f·h + b·d·i)")
    parte1 = a*e*i + b*f*g + c*d*h
    parte2 = c*e*g + a*f*h + b*d*i
    pasos.append(f"= ({parte1}) - ({parte2})")
    resultado = parte1 - parte2
    pasos.append(f"det(A) = {resultado}")
    return {"resultado": resultado, "pasos": pasos, "metodo": "Regla de Sarrus (3x3)"}
    
def det_cofactor(matriz, nivel=0):
    """Calcula el determinante n×n por cofactores (recursivo)."""
    pasos = []
    n = len(matriz)

    if n == 1:
        pasos.append(f"{'  '*nivel}Matriz 1x1: det = {matriz[0][0]}")
        return {"resultado": matriz[0][0], "pasos": pasos, "metodo": "Cofactores"}
    if n == 2:
        aux = det_2x2(matriz)
        for p in aux["pasos"]:
            pasos.append(f"{'  '*nivel}{p}")
        return {"resultado": aux["resultado"], "pasos": pasos, "metodo": "Cofactores"}

    det_total = 0
    pasos.append(f"{'  '*nivel}Desarrollando por la primera fila:")
    for j in range(n):
        elemento = matriz[0][j]
        if es_casi_cero(elemento):
            pasos.append(f"{'  '*nivel}a(0,{j}) = 0 → se omite")
            continue
        
        signo = (-1) ** j
        pasos.append(f"{'  '*nivel}Cofactor C(0,{j}): signo = {signo}, elemento = {elemento}")
        
        submatriz = [fila[:j] + fila[j+1:] for fila in matriz[1:]]
        
        resultado_sub = det_cofactor(submatriz, nivel + 1)
        det_sub = resultado_sub["resultado"]
        for p in resultado_sub["pasos"]:
            pasos.append(p)

        valor = signo * elemento * det_sub
        pasos.append(f"{'  '*nivel}Aporte = {signo} * {elemento} * {det_sub} = {valor}")
        det_total += valor

    pasos.append(f"{'  '*nivel}Determinante final (cofactores) = {det_total}")
    return {"resultado": det_total, "pasos": pasos, "metodo": "Cofactores (n×n)"}

def det_propiedades(matriz):
    """
    Calcula el determinante usando reducción a forma triangular.
    (VERSIÓN CORREGIDA)
    """
    pasos = []
    A = np.array(matriz, dtype=float) # Usar numpy para facilidad
    n = len(A)
    det_multiplicador = 1.0 # Almacena el efecto de los intercambios

    pasos.append("Usando propiedades y reducción a forma triangular superior.")
    pasos.append(f"Matriz inicial:\n{matriz_a_string(A.tolist())}")

    for i in range(n):
        # Buscar pivote
        pivote_val = A[i, i]
        if es_casi_cero(pivote_val):
            encontrado = False
            for k in range(i + 1, n):
                if not es_casi_cero(A[k, i]):
                    pasos.append(f"F{i+1} ↔ F{k+1} (intercambio de filas)")
                    A[[i, k]] = A[[k, i]] # Intercambio de filas en numpy
                    det_multiplicador *= -1
                    pasos.append(matriz_a_string(A.tolist()))
                    encontrado = True
                    break
            if not encontrado:
                pasos.append("Pivote cero y no hay filas para intercambiar → det = 0")
                return {"resultado": 0, "pasos": pasos, "metodo": "Propiedades / Triangular"}
        
        # Eliminar hacia abajo
        for k in range(i + 1, n):
            factor = A[k, i] / A[i, i]
            if not es_casi_cero(factor):
                pasos.append(f"F{k+1} := F{k+1} - ({formatea_num(factor)}) * F{i+1}")
                A[k] = A[k] - factor * A[i]
                pasos.append(matriz_a_string(A.tolist()))

    # El determinante de una matriz triangular es el producto de su diagonal
    det_diagonal = np.prod(np.diag(A))
    resultado = det_multiplicador * det_diagonal
    
    pasos.append("Matriz en forma triangular superior:\n" + matriz_a_string(A.tolist()))
    pasos.append(f"det(Triangular) = Producto de la diagonal = {formatea_num(det_diagonal)}")
    pasos.append(f"Multiplicador por intercambios = {det_multiplicador}")
    pasos.append(f"det(A) = {det_multiplicador} * {formatea_num(det_diagonal)} = {formatea_num(resultado)}")

    return {"resultado": resultado, "pasos": pasos, "metodo": "Propiedades / Triangular"}

def calcular_determinante_auto(matriz):
    """Elige el mejor método para calcular el determinante."""
    n = len(matriz)
    pasos = [f"=== CÁLCULO DE DETERMINANTE ===\nMatriz {n}x{n} ingresada:\n{matriz_a_string(matriz)}"]
    
    if n == 1:
        metodo, razon = "1x1", "det(A) = a₁₁"
        resultado_data = {"resultado": matriz[0][0], "pasos": [f"det(A) = {matriz[0][0]}"]}
    elif n == 2:
        metodo, razon = "Fórmula 2x2", "det(A) = a·d - b·c"
        resultado_data = det_2x2(matriz)
    elif n == 3:
        metodo, razon = "Regla de Sarrus", "Método estándar para 3x3"
        resultado_data = det_sarrus(matriz)
    elif n <= 5:
        metodo, razon = "Desarrollo por Cofactores", f"Método recursivo para {n}x{n} (n≤5)"
        resultado_data = det_cofactor(matriz)
    else:
        metodo, razon = "Propiedades/Triangularización", f"Método eficiente para {n}x{n} (n≥6)"
        resultado_data = det_propiedades(matriz) # <-- AHORA USA LA FUNCIÓN CORREGIDA
    
    resultado = resultado_data["resultado"]
    pasos.extend(resultado_data["pasos"])
    pasos.append(f"\n🎯 DETERMINANTE FINAL: {formatea_num(resultado)}")
    
    return {
        "determinante": resultado,
        "resultado": resultado,
        "pasos": pasos,
        "metodo": metodo,
        "razon": razon
    }

# ----------------------------------------------------------------------------
#  4.3: Regla de Cramer
# ----------------------------------------------------------------------------
def resolver_cramer(A, b):
    """Resuelve Ax = b usando la Regla de Cramer."""
    # ... (La lógica de esta función ya era robusta y correcta, se mantiene) ...
    pasos = []
    n = len(A)
    if any(len(fila) != n for fila in A) or len(b) != n:
        return {"error": "A debe ser cuadrada (n×n) y b debe ser (n×1).", "pasos": []}

    pasos.append("=== MÉTODO DE CRAMER ===")
    pasos.append(f"Matriz A:\n{matriz_a_string(A)}")
    pasos.append(f"Vector b:\n{b}")

    detA_data = calcular_determinante_auto(A)
    detA = detA_data.get("resultado", 0)
    pasos.append(f"\nDeterminante de A = {formatea_num(detA)}")

    if es_casi_cero(detA):
        pasos.append("El determinante es 0 → El sistema NO tiene solución única.")
        return {"tipo_solucion": "No única (det(A)=0)", "pasos": pasos}

    soluciones_decimal = []
    soluciones_fraccion = []
    from copy import deepcopy

    for i in range(n):
        Ai = deepcopy(A)
        for fila in range(n):
            Ai[fila][i] = b[fila]
        
        detAi_data = calcular_determinante_auto(Ai)
        detAi = detAi_data.get("resultado", 0)
        xi_decimal = detAi / detA
        
        try:
            xi_fraccion = Fraction(xi_decimal).limit_denominator(1000000)
            fraccion_str = str(xi_fraccion.numerator) if xi_fraccion.denominator == 1 else f"{xi_fraccion.numerator}/{xi_fraccion.denominator}"
        except Exception:
            fraccion_str = formatea_num(xi_decimal)

        soluciones_decimal.append(formatea_num(xi_decimal))
        soluciones_fraccion.append(fraccion_str)

        pasos.append(f"\nMatriz A{i+1}(b):\n{matriz_a_string(Ai)}")
        pasos.append(f"det(A{i+1}(b)) = {formatea_num(detAi)}")
        pasos.append(f"x{i+1} = det(A{i+1}(b)) / det(A) = {formatea_num(detAi)} / {formatea_num(detA)} = {fraccion_str}")

    pasos.append("\n=== SOLUCIÓN FINAL ===")
    for i, (f, d) in enumerate(zip(soluciones_fraccion, soluciones_decimal)):
        pasos.append(f"x{i+1} = {f} ≈ {d}")

    return {
        "tipo_solucion": "Única",
        "solucion": soluciones_decimal,
        "solucion_fraccion": soluciones_fraccion,
        "pasos": pasos
    }


# ============================================================================
#
#  SECCIÓN 5: VECTORES Y TRANSFORMACIONES
#
# ============================================================================

# ----------------------------------------------------------------------------
#  5.1: Construir Matriz de Transformación
# ----------------------------------------------------------------------------
def construir_matriz_transformacion(expresiones, num_variables):
    """Construye la matriz A de una transformación T(x)=A·x."""
    # ... (La lógica de esta función ya era robusta y correcta, se mantiene) ...
    pasos = ["Construyendo la matriz de la transformación T(x) = A·x"]
    matriz_A = []

    for idx, expr in enumerate(expresiones):
        pasos.append(f"\nAnalizando ecuacion {idx+1}: '{expr}'")
        expr = expr.replace("-", "+-")
        tokens = expr.split("+")
        coeficientes = [0.0] * num_variables
        pasos.append(f"Tokens obtenidos: {tokens}")

        for token in tokens:
            token = token.strip()
            if token == "" or "x" not in token:
                continue
            
            partes = token.split("x")
            coef_str = partes[0]
            var_str = partes[1]

            if coef_str == "" or coef_str == "+": coef = 1.0
            elif coef_str == "-": coef = -1.0
            else: coef = float(coef_str)
            
            var_index = int(var_str) - 1
            if 0 <= var_index < num_variables:
                coeficientes[var_index] += coef
                pasos.append(f"   Termino '{token}' → coef = {coef}, var = x{var_index+1}")
            else:
                pasos.append(f"   Variable fuera de rango en '{token}', se ignora.")

        pasos.append(f"Coeficientes finales de la ecuacion {idx+1}: {coeficientes}")
        matriz_A.append(coeficientes)

    pasos.append("\nMatriz A resultante:\n" + matriz_a_string(matriz_A))
    return pasos, matriz_A

# ----------------------------------------------------------------------------
#  5.2: Verificar Independencia Lineal
# ----------------------------------------------------------------------------
def verificar_independencia_lineal(vectores):
    """Verifica si un conjunto de vectores es linealmente independiente."""
    # ... (La lógica de esta función ya era robusta y correcta, se mantiene) ...
    pasos = ["Verificando independencia lineal de los vectores..."]
    if not vectores:
        pasos.append("No se proporcionaron vectores.")
        return {"independientes": False, "pasos": pasos}

    matriz = copia_profunda(vectores)
    filas = len(matriz)
    columnas = len(matriz[0])
    pasos.append("Matriz inicial (cada fila es un vector):\n" + matriz_a_string(matriz))

    fila_pivote = 0
    columnas_pivote = []

    for col in range(columnas):
        if fila_pivote >= filas:
            break
        mejor_fila = fila_pivote
        max_abs = abs(matriz[mejor_fila][col])
        for f in range(fila_pivote + 1, filas):
            if abs(matriz[f][col]) > max_abs:
                max_abs = abs(matriz[f][col])
                mejor_fila = f
        if es_casi_cero(max_abs):
            pasos.append(f"Columna {col+1}: no hay pivote.")
            continue
        if mejor_fila != fila_pivote:
            pasos.append(f"F{fila_pivote+1} <-> F{mejor_fila+1}")
            matriz[fila_pivote], matriz[mejor_fila] = matriz[mejor_fila], matriz[fila_pivote]
            pasos.append(matriz_a_string(matriz))
        pivote = matriz[fila_pivote][col]
        if not es_casi_cero(pivote - 1):
            pasos.append(f"F{fila_pivote+1} := F{fila_pivote+1} / {formatea_num(pivote)}")
            for j in range(col, columnas):
                matriz[fila_pivote][j] /= pivote
            pasos.append(matriz_a_string(matriz))
        for f in range(filas):
            if f != fila_pivote and not es_casi_cero(matriz[f][col]):
                factor = matriz[f][col]
                pasos.append(f"F{f+1} := F{f+1} - {formatea_num(factor)} * F{fila_pivote+1}")
                for j in range(col, columnas):
                    matriz[f][j] -= factor * matriz[fila_pivote][j]
                pasos.append(matriz_a_string(matriz))
        columnas_pivote.append(col)
        fila_pivote += 1

    for i in range(filas):
        for j in range(columnas):
            if es_casi_cero(matriz[i][j]):
                matriz[i][j] = 0.0

    pasos.append("Matriz en RREF:\n" + matriz_a_string(matriz))
    num_pivotes = len(columnas_pivote)
    pasos.append(f"Cantidad de pivotes: {num_pivotes}")

    if num_pivotes == filas:
        pasos.append("Todos los vectores son linealmente independientes.")
        return {"independientes": True, "pasos": pasos, "matriz_rref": matriz, "pivotes": [p+1 for p in columnas_pivote], "dependientes": []}
    else:
        pasos.append("Hay menos pivotes que vectores → los vectores son dependientes.")
        dependientes = [i+1 for i in range(filas) if i >= num_pivotes]
        return {"independientes": False, "pasos": pasos, "matriz_rref": matriz, "pivotes": [p+1 for p in columnas_pivote], "dependientes": dependientes}


# ============================================================================
#
#  SECCIÓN 6: MÉTODOS NUMÉRICOS (Bisección, Falsa Posición, Newton, Secante)
#  (Todos usan el motor de parseo UNIFICADO de la Sección 1.2)
#
# ============================================================================

# ----------------------------------------------------------------------------
#  6.1: Método de Bisección
# ----------------------------------------------------------------------------
def resolver_biseccion(expr_str: str, a_val: float, b_val: float, tol: float, itmax: int):
    """Resuelve una función por el método de Bisección."""
    try:
        fa = eval_funcion_escalar(expr_str, a_val)
        fb = eval_funcion_escalar(expr_str, b_val)
    except Exception as e:
        return {'error_msg': f"Error evaluando f(x):\n{e}"}

    if fa * fb > 0:
        return {'error_msg': f"f(a) y f(b) deben tener signos opuestos.\nf({a_val}) = {fa:.6f}\nf({b_val}) = {fb:.6f}"}

    pasos = []
    header = f"{'Iter':<5}{'a':>14}{'b':>14}{'c':>14}{'f(a)':>16}{'f(b)':>16}{'f(c)':>16}\n"
    pasos.append(header)
    pasos.append("-" * (5+14*3+16*3) + "\n")

    it = 1
    error = abs(b_val - a_val)
    convergido = False
    c = a_val

    while error > tol and it <= itmax:
        c = (a_val + b_val) / 2.0
        fa = eval_funcion_escalar(expr_str, a_val) 
        fb = eval_funcion_escalar(expr_str, b_val)
        fc = eval_funcion_escalar(expr_str, c)
        line = f"{it:<5}{a_val:>14.8f}{b_val:>14.8f}{c:>14.8f}{fa:>16.8f}{fb:>16.8f}{fc:>16.8f}\n"
        pasos.append(line)

        if es_casi_cero(fc) or error / 2 < tol:
             convergido = True
             break
        elif fa * fc > 0:
            a_val = c
        else:
            b_val = c
        error = abs(b_val - a_val)
        it += 1

    pasos.append("-" * (5+14*3+16*3) + "\n")
    pasos.append(f"Iteraciones: {it-1}\n")
    pasos.append(f"x ≈ {c:.10f}\n")
    pasos.append(f"Error (|b-a|): {error:.10e}\n")
    if not convergido and it > itmax:
         pasos.append("⚠️  Máximo de iteraciones alcanzado\n")
            
    return {'pasos': pasos, 'solucion': c, 'iter': it-1, 'error': error, 'convergido': convergido, 'error_msg': None}

# ----------------------------------------------------------------------------
#  6.2: Método de Falsa Posición
# ----------------------------------------------------------------------------
def resolver_falsa_posicion_avanzado(expr_str: str, a_val: float, b_val: float, tol: float, itmax: int):
    """Resuelve una función por el método de Falsa Posición."""
    try:
        fa = eval_funcion_escalar(expr_str, a_val)
        fb = eval_funcion_escalar(expr_str, b_val)
    except Exception as e:
        return {'error_msg': f"Error evaluando f(x):\n{e}"}

    if fa * fb > 0:
        return {'error_msg': f"f(a) y f(b) deben tener signos opuestos.\nf({a_val}) = {fa:.6f}\nf({b_val}) = {fb:.6f}"}

    pasos = []
    header = f"{'Iter':<5}{'a':>14}{'b':>14}{'xr':>14}{'f(a)':>16}{'f(b)':>16}{'f(xr)':>16}\n"
    pasos.append(header)
    pasos.append("-" * (5+14*3+16*3) + "\n")

    it = 1
    xr = a_val
    xr_prev = a_val
    fxr = fa
    convergido = False

    while it <= itmax:
        fa = eval_funcion_escalar(expr_str, a_val)
        fb = eval_funcion_escalar(expr_str, b_val)
        
        if es_casi_cero(fb - fa):
            return {'error_msg': f"División por cero en la iteración {it} (fb - fa = 0)"}
        
        xr = (a_val * fb - b_val * fa) / (fb - fa)
        fxr = eval_funcion_escalar(expr_str, xr)
        line = f"{it:<5}{a_val:>14.8f}{b_val:>14.8f}{xr:>14.8f}{fa:>16.8f}{fb:>16.8f}{fxr:>16.8f}\n"
        pasos.append(line)

        if es_casi_cero(fxr) or (it > 1 and abs(xr - xr_prev) < tol):
            convergido = True
            break
        elif fa * fxr < 0:
            b_val = xr
        else:
            a_val = xr
        
        xr_prev = xr
        it += 1

    pasos.append("-" * (5+14*3+16*3) + "\n")
    pasos.append(f"Iteraciones: {it}\n")
    pasos.append(f"x ≈ {xr:.10f}\n")
    pasos.append(f"f(x) ≈ {fxr:.10e}\n")
    if not convergido and it > itmax:
        pasos.append("⚠️  Máximo de iteraciones alcanzado\n")
            
    return {'pasos': pasos, 'solucion': xr, 'iter': it, 'error_fx': fxr, 'convergido': convergido, 'error_msg': None}
    
# ----------------------------------------------------------------------------
#  6.3: Método de Newton-Raphson
# ----------------------------------------------------------------------------
def calcular_derivada_sympy(expr_str: str):
    """Calcula la derivada simbólica de una expresión usando SymPy."""
    try:
        x = sympy.symbols('x')
        expr_str = str(expr_str).strip()
        expr_str = re.sub(r'\be\b', 'exp(1)', expr_str)
        expr_str = expr_str.replace('π', 'pi')
        expr_str = expr_str.replace('ln(', 'log(')
        
        local_dict = {
            'sin': sympy.sin, 'cos': sympy.cos, 'tan': sympy.tan,
            'exp': sympy.exp, 'log': sympy.log, 'sqrt': sympy.sqrt,
            'asin': sympy.asin, 'acos': sympy.acos, 'atan': sympy.atan,
            'sinh': sympy.sinh, 'cosh': sympy.cosh, 'tanh': sympy.tanh,
            'pi': sympy.pi
        }
        f_expr = sympy.sympify(expr_str, locals=local_dict)
        deriv_expr = sympy.diff(f_expr, x)
        deriv_str = str(deriv_expr)
        return deriv_str
        
    except ImportError:
        return "Error: La biblioteca 'sympy' no está instalada. Ejecute: pip install sympy"
    except Exception as e:
        return f"Error al parsear: {e}"

def resolver_newton_raphson(expr_f: str, expr_df: str, x0_val: float, tol: float, itmax: int):
    """Resuelve una función por el método de Newton-Raphson."""
    pasos = []
    header = f"{'Iter':<5}{'xi':>16}{'f(xi)':>18}{'f\'(xi)':>18}{'Error':>18}\n"
    pasos.append(header)
    pasos.append("-" * (5+16+18*3) + "\n")

    it = 1
    xi = x0_val
    error = float('inf')
    convergido = False
    fxi = 0.0

    try:
        while it <= itmax:
            fxi = eval_funcion_escalar(expr_f, xi)
            fpxi = eval_funcion_escalar(expr_df, xi)

            if es_casi_cero(fpxi):
                return {'error_msg': f"División por cero (f'({xi:.6f}) ≈ 0).", 'pasos': pasos}

            err_str = "---" if it == 1 else f"{error:.10e}"
            line = f"{it:<5}{xi:>16.10f}{fxi:>18.10e}{fpxi:>18.10e}{err_str:>18}\n"
            pasos.append(line)

            x_next = xi - (fxi / fpxi)
            error = abs(x_next - xi)
            
            if error < tol or es_casi_cero(fxi):
                convergido = True
                xi = x_next
                fxi = eval_funcion_escalar(expr_f, xi)
                line = f"{it+1:<5}{xi:>16.10f}{fxi:>18.10e}{'---':>18}{error:>18.10e}\n"
                pasos.append(line)
                it += 1
                break

            xi = x_next
            it += 1
            
    except Exception as e:
         return {'error_msg': f"Error durante el cálculo:\n{e}", 'pasos': pasos}

    pasos.append("-" * (5+16+18*3) + "\n")
    pasos.append(f"Iteraciones: {it-1}\n")
    pasos.append(f"x ≈ {xi:.10f}\n")
    pasos.append(f"Error final |x_i+1 - x_i|: {error:.10e}\n")
    pasos.append(f"f(x) final: {fxi:.10e}\n")
    if not convergido and it > itmax:
        pasos.append("⚠️  Máximo de iteraciones alcanzado\n")
            
    return {'pasos': pasos, 'solucion': xi, 'iter': it-1, 'error_final': error, 'convergido': convergido, 'error_msg': None}

# ----------------------------------------------------------------------------
#  6.4: Método de la Secante
# ----------------------------------------------------------------------------
def resolver_secante(expr_str: str, x0_val: float, x1_val: float, tol: float, itmax: int):
    """Resuelve una función por el método de la Secante."""
    pasos = []
    header = f"{'Iter':<5}{'xᵢ₋₁':>16}{'f(xᵢ₋₁)':>18}{'xᵢ':>16}{'f(xᵢ)':>18}{'Error':>18}\n"
    pasos.append(header)
    pasos.append("-" * (5+16+18+16+18+18) + "\n")

    it = 1
    xi_1 = x0_val
    xi = x1_val
    error = float('inf')
    convergido = False
    f_xi = 0.0

    try:
        while it <= itmax:
            f_xi_1 = eval_funcion_escalar(expr_str, xi_1)
            f_xi = eval_funcion_escalar(expr_str, xi)

            err_str = "---" if it == 1 else f"{error:.10e}"
            line = f"{it:<5}{xi_1:>16.10f}{f_xi_1:>18.10e}{xi:>16.10f}{f_xi:>18.10e}{err_str:>18}\n"
            pasos.append(line)

            denominator = f_xi - f_xi_1
            if es_casi_cero(denominator):
                return {'error_msg': f"División por cero (f({xi:.6f}) ≈ f({xi_1:.6f})).", 'pasos': pasos}

            x_next = xi - (f_xi * (xi - xi_1)) / denominator
            error = abs(x_next - xi)
            
            if error < tol or es_casi_cero(f_xi):
                convergido = True
                xi_1 = xi
                xi = x_next
                it += 1 
                f_xi_1 = eval_funcion_escalar(expr_str, xi_1)
                f_xi = eval_funcion_escalar(expr_str, xi) 
                line = f"{it:<5}{xi_1:>16.10f}{f_xi_1:>18.10e}{xi:>16.10f}{f_xi:>18.10e}{error:>18.10e}\n"
                pasos.append(line)
                break

            xi_1 = xi
            xi = x_next
            it += 1
            
    except Exception as e:
         return {'error_msg': f"Error durante el cálculo:\n{e}", 'pasos': pasos}

    pasos.append("-" * (5+16+18+16+18+18) + "\n")
    pasos.append(f"Iteraciones: {it-1}\n")
    pasos.append(f"x ≈ {xi:.10f}\n")
    pasos.append(f"Error final |xᵢ - xᵢ₋₁|: {error:.10e}\n")
    fxi_final = eval_funcion_escalar(expr_str, xi)
    pasos.append(f"f(x) final: {fxi_final:.10e}\n")
    
    if not convergido and it > itmax:
        pasos.append("⚠️  Máximo de iteraciones alcanzado\n")
            
    return {'pasos': pasos, 'solucion': xi, 'iter': it-1, 'error_final': error, 'convergido': convergido, 'error_msg': None}

def buscar_intervalo_signo(expr_str: str, a_val: float, b_val: float):
    """Busca un cambio de signo en f(x) dentro del rango [a, b]."""
    if not expr_str.strip():
        return {'encontrado': False, 'msg': "Ingrese una función f(x) primero."}
    if a_val == b_val:
        return {'encontrado': False, 'msg': "Los valores 'Plot a' y 'Plot b' no pueden ser iguales."}
    if a_val > b_val:
        a_val, b_val = b_val, a_val
    
    num_pasos = 100
    pasos = np.linspace(a_val, b_val, num_pasos)
    
    try:
        ya = eval_funcion_escalar(expr_str, pasos[0])
    except Exception as e:
        try:
            ya = eval_funcion_escalar(expr_str, pasos[1])
            pasos = pasos[1:]
        except Exception as e_inner:
             return {'encontrado': False, 'msg': f"La función no es válida en el inicio del rango [{a_val}, {b_val}]. Error: {e_inner}"}

    for i in range(1, len(pasos)):
        try:
            yi = eval_funcion_escalar(expr_str, pasos[i])
        except Exception:
            continue 

        if np.sign(yi) != np.sign(ya):
            x0_sugerido = pasos[i-1]
            x1_sugerido = pasos[i]
            return {
                'encontrado': True, 'x0': x0_sugerido, 'x1': x1_sugerido,
                'msg': f"Se encontró un intervalo con cambio de signo:\n\nx₀ (sugerido) = {x0_sugerido:.6f}\nx₁ (sugerido) = {x1_sugerido:.6f}"
            }
        
        if np.isfinite(yi):
            ya = yi
    
    return {'encontrado': False, 'msg': f"No se encontró un cambio de signo en el rango [{a_val}, {b_val}].\n\nIntente con un rango de 'Plot' diferente."}

def verificar_distributividad(lista_datos):
    """
    Verifica A(u+v) = Au + Av tomando los datos de la interfaz.
    Se espera que lista_datos tenga 3 elementos: [A, u, v]
    Ignora los escalares para cumplir estrictamente la propiedad.
    """
    if len(lista_datos) < 3:
        return {"error": "Para la ley distributiva necesitas exactamente 3 matrices: A, u, y v."}

    # Extraer las matrices limpias (sin escalares)
    A = lista_datos[0]['matriz']
    u = lista_datos[1]['matriz']
    v = lista_datos[2]['matriz']

    pasos = ["=== Verificando A(u + v) = Au + Av ==="]
    
    # 1. Calcular u + v
    res_uv = calcular_operaciones_matrices(u, v, "Suma")
    if "error" in res_uv: return {"error": f"Error sumando u+v (Dimensiones incorrectas): {res_uv['error']}"}
    suma_uv = res_uv["resultado"]
    pasos.append(f"\n1. Suma de vectores (u + v):\n{matriz_a_string(suma_uv)}")
    
    # 2. Lado Izquierdo: A * (u+v)
    res_lhs = calcular_operaciones_matrices(A, suma_uv, "Multiplicacion")
    if "error" in res_lhs: return {"error": f"Error multiplicando A(u+v): {res_lhs['error']}"}
    lhs = res_lhs["resultado"]
    pasos.append(f"\n2. Lado Izquierdo A(u+v):\n{matriz_a_string(lhs)}")
    
    # 3. Lado Derecho: Au y Av
    res_Au = calcular_operaciones_matrices(A, u, "Multiplicacion")
    res_Av = calcular_operaciones_matrices(A, v, "Multiplicacion")
    
    if "error" in res_Au or "error" in res_Av: return {"error": "Error en multiplicaciones individuales Au o Av."}
    
    Au, Av = res_Au["resultado"], res_Av["resultado"]
    pasos.append(f"\n3. Productos individuales:\nAu =\n{matriz_a_string(Au)}\n\nAv =\n{matriz_a_string(Av)}")
    
    # 4. Suma Au + Av
    res_rhs = calcular_operaciones_matrices(Au, Av, "Suma")
    rhs = res_rhs["resultado"]
    pasos.append(f"\n4. Lado Derecho Au + Av:\n{matriz_a_string(rhs)}")
    
    # 5. Conclusión
    es_igual = (matriz_a_string(lhs) == matriz_a_string(rhs))
    msg_final = "✅ ¡SE CUMPLE!" if es_igual else "❌ NO SE CUMPLE"
    pasos.append(f"\nConclusión: {msg_final}")

    return {
        "resultado": lhs, # Devolvemos uno de los resultados para mostrar
        "pasos": pasos,
        "es_distributiva": es_igual
    }

# ============================================================================
#  FIN DEL ARCHIVO
# ============================================================================