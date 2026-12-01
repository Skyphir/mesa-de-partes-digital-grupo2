"""
MESA DE PARTES DIGITAL - Prototipo de consola
Fundamentos de Programación (CIIN1205P) - UPN

PROBLEMA
    La mesa de partes registra los expedientes a mano en cuadernos y archivadores:
    buscar un trámite obliga a revisar página por página, se cometen errores de
    lectura/digitación y se pierden o repiten registros.

ENTRADAS  (lo que escribe el usuario)
    Tipo de documento, remitente, DNI, asunto, prioridad, área de destino,
    número de folios, nuevo estado / observación y las opciones del menú.
    El código (EXP-AAAA-NNNN) y la fecha-hora se generan solos para evitar
    duplicados y errores de digitación.

PROCESOS
    1. Validar cada dato antes de aceptarlo.
    2. Registrar el expediente en los arreglos paralelos.
    3. Buscar: secuencial (cualquier campo) y binaria (código, si está ordenado).
    4. Ordenar por inserción según el criterio elegido.
    5. Cambiar el estado del trámite (seguimiento) y eliminar expedientes.
    6. Guardar y cargar los datos desde archivos de texto.

SALIDAS
    Mensajes de confirmación o error, expedientes encontrados, listados
    ordenados, reporte resumen por estado/prioridad/tipo y los archivos
    expedientes.txt y seguimiento.txt actualizados.

ESTRUCTURA DE DATOS
    - Seis arreglos paralelos (listas): codigos, fechas, tipos, remitentes,
      asuntos, dnis. La posición i de cada lista pertenece al MISMO expediente.
    - Un diccionario `seguimiento` cuya clave es el código del expediente y su
      valor es otro diccionario con estado, prioridad, área, folios, fechas y
      observación.

DECISIONES DE DISEÑO (resumen para la sustentación)
    - Arreglos paralelos: es el tema del curso y deja visible la lógica. Como
      riesgo, hay que mover las seis listas a la vez; por eso existe UNA sola
      función de ordenamiento que mueve todas las listas juntas.
    - Algoritmos propios (inserción, búsqueda secuencial y binaria) en lugar de
      sorted() o index(), para poder explicarlos paso a paso.
    - Separador ';' en los archivos: se prohíbe dentro de los textos.
    - Guardado seguro: se escribe un archivo temporal y luego se reemplaza el
      original, así un corte a mitad de escritura no borra los datos.
"""

import os
from datetime import datetime


# =====================================================================
# 0. CONFIGURACIÓN
# =====================================================================

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(CARPETA, "expedientes.txt")
ARCHIVO_SEGUIMIENTO = os.path.join(CARPETA, "seguimiento.txt")
SEPARADOR = ";"
MAX_EXPEDIENTES = 100
LINEA = "-" * 45

TIPOS_VALIDOS = ["Oficio", "Carta", "Solicitud", "Informe", "Memorando"]
ESTADOS_VALIDOS = ["Pendiente", "En proceso", "Derivado", "Atendido", "Archivado"]
PRIORIDADES_VALIDAS = ["Alta", "Media", "Baja"]
AREAS_DESTINO = [
    "Administración", "Archivo", "Asesoría Jurídica", "Contabilidad",
    "Dirección General", "Mesa de Partes", "Recursos Humanos", "Secretaría General",
]
OTRA_AREA = "Otra área (ingresar manualmente)"

# Criterios de ordenamiento: (texto del menú, campo, descendente)
CRITERIOS = [
    ("Por código (menor a mayor)", "codigo", False),
    ("Por código (mayor a menor)", "codigo", True),
    ("Por nombre del remitente (A-Z)", "remitente", False),
    ("Por nombre del remitente (Z-A)", "remitente", True),
    ("Por fecha (más antiguo primero)", "fecha", False),
    ("Por fecha (más nuevo primero)", "fecha", True),
    ("Por prioridad (Alta, Media, Baja)", "prioridad", False),
    ("Por prioridad (Baja, Media, Alta)", "prioridad", True),
    ("Por tipo de documento", "tipo", False),
]


# =====================================================================
# 1. ENTRADAS: lectura y validación de datos
# =====================================================================

def leer_no_vacio(mensaje):
    """Solicita un dato hasta que no esté vacío."""
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("Este campo no puede estar vacío.")


