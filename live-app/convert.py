"""Format conversion for the VectorForge live app.

The model emits SVG (plain text). Everything else is derived from it here,
server-side, with no rasterisation:
    svg  -> returned as-is
    pdf  -> cairosvg (true vector PDF)
    eps  -> cairosvg PostScript (has a valid %%BoundingBox; EPS-compatible)
    png  -> cairosvg raster (proof/preview only)
    dxf  -> geometry sampled to polylines on named layers (needs svgelements)
"""

MIME = {
    "svg": "image/svg+xml",
    "pdf": "application/pdf",
    "eps": "application/postscript",
    "png": "image/png",
    "dxf": "application/dxf",
}

SUPPORTED = ["svg", "pdf", "eps", "dxf"]


class ConvertError(Exception):
    pass


def _require_cairo():
    try:
        import cairosvg  # noqa
        return cairosvg
    except Exception as exc:  # pragma: no cover
        raise ConvertError(
            "PDF/EPS output needs cairosvg. Install it with: pip install cairosvg"
        ) from exc


def to_pdf(svg_bytes, out_path):
    _require_cairo().svg2pdf(bytestring=svg_bytes, write_to=out_path)


def to_eps(svg_bytes, out_path):
    # cairosvg's PostScript output carries %%BoundingBox, so it is valid EPS.
    _require_cairo().svg2ps(bytestring=svg_bytes, write_to=out_path)


def to_png(svg_bytes, out_path):
    _require_cairo().svg2png(bytestring=svg_bytes, write_to=out_path, output_width=1200)


def to_dxf(svg_bytes, out_path):
    """Best-effort SVG -> DXF. Samples path geometry to polylines."""
    try:
        import io
        import ezdxf
        import svgelements as se
    except Exception as exc:
        raise ConvertError(
            "DXF output needs ezdxf and svgelements. Install with: "
            "pip install ezdxf svgelements"
        ) from exc

    doc = ezdxf.new("R2010")
    doc.layers.add("VECTORFORGE", color=5)
    msp = doc.modelspace()

    svg = se.SVG.parse(io.StringIO(svg_bytes.decode("utf-8")))
    height = svg.height if svg.height else 1000

    def emit(points):
        if len(points) < 2:
            return
        pts = [(float(x), float(height) - float(y)) for (x, y) in points]
        msp.add_lwpolyline(pts, dxfattribs={"layer": "VECTORFORGE"})

    count = 0
    for el in svg.elements():
        try:
            if isinstance(el, se.Path):
                pts = []
                for seg in el:
                    for i in range(13):
                        pt = seg.point(i / 12.0)
                        pts.append((pt.x, pt.y))
                emit(pts)
                count += 1
            elif isinstance(el, (se.Line, se.Polyline)):
                pts = [(p.x, p.y) for p in el.points] if hasattr(el, "points") else []
                emit(pts)
                count += 1
            elif isinstance(el, (se.Rect, se.Circle, se.Ellipse)):
                pts = []
                path = se.Path(el)
                for seg in path:
                    for i in range(13):
                        pt = seg.point(i / 12.0)
                        pts.append((pt.x, pt.y))
                emit(pts)
                count += 1
        except Exception:
            continue

    if count == 0:
        raise ConvertError("No convertible vector geometry found for DXF export.")

    doc.saveas(out_path)


CONVERTERS = {
    "svg": lambda b, p: open(p, "wb").write(b),
    "pdf": to_pdf,
    "eps": to_eps,
    "png": to_png,
    "dxf": to_dxf,
}


def convert(svg_bytes, fmt, out_path):
    """Convert svg bytes into `fmt`, writing to out_path."""
    fn = CONVERTERS.get(fmt)
    if fn is None:
        raise ConvertError("Unsupported format: " + str(fmt))
    fn(svg_bytes, out_path)
    return out_path
