import os
from datetime import datetime

MAX_EXPEDIENTES = 100


# =====================================================================
# PARTE 1: ARCHIVO expedientes.txt  (datos básicos del expediente)
# =====================================================================

ARCHIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expedientes.txt")
SEPARADOR = ";"
TIPOS_VALIDOS = ["Oficio", "Carta", "Solicitud", "Informe", "Memorando"]


def leer_no_vacio(mensaje):
    """Solicita un dato hasta que no esté vacío."""
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("Este campo no puede estar vacío.")


def elegir_opcion(titulo, opciones, permitir_cancelar=False):
    """Muestra las opciones numeradas y devuelve la elegida (solo se escribe el número).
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


def generar_codigo(codigos):
    """Genera el siguiente código EXP-AAAA-NNNN sumando 1 al último número."""
    anio = str(datetime.now().year)
    prefijo = f"EXP-{anio}-"
    mayor = 0
    for c in codigos:
        if c.startswith(prefijo):
            numero = c[len(prefijo):]
            if numero.isdigit() and int(numero) > mayor:
                mayor = int(numero)
    return f"{prefijo}{mayor + 1:04d}"


def leer_fecha(mensaje):

    while True:
        texto = leer_no_vacio(mensaje)
        try:
            fecha = datetime.strptime(texto, "%d/%m/%Y")
        except ValueError:
            print("Fecha inválida. Use DD/MM/AAAA (ej.: 02/03/2026).")
            continue
        if fecha > datetime.now():
            print("La fecha no puede ser futura.")
            continue
        return fecha.strftime("%d/%m/%Y")


def convertir_fecha(texto):
    """Convierte el texto de una fecha en datetime. Acepta las fechas con
    segundos, con minutos o sin hora (expedientes antiguos)."""
    for formato in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, formato)
        except ValueError:
            pass
    return datetime.min


def leer_tipo(mensaje):

    return elegir_opcion(mensaje, TIPOS_VALIDOS)


def leer_dni(mensaje):

    while True:
        texto = leer_no_vacio(mensaje)
        if texto.isdigit() and len(texto) == 8:
            return texto
        print("DNI inválido. Debe tener 8 dígitos numéricos.")


def leer_texto(mensaje, minimo, maximo):

    while True:
        texto = leer_no_vacio(mensaje)
        if SEPARADOR in texto:
            print("No se permite el carácter ';'.")
        elif not (minimo <= len(texto) <= maximo):
            print(f"Debe tener entre {minimo} y {maximo} caracteres.")
        else:
            return texto


def guardar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis):

    with open(ARCHIVO, "w", encoding="utf-8") as archivo:
        for i in range(len(codigos)):
            linea = SEPARADOR.join(
                [codigos[i], fechas[i], tipos[i], remitentes[i], asuntos[i], dnis[i]]
            )
            archivo.write(linea + "\n")


def cargar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis):

    if not os.path.exists(ARCHIVO):
        return 0
    with open(ARCHIVO, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            campos = linea.rstrip("\n").split(SEPARADOR)
            if len(campos) < 5:
                continue
            codigos.append(campos[0])
            fechas.append(campos[1])
            tipos.append(campos[2])
            remitentes.append(campos[3])
            asuntos.append(campos[4])
            dnis.append(campos[5] if len(campos) > 5 else "")
    return len(codigos)


def mostrar_expediente(codigos, fechas, tipos, remitentes, asuntos, dnis, i):

    print(f"Código: {codigos[i]}")
    print(f"Fecha y hora: {fechas[i]}")
    print(f"Tipo: {tipos[i]}")
    print(f"Remitente: {remitentes[i]}")
    print(f"DNI: {dnis[i]}")
    print(f"Asunto: {asuntos[i]}")


def buscar_por_nombre(remitentes, texto):

    texto = texto.strip().lower()
    return [i for i in range(len(remitentes)) if texto in remitentes[i].lower()]


def buscar_por_dni(dnis, dni):

    dni = dni.strip()
    return [i for i in range(len(dnis)) if dnis[i] == dni]


def buscar_por_folios(codigos, seguimiento, folios):
    """Devuelve las posiciones que coinciden con el número de folios."""
    folios = str(folios).strip()
    return [
        i for i, codigo in enumerate(codigos)
        if seguimiento[codigo]["folios"] == folios
    ]


def buscar_expediente(codigos, codigo_buscado):

    codigo_buscado = codigo_buscado.strip().upper()
    for i in range(len(codigos)):
        if codigos[i] == codigo_buscado:
            return i
    return -1


def ordenar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis):
    """Ordena los expedientes por código mediante inserción."""
    for i in range(1, len(codigos)):
        codigo = codigos[i]
        fecha = fechas[i]
        tipo = tipos[i]
        remitente = remitentes[i]
        asunto = asuntos[i]
        dni = dnis[i]  # también se mueve el DNI
        j = i - 1
        while j >= 0 and codigos[j] > codigo:
            codigos[j + 1] = codigos[j]
            fechas[j + 1] = fechas[j]
            tipos[j + 1] = tipos[j]
            remitentes[j + 1] = remitentes[j]
            asuntos[j + 1] = asuntos[j]
            dnis[j + 1] = dnis[j]
            j -= 1
        codigos[j + 1] = codigo
        fechas[j + 1] = fecha
        tipos[j + 1] = tipo
        remitentes[j + 1] = remitente
        asuntos[j + 1] = asunto
        dnis[j + 1] = dni


def listar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    if not codigos:
        print("No hay expedientes registrados.")
        return
    for i in range(len(codigos)):
        print("-" * 45)
        mostrar_expediente_completo(
            codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, i
        )


def indices_por_nombre(remitentes):

    return sorted(range(len(remitentes)), key=lambda i: remitentes[i].lower())


def indices_por_fecha(fechas, mas_antiguo_primero=True):

    return sorted(
        range(len(fechas)),
        key=lambda i: convertir_fecha(fechas[i]),
        reverse=not mas_antiguo_primero,
    )


def listar_por_indices(indices, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    if not indices:
        print("No se encontraron expedientes.")
        return
    for i in indices:
        print("-" * 45)
        mostrar_expediente_completo(
            codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, i
        )


def menu_listar(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    if not codigos:
        print("No hay expedientes registrados.")
        return

    print("\n--- LISTAR EXPEDIENTES ---")
    print("1. Todos (orden actual)")
    print("2. Por orden alfabético (nombre del remitente, A-Z)")
    print("3. Por fecha: del más antiguo al más nuevo")
    print("4. Por fecha: del más nuevo al más antiguo")
    print("5. Por prioridad: Alta, Media, Baja")
    print("6. Por prioridad: Baja, Media, Alta")
    print("0. Volver")
    modo = input("Seleccione cómo listar: ").strip()

    if modo == "1":
        listar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
    elif modo == "2":
        indices = indices_por_nombre(remitentes)
        listar_por_indices(indices, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
    elif modo == "3":
        indices = indices_por_fecha(fechas, True)
        listar_por_indices(indices, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
    elif modo == "4":
        indices = indices_por_fecha(fechas, False)
        listar_por_indices(indices, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
    elif modo == "5":
        indices = posiciones_por_prioridad(codigos, seguimiento, True)
        listar_por_indices(indices, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
    elif modo == "6":
        indices = posiciones_por_prioridad(codigos, seguimiento, False)
        listar_por_indices(indices, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
    elif modo == "0":
        return
    else:
        print("Opción no válida.")


def ordenar_por_campo(codigos, fechas, tipos, remitentes, asuntos, dnis,
                      lista_clave, transformar, descendente=False):

    for i in range(1, len(codigos)):
        codigo = codigos[i]
        fecha = fechas[i]
        tipo = tipos[i]
        remitente = remitentes[i]
        asunto = asuntos[i]
        dni = dnis[i]
        clave = transformar(lista_clave[i])
        j = i - 1
        while j >= 0 and (
            (transformar(lista_clave[j]) < clave) if descendente
            else (transformar(lista_clave[j]) > clave)
        ):
            codigos[j + 1] = codigos[j]
            fechas[j + 1] = fechas[j]
            tipos[j + 1] = tipos[j]
            remitentes[j + 1] = remitentes[j]
            asuntos[j + 1] = asuntos[j]
            dnis[j + 1] = dnis[j]
            j -= 1
        codigos[j + 1] = codigo
        fechas[j + 1] = fecha
        tipos[j + 1] = tipo
        remitentes[j + 1] = remitente
        asuntos[j + 1] = asunto
        dnis[j + 1] = dni


def texto_minuscula(valor):
    return valor.lower()


def texto_fecha(valor):
    return convertir_fecha(valor)


def menu_ordenar(codigos, fechas, tipos, remitentes, asuntos, dnis):

    print("\n--- ORDENAR EXPEDIENTES ---")
    print("1. Por código (menor a mayor)")
    print("2. Por código (mayor a menor)")
    print("3. Por nombre del remitente (A-Z)")
    print("4. Por nombre del remitente (Z-A)")
    print("5. Por fecha (más antiguo primero)")
    print("6. Por fecha (más nuevo primero)")
    print("7. Por tipo de documento")
    print("0. Volver")
    modo = input("Seleccione cómo ordenar: ").strip()

    criterios = {
        "1": (codigos, texto_minuscula, False, "código (menor a mayor)"),
        "2": (codigos, texto_minuscula, True, "código (mayor a menor)"),
        "3": (remitentes, texto_minuscula, False, "nombre (A-Z)"),
        "4": (remitentes, texto_minuscula, True, "nombre (Z-A)"),
        "5": (fechas, texto_fecha, False, "fecha (más antiguo primero)"),
        "6": (fechas, texto_fecha, True, "fecha (más nuevo primero)"),
        "7": (tipos, texto_minuscula, False, "tipo de documento"),
    }

    if modo == "0":
        return
    if modo not in criterios:
        print("Opción no válida.")
        return

    lista_clave, transformar, descendente, descripcion = criterios[modo]
    orden_anterior = list(codigos)
    ordenar_por_campo(codigos, fechas, tipos, remitentes, asuntos, dnis,
                      lista_clave, transformar, descendente)

    if codigos == orden_anterior:
        print(f"Los expedientes ya estaban ordenados por {descripcion}.")
    else:
        guardar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis)
        print(f"Expedientes ordenados por {descripcion} y guardados en el archivo.")


def esta_ordenado_por_codigo(codigos):
    """True si los códigos están de menor a mayor."""
    for i in range(1, len(codigos)):
        if codigos[i - 1] > codigos[i]:
            return False
    return True


# =====================================================================
# PARTE 2: ARCHIVO seguimiento.txt  (estado y seguimiento del expediente)
# =====================================================================

ARCHIVO_SEGUIMIENTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seguimiento.txt")
ESTADOS_VALIDOS = ["Pendiente", "En proceso", "Derivado", "Atendido", "Archivado"]
PRIORIDADES_VALIDAS = ["Alta", "Media", "Baja"]
AREAS_DESTINO = ["Administración", "Archivo", "Asesoría Jurídica", "Contabilidad", "Dirección General", "Mesa de Partes", "Recursos Humanos", "Secretaría General"]


def fecha_hora_actual():
    """Fecha y hora actual en formato DD/MM/AAAA HH:MM:SS."""
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def leer_prioridad(mensaje):
    """Elige la prioridad por número: 1. Alta, 2. Media, 3. Baja."""
    return elegir_opcion(mensaje, PRIORIDADES_VALIDAS)


def leer_area_destino():
    """Permite elegir el área de destino de una lista numerada."""
    opciones = AREAS_DESTINO + ["Otra área (ingresar manualmente)"]
    area = elegir_opcion("Seleccione el área de destino:", opciones)
    if area == "Otra área (ingresar manualmente)":
        return leer_texto("Ingrese el área de destino: ", 3, 50)
    return area


def leer_folios(mensaje):
    """Pide el número de folios (entero entre 1 y 999)."""
    while True:
        texto = leer_no_vacio(mensaje)
        if texto.isdecimal() and 1 <= int(texto) <= 999:
            return str(int(texto))
        print("Número de folios inválido. Ingrese un número entre 1 y 999.")


def leer_estado(mensaje):
    """Elige el estado por número (devuelve None si cancela)."""
    return elegir_opcion(mensaje, ESTADOS_VALIDOS, True)


def leer_observacion(anterior):
    """Pide una observación opcional; si se deja vacía se mantiene la anterior."""
    while True:
        texto = input("Observación (Enter para dejar la anterior): ").strip()
        if not texto:
            return anterior
        if SEPARADOR in texto:
            print("No se permite el carácter ';'.")
        elif len(texto) > 120:
            print("Máximo 120 caracteres.")
        else:
            return texto


def crear_seguimiento(prioridad, area, folios, ahora=None):
    """Crea el seguimiento de un expediente nuevo: siempre empieza en Pendiente."""
    if ahora is None:
        ahora = fecha_hora_actual()
    return {
        "estado": "Pendiente",
        "prioridad": prioridad,
        "area": area,
        "folios": folios,
        "registro": ahora,
        "actualizacion": ahora,
        "observacion": "Sin observaciones",
    }


def seguimiento_por_defecto():
    """Seguimiento para expedientes antiguos que aún no lo tenían."""
    return {
        "estado": "Pendiente",
        "prioridad": "Media",
        "area": "Sin asignar",
        "folios": "-",
        "registro": "No registrado",
        "actualizacion": "No registrado",
        "observacion": "Sin observaciones",
    }


def guardar_seguimiento(codigos, seguimiento):
    """Escribe seguimiento.txt en el mismo orden que expedientes.txt."""
    with open(ARCHIVO_SEGUIMIENTO, "w", encoding="utf-8") as archivo:
        for codigo in codigos:
            s = seguimiento[codigo]
            linea = SEPARADOR.join([
                codigo, s["estado"], s["prioridad"], s["area"], s["folios"],
                s["registro"], s["actualizacion"], s["observacion"],
            ])
            archivo.write(linea + "\n")


def cargar_seguimiento(seguimiento):
    """Lee seguimiento.txt (si existe) y llena el diccionario."""
    if not os.path.exists(ARCHIVO_SEGUIMIENTO):
        return
    with open(ARCHIVO_SEGUIMIENTO, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            campos = linea.rstrip("\n").split(SEPARADOR)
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


def completar_seguimiento(codigos, seguimiento):
    """Mantiene ambos archivos coherentes: crea el seguimiento que falte y
    descarta el que ya no tenga expediente. Devuelve cuántos cambios hizo."""
    cambios = 0
    for codigo in codigos:
        if codigo not in seguimiento:
            seguimiento[codigo] = seguimiento_por_defecto()
            cambios += 1
    for codigo in list(seguimiento):
        if codigo not in codigos:
            del seguimiento[codigo]
            cambios += 1
    return cambios


def mostrar_seguimiento(seguimiento, codigo):
    """Imprime los datos de seguimiento.txt de un expediente."""
    s = seguimiento[codigo]
    print(f"Estado: {s['estado']}")
    print(f"Prioridad: {s['prioridad']}")
    print(f"Área de destino: {s['area']}")
    print(f"Folios: {s['folios']}")
    print(f"Fecha de registro: {s['registro']}")
    print(f"Última actualización: {s['actualizacion']}")
    print(f"Observaciones: {s['observacion']}")


def buscar_por_estado(codigos, seguimiento, estado):
    """Posiciones de los expedientes que están en ese estado."""
    return [i for i in range(len(codigos)) if seguimiento[codigos[i]]["estado"] == estado]


def buscar_por_prioridad(codigos, seguimiento, prioridad):
    """Posiciones de los expedientes que tienen esa prioridad."""
    return [i for i in range(len(codigos)) if seguimiento[codigos[i]]["prioridad"] == prioridad]


def buscar_por_area(codigos, seguimiento, texto):
    """Posiciones de los expedientes cuya área de destino contiene el texto."""
    texto = texto.strip().lower()
    return [i for i in range(len(codigos)) if texto in seguimiento[codigos[i]]["area"].lower()]


def posiciones_por_prioridad(codigos, seguimiento, mayor_primero=True):
    """Todas las posiciones ordenadas por prioridad (Alta > Media > Baja).
    A igual prioridad se mantiene el orden actual."""
    def rango(i):
        prioridad = seguimiento[codigos[i]]["prioridad"]
        if prioridad in PRIORIDADES_VALIDAS:
            return PRIORIDADES_VALIDAS.index(prioridad)
        return len(PRIORIDADES_VALIDAS)
    return sorted(range(len(codigos)), key=rango, reverse=not mayor_primero)


def cambiar_estado(codigos, seguimiento):
    """Cambia el estado de un expediente y guarda seguimiento.txt."""
    codigo = leer_no_vacio("Ingrese el código del expediente: ")
    posicion = buscar_expediente(codigos, codigo)
    if posicion == -1:
        print("No existe el expediente.")
        return

    codigo = codigos[posicion]
    s = seguimiento[codigo]
    print(f"Estado actual de {codigo}: {s['estado']}")

    nuevo = leer_estado("Estados disponibles:")
    if nuevo is None:
        print("Operación cancelada.")
        return
    if nuevo == s["estado"]:
        print("El expediente ya tiene ese estado.")
        return

    s["observacion"] = leer_observacion(s["observacion"])
    s["estado"] = nuevo
    s["actualizacion"] = fecha_hora_actual()
    guardar_seguimiento(codigos, seguimiento)
    print(f"Estado de {codigo} cambiado a: {nuevo}.")


# =====================================================================
# PARTE 3: FUNCIONES QUE USAN LOS DOS ARCHIVOS A LA VEZ
# =====================================================================

def mostrar_expediente_completo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, i):
    """Muestra los datos de expedientes.txt y de seguimiento.txt."""
    mostrar_expediente(codigos, fechas, tipos, remitentes, asuntos, dnis, i)
    print("  -- Seguimiento --")
    mostrar_seguimiento(seguimiento, codigos[i])


def registrar_expediente(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):

    if len(codigos) >= MAX_EXPEDIENTES:
        print("Límite de expedientes alcanzado.")
        return

    codigo = generar_codigo(codigos)
    fecha = fecha_hora_actual()  # la fecha y hora se registran solas
    print(f"Código asignado: {codigo}")
    print(f"Fecha y hora de registro: {fecha}")

    tipo = leer_tipo("Seleccione el tipo de documento:")
    remitente = leer_texto("Ingrese remitente: ", 3, 80)
    dni = leer_dni("Ingrese DNI del remitente: ")
    asunto = leer_texto("Ingrese asunto: ", 5, 120)

    # datos que van a seguimiento.txt (el estado se asigna solo: Pendiente)
    prioridad = leer_prioridad("Seleccione la prioridad:")
    area = leer_area_destino()
    folios = leer_folios("Ingrese número de folios: ")

    codigos.append(codigo)
    fechas.append(fecha)
    tipos.append(tipo)
    remitentes.append(remitente)
    asuntos.append(asunto)
    dnis.append(dni)
    seguimiento[codigo] = crear_seguimiento(prioridad, area, folios, fecha)

    guardar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis)
    guardar_seguimiento(codigos, seguimiento)
    print("Expediente registrado correctamente (estado: Pendiente).")


def mostrar_lista_completa(posiciones, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    """Muestra varios expedientes con los datos de los dos archivos."""
    print(f"Se encontraron {len(posiciones)} expediente(s):")
    for p in posiciones:
        print("-" * 35)
        mostrar_expediente_completo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, p)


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
        codigo = leer_no_vacio("Ingrese el código que desea buscar: ")
        posicion = buscar_expediente(codigos, codigo)
        if posicion == -1:
            print("No existe el expediente.")
        else:
            print("Expediente encontrado:")
            mostrar_expediente_completo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, posicion)

    elif modo == "2":
        nombre = leer_no_vacio("Ingrese el nombre (o parte del nombre): ")
        posiciones = buscar_por_nombre(remitentes, nombre)
        if not posiciones:
            print("No se encontraron expedientes con ese nombre.")
        else:
            print(f"Se encontraron {len(posiciones)} expediente(s):")
            for p in posiciones:
                print("-" * 35)
                mostrar_expediente_completo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, p)

    elif modo == "3":
        dni = leer_dni("Ingrese el DNI: ")
        posiciones = buscar_por_dni(dnis, dni)
        if not posiciones:
            print("No se encontraron expedientes con ese DNI.")
        else:
            print(f"Se encontraron {len(posiciones)} expediente(s):")
            for p in posiciones:
                print("-" * 35)
                mostrar_expediente_completo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, p)

    elif modo == "4":
        estado = elegir_opcion("Seleccione el estado a buscar:", ESTADOS_VALIDOS, True)
        if estado is None:
            print("Búsqueda cancelada.")
            return
        posiciones = buscar_por_estado(codigos, seguimiento, estado)
        if not posiciones:
            print(f"No hay expedientes en estado {estado}.")
        else:
            mostrar_lista_completa(posiciones, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)

    elif modo == "5":
        print("\n--- BUSCAR POR PRIORIDAD ---")
        print("1. De mayor a menor prioridad (Alta, Media, Baja)")
        print("2. De menor a mayor prioridad (Baja, Media, Alta)")
        print("3. Solo una prioridad")
        print("0. Volver")
        sub = input("Seleccione una opción: ").strip()

        if sub == "1":
            posiciones = posiciones_por_prioridad(codigos, seguimiento, True)
            mostrar_lista_completa(posiciones, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
        elif sub == "2":
            posiciones = posiciones_por_prioridad(codigos, seguimiento, False)
            mostrar_lista_completa(posiciones, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
        elif sub == "3":
            prioridad = elegir_opcion("Seleccione la prioridad a buscar:", PRIORIDADES_VALIDAS, True)
            if prioridad is None:
                print("Búsqueda cancelada.")
                return
            posiciones = buscar_por_prioridad(codigos, seguimiento, prioridad)
            if not posiciones:
                print(f"No hay expedientes con prioridad {prioridad}.")
            else:
                mostrar_lista_completa(posiciones, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)
        elif sub == "0":
            return
        else:
            print("Opción no válida.")

    elif modo == "6":
        area = leer_area_destino()
        posiciones = buscar_por_area(codigos, seguimiento, area)
        if not posiciones:
            print("No se encontraron expedientes en esa área.")
        else:
            mostrar_lista_completa(posiciones, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)

    elif modo == "7":
        folios = leer_folios("Ingrese el número de folios que desea buscar: ")
        posiciones = buscar_por_folios(codigos, seguimiento, folios)
        if not posiciones:
            print(f"No se encontraron expedientes con {folios} folio(s).")
        else:
            mostrar_lista_completa(posiciones, codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)

    elif modo == "0":
        return
    else:
        print("Opción no válida.")


def eliminar_expediente(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento):
    """Elimina un expediente de los dos archivos, pidiendo confirmación."""
    codigo = leer_no_vacio("Ingrese el código del expediente a eliminar: ")
    posicion = buscar_expediente(codigos, codigo)
    if posicion == -1:
        print("No existe el expediente.")
        return

    print("Se eliminará el siguiente expediente:")
    mostrar_expediente_completo(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento, posicion)

    decision = elegir_opcion(
        "¿Está seguro de eliminarlo? Esta acción no se puede deshacer.",
        ["Sí, eliminar", "No, cancelar"],
    )
    if decision != "Sí, eliminar":
        print("Eliminación cancelada.")
        return

    codigo = codigos[posicion]
    del codigos[posicion]
    del fechas[posicion]
    del tipos[posicion]
    del remitentes[posicion]
    del asuntos[posicion]
    del dnis[posicion]
    del seguimiento[codigo]

    guardar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis)
    guardar_seguimiento(codigos, seguimiento)
    print(f"Expediente {codigo} eliminado correctamente.")


def main():

    codigos = []
    fechas = []
    tipos = []
    remitentes = []
    asuntos = []
    dnis = []
    seguimiento = {}

    cantidad = cargar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis)
    if cantidad:
        print(f"Se cargaron {cantidad} expediente(s) desde {os.path.basename(ARCHIVO)}.")

    cargar_seguimiento(seguimiento)
    if completar_seguimiento(codigos, seguimiento):
        guardar_seguimiento(codigos, seguimiento)

    while True:
        print("\n===== MESA DE PARTES =====")
        print("1. Registrar expediente")
        print("2. Buscar expediente")
        print("3. Ordenar expedientes")
        print("4. Listar expedientes")
        print("5. Cambiar estado de un expediente")
        print("6. Eliminar expediente")
        print("0. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            registrar_expediente(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)

        elif opcion == "2":
            if not codigos:
                print("No hay expedientes registrados.")
                continue
            menu_buscar(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)

        elif opcion == "3":
            if len(codigos) < 2:
                print("Se necesitan al menos dos expedientes para ordenar.")
            else:
                menu_ordenar(codigos, fechas, tipos, remitentes, asuntos, dnis)
                # seguimiento.txt se reescribe en el mismo orden que expedientes.txt
                guardar_seguimiento(codigos, seguimiento)

        elif opcion == "4":
            menu_listar(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)

        elif opcion == "5":
            if not codigos:
                print("No hay expedientes registrados.")
                continue
            cambiar_estado(codigos, seguimiento)

        elif opcion == "6":
            if not codigos:
                print("No hay expedientes registrados.")
                continue
            eliminar_expediente(codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento)

        elif opcion == "0":
            guardar_expedientes(codigos, fechas, tipos, remitentes, asuntos, dnis)
            guardar_seguimiento(codigos, seguimiento)
            print("Saliendo del sistema.")
            break

        else:
            print("Opción no válida. Intente nuevamente.")


if __name__ == "__main__":
    main()