def elegir_opcion(titulo, opciones, permitir_cancelar=False):
    """Muestra las opciones numeradas y devuelve la elegida (se escribe el número).
    Si permitir_cancelar es True, el 0 cancela y devuelve None."""
    print(titulo)
    for n in range(len(opciones)):
        print(f"{n + 1}. {opciones[n]}")
    if permitir_cancelar:
        print("0. Cancelar")
    while True:
        entrada = input("Seleccione una opción: ").strip()
        if permitir_cancelar and entrada == "0":
            return None
        if entrada.isdecimal() and 1 <= int(entrada) <= len(opciones):
            return opciones[int(entrada) - 1]
        print("Opción no válida. Ingrese solo el número de la opción.")


def confirmar(pregunta):
    """Devuelve True si el usuario elige 'Sí'."""
    return elegir_opcion(pregunta, ["Sí", "No"]) == "Sí"


def leer_dni(mensaje):
    """DNI peruano: exactamente 8 dígitos."""
    while True:
        texto = leer_no_vacio(mensaje)
        if texto.isdigit() and len(texto) == 8:
            return texto
        print("DNI inválido. Debe tener 8 dígitos numéricos.")


def leer_texto(mensaje, minimo, maximo):
    """Texto entre `minimo` y `maximo` caracteres, sin el separador ';'.
    Los espacios repetidos se reducen a uno ('Juan   Pérez' -> 'Juan Pérez')
    para que luego la búsqueda por nombre no falle por un espacio de más."""
    while True:
        texto = " ".join(leer_no_vacio(mensaje).split())
        if SEPARADOR in texto:
            print("No se permite el carácter ';'.")
        elif not (minimo <= len(texto) <= maximo):
            print(f"Debe tener entre {minimo} y {maximo} caracteres.")
        else:
            return texto


def leer_folios(mensaje):
    """Número de folios: entero entre 1 y 999."""
    while True:
        texto = leer_no_vacio(mensaje)
        if texto.isdecimal() and 1 <= int(texto) <= 999:
            return str(int(texto))
        print("Número de folios inválido. Ingrese un número entre 1 y 999.")


def leer_area_destino():
    """Área de destino desde una lista, o escrita a mano si no está en la lista."""
    area = elegir_opcion("Seleccione el área de destino:", AREAS_DESTINO + [OTRA_AREA])
    if area == OTRA_AREA:
        return leer_texto("Ingrese el área de destino: ", 3, 50)
    return area


def leer_observacion(anterior):
    """Observación opcional; si se deja vacía se mantiene la anterior."""
    while True:
        texto = " ".join(input("Observación (Enter para dejar la anterior): ").split())
        if not texto:
            return anterior
        if SEPARADOR in texto:
            print("No se permite el carácter ';'.")
        elif len(texto) > 120:
            print("Máximo 120 caracteres.")
        else:
            return texto


def fecha_hora_actual():
    """Fecha y hora actual en formato DD/MM/AAAA HH:MM:SS."""
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def convertir_fecha(texto):
    """Convierte el texto de una fecha en datetime para poder compararlas.
    Acepta fechas con segundos, con minutos o sin hora (registros antiguos).
    Si no se reconoce, devuelve la fecha mínima (queda al inicio del orden)."""
    for formato in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, formato)
        except ValueError:
            pass
    return datetime.min


def generar_codigo(codigos):
    """Genera el siguiente código EXP-AAAA-NNNN sumando 1 al mayor número del año.
    Generarlo automáticamente elimina los códigos repetidos o mal escritos."""
    prefijo = f"EXP-{datetime.now().year}-"
    mayor = 0
    for c in codigos:
        if c.startswith(prefijo):
            numero = c[len(prefijo):]
            if numero.isdigit() and int(numero) > mayor:
                mayor = int(numero)
    return f"{prefijo}{mayor + 1:04d}"


def normalizar_codigo(texto):
    """'exp-2026-1' -> 'EXP-2026-0001' (tolera minúsculas y ceros omitidos)."""
    texto = texto.strip().upper()
    partes = texto.split("-")
    if len(partes) == 3 and partes[0] == "EXP" and partes[2].isdigit():
        return f"EXP-{partes[1]}-{int(partes[2]):04d}"
    return texto


# =====================================================================
# 2. ARCHIVOS: guardar y cargar
# =====================================================================

