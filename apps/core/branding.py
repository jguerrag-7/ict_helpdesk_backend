from django.templatetags.static import static


class BrandCatalog:
    """Reúne los recursos y valores de marca de J&G Mesa de Ayuda TI que sirve el backend."""

    NAME = "J&G Mesa de Ayuda TI"
    SHORT_NAME = "Mesa de Ayuda"
    LOGO_ALT = "J&G Mesa de Ayuda TI"
    THEME_COLOR = "#010626"

    PALETTE = {
        "noche": "#010626",
        "marino": "#162759",
        "azul": "#3258A6",
        "celeste": "#79AEF2",
        "celeste-claro": "#91C5F2",
    }

    SUPPORT_COLORS = {
        "azul-ti": "#015AE5",
        "texto-cuerpo": "#3A4466",
        "texto-secundario": "#5B6478",
        "fondo-pagina": "#F5F8FD",
        "fondo-tinte": "#EAF2FD",
        "fondo-campo": "#FAFCFF",
        "superficie": "#FFFFFF",
        "borde": "#DCE5F2",
        "borde-campo": "#7A879E",
        "estado-exito": "#1E7A4C",
        "estado-alerta": "#8A5300",
        "estado-error": "#B3261E",
    }

    TYPOGRAPHY = {
        "family": "Poppins",
        "weights": [400, 500, 600, 700],
        "styles": {
            "titulo-portada": {"size": 48, "line_height": 56, "weight": 700},
            "titulo-seccion": {"size": 30, "line_height": 36, "weight": 700},
            "titulo-tarjeta": {"size": 16, "line_height": 22, "weight": 600},
            "cuerpo-destacado": {"size": 17, "line_height": 28, "weight": 400},
            "cuerpo": {"size": 14, "line_height": 21, "weight": 400},
            "etiqueta": {"size": 14, "line_height": 21, "weight": 600},
            "etiqueta-pequena": {"size": 12, "line_height": 18, "weight": 600},
        },
    }

    RADII = {"campo": 10, "boton": 12, "tarjeta": 14, "bloque-destacado": 22, "pildora": 999}

    ASSETS = {
        "logo_horizontal": "brand/logo-horizontal.png",
        "logo_horizontal_high_resolution": "brand/logo-horizontal-alta-resolucion.jpg",
        "isotype": "brand/isotipo-jg-1024.png",
        "favicon": "brand/favicon.ico",
        "favicon_16": "brand/favicon-16.png",
        "favicon_32": "brand/favicon-32.png",
        "favicon_48": "brand/favicon-48.png",
        "apple_touch_icon": "brand/apple-touch-icon.png",
        "icon_192": "brand/icon-192.png",
        "icon_256": "brand/icon-256.png",
        "icon_512": "brand/icon-512.png",
        "manifest": "brand/site.webmanifest",
        "stylesheet": "brand/brand.css",
    }

    def __init__(self, request=None):
        self.request = request

    def asset_url(self, key):
        """Devuelve la dirección pública de un recurso de marca."""
        url = static(self.ASSETS[key])
        return self.request.build_absolute_uri(url) if self.request else url

    def assets(self):
        """Devuelve las direcciones públicas de todos los recursos de marca."""
        return {key: self.asset_url(key) for key in self.ASSETS}

    def to_dict(self):
        """Representa la marca completa para la respuesta de la API."""
        return {
            "name": self.NAME,
            "short_name": self.SHORT_NAME,
            "logo_alt": self.LOGO_ALT,
            "theme_color": self.THEME_COLOR,
            "palette": self.PALETTE,
            "support_colors": self.SUPPORT_COLORS,
            "typography": self.TYPOGRAPHY,
            "radii": self.RADII,
            "assets": self.assets(),
        }
