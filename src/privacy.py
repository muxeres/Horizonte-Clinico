import re


_CONTACTO = re.compile(
    r"\bdatos\s+de\s+contacto\s*:[^\r\n]*",
    re.IGNORECASE,
)

_CORREO = re.compile(
    r"[\w.+-]+@[\w.-]+\.\w+"
)

_RUT = re.compile(
    r"(?<!\w)(?:\d{1,2}\.\d{3}\.\d{3}|\d{7,8})"
    r"[ \t]*-[ \t]*[\dkK]\b"
)

_TELEFONO = re.compile(
    r"(?<!\w)(?:\+?56[ -]?)?9[ -]?\d{4}[ -]?\d{4}\b"
)


def ocultar_datos_personales(texto: str) -> str:
    """Conserva los fragmentos clínicos literales fuera de los datos ocultos."""

    for patron in (_CONTACTO, _CORREO, _RUT, _TELEFONO):
        texto = patron.sub("[OCULTO]", texto)

    return texto