def escribir_lineas(ruta, lineas):
    """Escribe primero en un archivo temporal y luego reemplaza el original.
    Si el programa se corta a mitad de la escritura, no se pierden los datos."""
    temporal = ruta + ".tmp"
    try:
        with open(temporal, "w", encoding="utf-8") as archivo:
            for linea in lineas:
                archivo.write(linea + "\n")
        os.replace(temporal, ruta)
        return True
    except OSError as error:
        print(f"ERROR: no se pudo guardar {os.path.basename(ruta)} ({error}).")
        return False


def guardar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis):
    lineas = []
    for i in range(len(codigos)):
        lineas.append(SEPARADOR.join(
            [codigos[i], fechas[i], tipos[i], remitentes[i], asuntos[i], dnis[i]]
        ))
    return escribir_lineas(ARCHIVO, lineas)


def guardar_seguimiento(codigos, seguimiento):
    """seguimiento.txt se escribe en el mismo orden que expedientes.txt."""
    lineas = []
    for codigo in codigos:
        s = seguimiento[codigo]
        lineas.append(SEPARADOR.join([
            codigo, s["estado"], s["prioridad"], s["area"], s["folios"],
            s["registro"], s["actualizacion"], s["observacion"],
        ]))
    return escribir_lineas(ARCHIVO_SEGUIMIENTO, lineas)


def guardar_todo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    ok1 = guardar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis)
    ok2 = guardar_seguimiento(codigos, seguimiento)
    return ok1 and ok2


def leer_lineas(ruta):
    """Devuelve las líneas del archivo separadas en campos ([] si no existe)."""
    if not os.path.exists(ruta):
        return []
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            return [linea.rstrip("\n").split(SEPARADOR) for linea in archivo if linea.strip()]
    except (OSError, UnicodeDecodeError) as error:
        print(f"ERROR: no se pudo leer {os.path.basename(ruta)} ({error}).")
        return []


def cargar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis):
    """Llena los arreglos desde expedientes.txt.
    Descarta líneas incompletas o con código repetido y devuelve cuántas descartó."""
    descartadas = 0
    for campos in leer_lineas(ARCHIVO):
        if len(campos) < 5 or not campos[0] or campos[0] in codigos:
            descartadas += 1
            continue
        codigos.append(campos[0])
        fechas.append(campos[1])
        tipos.append(campos[2])
        remitentes.append(campos[3])
        asuntos.append(campos[4])
        dnis.append(campos[5] if len(campos) > 5 else "")  # registros sin DNI
    return descartadas


def cargar_seguimiento(seguimiento):
    """Llena el diccionario de seguimiento desde seguimiento.txt."""
    for campos in leer_lineas(ARCHIVO_SEGUIMIENTO):
        if len(campos) < 8:
            continue
        seguimiento[campos[0]] = {
            "estado": campos[1],
            "prioridad": campos[2],
            "area": campos[3],
            "folios": campos[4],
            "registro": campos[5],
            "actualizacion": campos[6],
            "observacion": campos[7],
        }


def crear_seguimiento(prioridad, area, folios, ahora):
    """Seguimiento de un expediente nuevo: siempre empieza en 'Pendiente'."""
    return {
        "estado": "Pendiente",
        "prioridad": prioridad,
        "area": area,
        "folios": folios,
        "registro": ahora,
        "actualizacion": ahora,
        "observacion": "Sin observaciones",
    }


def completar_seguimiento(codigos, seguimiento):
    """Mantiene los dos archivos coherentes: crea el seguimiento que falte y
    descarta el que ya no tenga expediente. Devuelve cuántos cambios hizo."""
    cambios = 0
    for codigo in codigos:
        if codigo not in seguimiento:
            seguimiento[codigo] = crear_seguimiento("Media", "Sin asignar", "-", "No registrado")
            cambios += 1
    for codigo in list(seguimiento):
        if codigo not in codigos:
            del seguimiento[codigo]
            cambios += 1
    return cambios


# =====================================================================
# 3. BÚSQUEDA
# =====================================================================

def esta_ordenado_por_codigo(codigos):
    """True si los códigos están de menor a mayor (requisito de la búsqueda binaria)."""
    for i in range(1, len(codigos)):
        if codigos[i - 1] > codigos[i]:
            return False
    return True


def buscar_secuencial(codigos, buscado):
    """Revisa uno por uno. Devuelve (posición o -1, comparaciones hechas)."""
    for i in range(len(codigos)):
        if codigos[i] == buscado:
            return i, i + 1
    return -1, len(codigos)


