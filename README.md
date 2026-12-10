# Gabinete de cocina

Sitio estático con modelo 3D, globos de piezas y narración. La descarga principal es el plano A3 V6 en `assets/Gabinete_cocina_V6_plano_profesional.pdf`; el plano V5 se conserva como referencia.

Para regenerar el PDF después de editar `generate_v6_pdf.py`:

```powershell
python -m pip install -r requirements-pdf.txt
python .\generate_v6_pdf.py
```

Verifica las medidas reales, el kit de riel, el ancho de sierra, las cargas y el anclaje antes del corte final.
