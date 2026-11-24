"""Generador PDF mínimo para los reportes (sin dependencias externas).

Soporta texto Latin-1 con Helvetica, que cubre los acentos del español.
Para algo más elaborado se podría añadir reportlab a requirements.txt.
"""

MAX_FILAS = 35


def _escapar(texto):
    return (
        str(texto)
        .replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
    )


def _celda(texto, ancho):
    valor = str(texto if texto is not None else "")
    limite = max(6, int(ancho / 6))
    return valor if len(valor) <= limite else valor[: limite - 1] + "…"


def generar_pdf(titulo, columnas, filas):
    """Devuelve los bytes de un PDF de una página con una tabla."""
    operaciones = [
        "BT",
        "/F1 16 Tf",
        f"({_escapar(titulo)}) Tj",
        "ET",
    ]

    if not columnas:
        columnas = ["Resultado"]
        filas = [[str(filas)]]

    ancho_tabla = 515
    ancho_col = ancho_tabla / len(columnas)
    y = 775

    def fila(values, fuente="F1"):
        nonlocal y
        if y < 50:
            return
        operaciones.append("BT")
        operaciones.append(f"/{fuente} 10 Tf")
        for i, valor in enumerate(values):
            x = 40 + i * ancho_col
            operaciones.append(f"1 0 0 1 {x:.1f} {y} Tm ({_escapar(_celda(valor, ancho_col))}) Tj")
        operaciones.append("ET")
        y -= 16

    fila(columnas, "F1")
    y -= 4
    for registro in filas[:MAX_FILAS]:
        fila(registro)

    if len(filas) > MAX_FILAS:
        operaciones.append("BT /F1 9 Tf")
        operaciones.append(f"1 0 0 1 40 {max(y - 8, 30)} Tm (Mostrando las primeras {MAX_FILAS} filas) Tj")
        operaciones.append("ET")

    contenido = "\n".join(operaciones).encode("latin-1", errors="replace")

    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(contenido)} >>\nstream\n".encode("latin-1")
        + contenido
        + b"\nendstream",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for numero, objeto in enumerate(objetos, 1):
        offsets.append(len(pdf))
        pdf += f"{numero} 0 obj\n".encode("latin-1") + objeto + b"\nendobj\n"

    xref = len(pdf)
    pdf += f"xref\n0 {len(objetos) + 1}\n".encode("latin-1")
    pdf += b"0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n".encode("latin-1")
    pdf += (
        f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref}\n%%EOF\n"
    ).encode("latin-1")

    return bytes(pdf)