def buscar_binaria(codigos, buscado):
    """Solo sirve si `codigos` está ordenado. Compara con el elemento del medio y
    descarta la mitad que no puede contenerlo. Devuelve (posición o -1, comparaciones).
    Funciona con texto porque EXP-AAAA-NNNN tiene siempre el mismo largo."""
    izquierda = 0
    derecha = len(codigos) - 1
    comparaciones = 0
    while izquierda <= derecha:
        medio = (izquierda + derecha) // 2
        comparaciones += 1
        if codigos[medio] == buscado:
            return medio, comparaciones
        if codigos[medio] < buscado:
            izquierda = medio + 1
        else:
            derecha = medio - 1
    return -1, comparaciones


def localizar_codigo(codigos, texto):
    """Elige el algoritmo: binaria si la lista está ordenada por código, si no secuencial.
    Devuelve (posición, nombre del método, comparaciones).
    Nota: verificar el orden recorre la lista una vez; con 100 expedientes es
    despreciable. En un sistema grande se guardaría una bandera 'ordenado'."""
    buscado = normalizar_codigo(texto)
    if esta_ordenado_por_codigo(codigos):
        posicion, pasos = buscar_binaria(codigos, buscado)
        return posicion, "binaria", pasos
    posicion, pasos = buscar_secuencial(codigos, buscado)
    return posicion, "secuencial", pasos


def buscar_expediente(codigos, texto):
    """Devuelve solo la posición del expediente (-1 si no existe)."""
    return localizar_codigo(codigos, texto)[0]


def buscar_coincidencias(valores, buscado, parcial=False):
    """Búsqueda secuencial que devuelve TODAS las posiciones que coinciden.
    parcial=True: basta con que el valor contenga el texto (ej.: parte del nombre).
    No distingue mayúsculas de minúsculas."""
    buscado = buscado.strip().lower()
    posiciones = []
    for i in range(len(valores)):
        valor = valores[i].lower()
        if (parcial and buscado in valor) or (not parcial and valor == buscado):
            posiciones.append(i)
    return posiciones


def columna_seguimiento(codigos, seguimiento, campo):
    """Lista con un campo del seguimiento, alineada con `codigos`
    (así se puede buscar en ella igual que en un arreglo paralelo)."""
    return [seguimiento[codigo][campo] for codigo in codigos]


# =====================================================================
# 4. ORDENAMIENTO (inserción)
# =====================================================================

def va_despues(a, b, descendente):
    """True si la clave `a` debe quedar después de la clave `b`."""
    return a < b if descendente else a > b


def ordenar_por_insercion(claves, listas, descendente=False):
    """Ordenamiento por inserción.
    claves[i] es el valor por el que se compara la posición i.
    Cada vez que se mueve una clave se mueve lo mismo en TODAS las `listas`,
    así los arreglos paralelos siguen alineados.
    Es estable: si dos claves son iguales, conservan su orden anterior."""
    claves = list(claves)  # copia: no se altera la lista que se recibe
    for i in range(1, len(claves)):
        clave = claves[i]
        guardados = [lista[i] for lista in listas]
        j = i - 1
        while j >= 0 and va_despues(claves[j], clave, descendente):
            claves[j + 1] = claves[j]
            for lista in listas:
                lista[j + 1] = lista[j]
            j -= 1
        claves[j + 1] = clave
        for k in range(len(listas)):
            listas[k][j + 1] = guardados[k]


def calcular_claves(campo, codigos, fechas, tipos, remitentes, seguimiento):
    """Arma la lista de claves según el criterio elegido."""
    if campo == "codigo":
        return list(codigos)
    if campo == "remitente":
        return [r.lower() for r in remitentes]
    if campo == "tipo":
        return [t.lower() for t in tipos]
    if campo == "fecha":
        return [convertir_fecha(f) for f in fechas]
    # prioridad: Alta=0, Media=1, Baja=2, desconocida=3
    claves = []
    for prioridad in columna_seguimiento(codigos, seguimiento, "prioridad"):
        if prioridad in PRIORIDADES_VALIDAS:
            claves.append(PRIORIDADES_VALIDAS.index(prioridad))
        else:
            claves.append(len(PRIORIDADES_VALIDAS))
    return claves


def elegir_criterio(titulo):
    """Muestra los criterios y devuelve (descripción, campo, descendente) o None."""
    descripciones = [c[0] for c in CRITERIOS]
    elegido = elegir_opcion(titulo, descripciones, True)
    if elegido is None:
        return None
    return CRITERIOS[descripciones.index(elegido)]


# =====================================================================
# 5. SALIDAS: mostrar información
# =====================================================================

def mostrar_expediente_completo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, i):
    s = seguimiento[codigos[i]]
    print(f"Código: {codigos[i]}")
    print(f"Fecha y hora: {fechas[i]}")
    print(f"Tipo: {tipos[i]}")
    print(f"Remitente: {remitentes[i]}")
    print(f"DNI: {dnis[i] or 'No registrado'}")
    print(f"Asunto: {asuntos[i]}")
    print("  -- Seguimiento --")
    print(f"  Estado: {s['estado']}")
    print(f"  Prioridad: {s['prioridad']}")
    print(f"  Área de destino: {s['area']}")
    print(f"  Folios: {s['folios']}")
    print(f"  Fecha de registro: {s['registro']}")
    print(f"  Última actualización: {s['actualizacion']}")
    print(f"  Observaciones: {s['observacion']}")


def mostrar_lista(posiciones, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    if not posiciones:
        print("No se encontraron expedientes.")
        return
    print(f"Se encontraron {len(posiciones)} expediente(s):")
    for p in posiciones:
        print(LINEA)
        mostrar_expediente_completo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, p)


def contar(valores, categorias):
    """Cuenta cuántos valores hay de cada categoría (arreglo de contadores).
    Devuelve (conteo, otros) donde conteo[k] corresponde a categorias[k]."""
    conteo = [0] * len(categorias)
    otros = 0
    for valor in valores:
        if valor in categorias:
            conteo[categorias.index(valor)] += 1
        else:
            otros += 1
    return conteo, otros


def imprimir_conteo(titulo, categorias, conteo, otros):
    print(f"\n{titulo}")
    for k in range(len(categorias)):
        print(f"  {categorias[k]:<12} {conteo[k]:>3}  {'#' * conteo[k]}")
    if otros:
        print(f"  {'Otros':<12} {otros:>3}")


def mostrar_reporte(codigos, tipos, seguimiento):
    """Reporte resumen: la información que antes había que contar a mano."""
    print("\n--- REPORTE RESUMEN ---")
    print(f"Total de expedientes: {len(codigos)} (capacidad: {MAX_EXPEDIENTES})")
    estados = columna_seguimiento(codigos, seguimiento, "estado")
    prioridades = columna_seguimiento(codigos, seguimiento, "prioridad")
    imprimir_conteo("Por estado:", ESTADOS_VALIDOS, *contar(estados, ESTADOS_VALIDOS))
    imprimir_conteo("Por prioridad:", PRIORIDADES_VALIDAS, *contar(prioridades, PRIORIDADES_VALIDAS))
    imprimir_conteo("Por tipo:", TIPOS_VALIDOS, *contar(tipos, TIPOS_VALIDOS))

    # Pendientes de prioridad Alta: los que requieren atención primero
    urgentes = []
    for i in range(len(codigos)):
        if estados[i] == "Pendiente" and prioridades[i] == "Alta":
            urgentes.append(codigos[i])
    print(f"\nPendientes con prioridad Alta: {len(urgentes)}")
    for codigo in urgentes:
        print(f"  - {codigo}")


# =====================================================================
# 6. OPERACIONES DEL MENÚ
# =====================================================================

def registrar_expediente(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    if len(codigos) >= MAX_EXPEDIENTES:
        print("Límite de expedientes alcanzado.")
        return

    codigo = generar_codigo(codigos)
    fecha = fecha_hora_actual()
    print(f"Código asignado: {codigo}")
    print(f"Fecha y hora de registro: {fecha}")

    tipo = elegir_opcion("Seleccione el tipo de documento:", TIPOS_VALIDOS)
    remitente = leer_texto("Ingrese remitente: ", 3, 80)
    dni = leer_dni("Ingrese DNI del remitente: ")
    asunto = leer_texto("Ingrese asunto: ", 5, 120)
    prioridad = elegir_opcion("Seleccione la prioridad:", PRIORIDADES_VALIDAS)
    area = leer_area_destino()
    folios = leer_folios("Ingrese número de folios: ")

    # Revisión antes de guardar: reduce los errores de digitación
    print(LINEA)
    print(f"{codigo} | {tipo} | {remitente} (DNI {dni})")
    print(f"Asunto: {asunto}")
    print(f"Prioridad: {prioridad} | Área: {area} | Folios: {folios}")
    if not confirmar("¿Los datos son correctos? ¿Registrar el expediente?"):
        print("Registro cancelado. No se guardó nada.")
        return

    codigos.append(codigo)
    fechas.append(fecha)
    tipos.append(tipo)
    remitentes.append(remitente)
    asuntos.append(asunto)
    dnis.append(dni)
    seguimiento[codigo] = crear_seguimiento(prioridad, area, folios, fecha)

    if guardar_todo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
        print(f"Expediente {codigo} registrado correctamente (estado: Pendiente).")


def menu_buscar(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    print("\n--- BUSCAR EXPEDIENTE ---")
    print("1. Por código")
    print("2. Por nombre del remitente")
    print("3. Por DNI")
    print("4. Por estado")
    print("5. Por prioridad")
    print("6. Por área de destino")
    print("7. Por número de folios")
    print("0. Volver")
    modo = input("Seleccione cómo buscar: ").strip()

    if modo == "1":
        texto = leer_no_vacio("Ingrese el código que desea buscar: ")
        posicion, metodo, pasos = localizar_codigo(codigos, texto)
        print(f"(Búsqueda {metodo}: {pasos} comparación(es) sobre {len(codigos)} expediente(s))")
        if posicion == -1:
            print("No existe el expediente.")
        else:
            print("Expediente encontrado:")
            mostrar_expediente_completo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, posicion)
        return

    if modo == "2":
        nombre = leer_no_vacio("Ingrese el nombre (o parte del nombre): ")
        posiciones = buscar_coincidencias(remitentes, nombre, parcial=True)
    elif modo == "3":
        posiciones = buscar_coincidencias(dnis, leer_dni("Ingrese el DNI: "))
    elif modo == "4":
        estado = elegir_opcion("Seleccione el estado a buscar:", ESTADOS_VALIDOS, True)
        if estado is None:
            return
        posiciones = buscar_coincidencias(columna_seguimiento(codigos, seguimiento, "estado"), estado)
    elif modo == "5":
        prioridad = elegir_opcion("Seleccione la prioridad a buscar:", PRIORIDADES_VALIDAS, True)
        if prioridad is None:
            return
        posiciones = buscar_coincidencias(columna_seguimiento(codigos, seguimiento, "prioridad"), prioridad)
    elif modo == "6":
        area = leer_area_destino()
        posiciones = buscar_coincidencias(columna_seguimiento(codigos, seguimiento, "area"), area, parcial=True)
    elif modo == "7":
        folios = leer_folios("Ingrese el número de folios que desea buscar: ")
        posiciones = buscar_coincidencias(columna_seguimiento(codigos, seguimiento, "folios"), folios)
    elif modo == "0":
        return
    else:
        print("Opción no válida.")
        return

    mostrar_lista(posiciones, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)


def menu_ordenar(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    """Reordena los arreglos y guarda el nuevo orden en los archivos."""
    criterio = elegir_criterio("\n--- ORDENAR EXPEDIENTES ---")
    if criterio is None:
        return
    descripcion, campo, descendente = criterio

    claves = calcular_claves(campo, codigos, fechas, tipos, remitentes, seguimiento)
    orden_anterior = list(codigos)
    ordenar_por_insercion(claves, [codigos, fechas, tipos, remitentes, asuntos, dnis], descendente)

    texto = descripcion[0].lower() + descripcion[1:]  # "Por código" -> "por código"
    if codigos == orden_anterior:
        print(f"Los expedientes ya estaban ordenados {texto}.")
    elif guardar_todo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
        print(f"Expedientes ordenados {texto} y guardados.")
    if campo == "codigo" and not descendente:
        print("La búsqueda por código usará ahora búsqueda binaria.")


def menu_listar(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    """Muestra los expedientes en el orden elegido SIN modificar los archivos:
    se ordena solo una lista de posiciones [0, 1, 2, ...] con la misma inserción."""
    opciones = ["Orden actual (como están guardados)"] + [c[0] for c in CRITERIOS]
    elegido = elegir_opcion("\n--- LISTAR EXPEDIENTES ---", opciones, True)
    if elegido is None:
        return
    posiciones = list(range(len(codigos)))
    if elegido != opciones[0]:
        _, campo, descendente = CRITERIOS[opciones.index(elegido) - 1]
        claves = calcular_claves(campo, codigos, fechas, tipos, remitentes, seguimiento)
        ordenar_por_insercion(claves, [posiciones], descendente)
    mostrar_lista(posiciones, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)


def cambiar_estado(codigos, seguimiento):
    """Actualiza el estado del trámite; si se deriva, pide la nueva área."""
    posicion = buscar_expediente(codigos, leer_no_vacio("Ingrese el código del expediente: "))
    if posicion == -1:
        print("No existe el expediente.")
        return

    codigo = codigos[posicion]
    s = seguimiento[codigo]
    print(f"Estado actual de {codigo}: {s['estado']} (área: {s['area']})")

    nuevo = elegir_opcion("Estados disponibles:", ESTADOS_VALIDOS, True)
    if nuevo is None:
        print("Operación cancelada.")
        return
    if nuevo == s["estado"] and nuevo != "Derivado":
        print("El expediente ya tiene ese estado.")
        return

    if nuevo == "Derivado":
        s["area"] = leer_area_destino()
    s["observacion"] = leer_observacion(s["observacion"])
    s["estado"] = nuevo
    s["actualizacion"] = fecha_hora_actual()
    if guardar_seguimiento(codigos, seguimiento):
        print(f"Estado de {codigo} cambiado a: {nuevo}.")


def eliminar_expediente(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    """Elimina un expediente de los dos archivos, pidiendo confirmación."""
    posicion = buscar_expediente(codigos, leer_no_vacio("Ingrese el código del expediente a eliminar: "))
    if posicion == -1:
        print("No existe el expediente.")
        return

    print("Se eliminará el siguiente expediente:")
    mostrar_expediente_completo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, posicion)
    if not confirmar("¿Está seguro de eliminarlo? Esta acción no se puede deshacer."):
        print("Eliminación cancelada.")
        return

    codigo = codigos[posicion]
    for lista in (codigos, fechas, tipos, remitentes, asuntos, dnis):
        del lista[posicion]  # se borra la misma posición en los seis arreglos
    del seguimiento[codigo]

    if guardar_todo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
        print(f"Expediente {codigo} eliminado correctamente.")


# =====================================================================
# 7. PROGRAMA PRINCIPAL
# =====================================================================

def main():
    # Arreglos paralelos: la posición i de cada lista es el mismo expediente.
    codigos = []
    fechas = []
    tipos = []
    remitentes = []
    asuntos = []
    dnis = []
    seguimiento = {}  # código -> datos de seguimiento

    descartadas = cargar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis)
    if codigos:
        print(f"Se cargaron {len(codigos)} expediente(s) desde {os.path.basename(ARCHIVO)}.")
    if descartadas:
        print(f"Aviso: se ignoraron {descartadas} línea(s) dañadas o repetidas del archivo.")

    cargar_seguimiento(seguimiento)
    if completar_seguimiento(codigos, seguimiento) or descartadas:
        guardar_todo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)

    opciones_que_requieren_datos = ["2", "3", "4", "5", "6", "7"]

    try:
        while True:
            print("\n===== MESA DE PARTES =====")
            print("1. Registrar expediente")
            print("2. Buscar expediente")
            print("3. Ordenar expedientes")
            print("4. Listar expedientes")
            print("5. Cambiar estado de un expediente")
            print("6. Eliminar expediente")
            print("7. Reporte resumen")
            print("0. Salir")
            opcion = input("Seleccione una opción: ").strip()

            if opcion in opciones_que_requieren_datos and not codigos:
                print("No hay expedientes registrados.")
            elif opcion == "1":
                registrar_expediente(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
            elif opcion == "2":
                menu_buscar(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
            elif opcion == "3":
                if len(codigos) < 2:
                    print("Se necesitan al menos dos expedientes para ordenar.")
                else:
                    menu_ordenar(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
            elif opcion == "4":
                menu_listar(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
            elif opcion == "5":
                cambiar_estado(codigos, seguimiento)
            elif opcion == "6":
                eliminar_expediente(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
            elif opcion == "7":
                mostrar_reporte(codigos, tipos, seguimiento)
            elif opcion == "0":
                break
            else:
                print("Opción no válida. Intente nuevamente.")
    except (KeyboardInterrupt, EOFError):
        print("\nSe interrumpió el programa.")

    # Siempre se guarda al salir, incluso si se cerró con Ctrl+C
    guardar_todo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
    print("Datos guardados. Saliendo del sistema.")


if __name__ == "__main__":
    main()
