"""Generate the printable V6 workshop drawing without altering the V5 source.

Install ReportLab before running: python -m pip install -r requirements-pdf.txt
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if (ROOT / '.pdf_packages').exists():
    sys.path.insert(0, str(ROOT / '.pdf_packages'))

from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

OUTPUT = ROOT / 'assets' / 'Gabinete_cocina_V6_plano_profesional.pdf'
IMAGE = ROOT / 'assets' / 'Gabinete_V5_vista_3D_explosionada.png'
W, H = landscape(A3)

FONT_DIR = Path('C:/Windows/Fonts')
pdfmetrics.registerFont(TTFont('Arial', str(FONT_DIR / 'arial.ttf')))
pdfmetrics.registerFont(TTFont('Arial-Bold', str(FONT_DIR / 'arialbd.ttf')))

NAVY = colors.HexColor('#172a30')
INK = colors.HexColor('#25373b')
TEAL = colors.HexColor('#126d79')
LIME = colors.HexColor('#c6e77f')
PALE = colors.HexColor('#e9f1ef')
LINE = colors.HexColor('#b8c9c7')
MUTED = colors.HexColor('#5c7173')
WOOD = colors.HexColor('#d6b58a')
PLY = colors.HexColor('#d8e6e6')
STEEL = colors.HexColor('#bac8cb')
WHITE = colors.white

SHEET_18 = [('T18-3',5,5,740,600),('T18-4',5,608,740,600),
            ('T18-1',748,5,1300,420),('T18-2',748,428,1300,420)]
SHEET_15 = [('T15-3*',5,5,665,530),('T15-4*',673,5,665,530),
            ('T15-1',1341,5,780,420),('T15-2',1341,428,780,420)]
SHEET_9 = [('T9-1',5,5,1300,780)]


def validate_cut_plans():
    expected = {'T18-1','T18-2','T18-3','T18-4','T15-1','T15-2',
                'T15-3*','T15-4*','T9-1'}
    found = set()
    for sheet in (SHEET_18, SHEET_15, SHEET_9):
        for piece in sheet:
            pid, x, y, width, height = piece
            assert pid not in found, f'Pieza repetida: {pid}'
            found.add(pid)
            assert x >= 5 and y >= 5 and x + width <= 2435 and y + height <= 1215, pid
            for other in sheet:
                if other is piece:
                    continue
                _, ox, oy, ow, oh = other
                separated = (x + width + 3 <= ox or ox + ow + 3 <= x or
                             y + height + 3 <= oy or oy + oh + 3 <= y)
                assert separated, f'Piezas sin holgura de sierra: {pid}, {other[0]}'
    assert found == expected, f'Diferencia en lista de corte: {found ^ expected}'
    assert 4 * 780 + 6 * 1300 + 2 * 1300 + 7 * 420 == 16460
    assert 1300 + 3 + 420 + 3 + 420 <= 2440


def txt(c, x, y, value, size=10, color=INK, bold=False):
    c.setFont('Arial-Bold' if bold else 'Arial', size)
    c.setFillColor(color)
    c.drawString(x, y, str(value))


def para(c, x, y, value, width, size=10, leading=15, color=INK, bold=False):
    font = 'Arial-Bold' if bold else 'Arial'
    for line in simpleSplit(value, font, size, width):
        txt(c, x, y, line, size, color, bold)
        y -= leading
    return y


def rule(c, x1, y, x2, color=LINE, thickness=.7):
    c.setStrokeColor(color)
    c.setLineWidth(thickness)
    c.line(x1, y, x2, y)


def panel(c, x, y, width, height, fill=WHITE, stroke=LINE, radius=7):
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.setLineWidth(.8)
    c.roundRect(x, y, width, height, radius, fill=1, stroke=1)


def header(c, code, title, subtitle, page):
    c.bookmarkPage(code)
    c.addOutlineEntry(f'{code} {title}', code, level=0)
    c.setFillColor(NAVY)
    c.rect(0, H - 80, W, 80, fill=1, stroke=0)
    txt(c, 48, H - 39, 'GABINETE DE COCINA  /  V6.0', 19, WHITE, True)
    txt(c, 48, H - 60, subtitle, 10, colors.HexColor('#b9d4d0'))
    txt(c, 48, H - 113, f'{code}  {title}', 16, TEAL, True)
    rule(c, 48, 43, W - 48)
    txt(c, 48, 27, 'Todas las cotas en mm. Las cotas escritas prevalecen sobre la escala de impresión.', 8, MUTED)
    txt(c, W - 115, 27, f'A3  |  {page}/8', 8, MUTED, True)


def number(c, x, y, label, radius=17):
    c.setFillColor(LIME)
    c.setStrokeColor(WHITE)
    c.setLineWidth(2)
    c.circle(x, y, radius, fill=1, stroke=1)
    c.setFont('Arial-Bold', 11)
    c.setFillColor(NAVY)
    c.drawCentredString(x, y - 4, label)


def label(c, x, y, heading, body, width):
    txt(c, x, y, heading, 11, TEAL, True)
    return para(c, x, y - 19, body, width, 9, 13) - 12


def dimension(c, x1, y1, x2, y2, value, offset=20, vertical=False):
    c.setStrokeColor(MUTED)
    c.setLineWidth(.7)
    if vertical:
        x = x1 + offset
        c.line(x, y1, x, y2)
        for y in (y1, y2):
            c.line(x - 5, y - 5, x + 5, y + 5)
        c.saveState()
        c.translate(x + 10, (y1 + y2) / 2)
        c.rotate(90)
        txt(c, 0, 0, value, 9, MUTED, True)
        c.restoreState()
    else:
        y = y1 + offset
        c.line(x1, y, x2, y)
        for x in (x1, x2):
            c.line(x - 5, y - 5, x + 5, y + 5)
        c.setFont('Arial-Bold', 9)
        c.setFillColor(MUTED)
        c.drawCentredString((x1 + x2) / 2, y + 8, value)


def draw_table(c, x, top, widths, headers, rows, row_h=31, font=9):
    total = sum(widths)
    c.setFillColor(NAVY)
    c.rect(x, top - 34, total, 34, fill=1, stroke=0)
    xx = x
    for w, heading in zip(widths, headers):
        txt(c, xx + 9, top - 22, heading, 9, WHITE, True)
        xx += w
    y = top - 34
    for i, row in enumerate(rows):
        c.setFillColor(WHITE if i % 2 else PALE)
        c.rect(x, y - row_h, total, row_h, fill=1, stroke=0)
        xx = x
        for w, value in zip(widths, row):
            txt(c, xx + 9, y - row_h + 10, value, font)
            xx += w
        rule(c, x, y - row_h, x + total)
        y -= row_h
    return y


def draw_sheet(c, x, y, width, title, thickness, pieces):
    txt(c, x, y + width / 2 + 33, title, 12, TEAL, True)
    scale = width / 2440
    height = 1220 * scale
    c.setFillColor(WHITE)
    c.setStrokeColor(NAVY)
    c.setLineWidth(1.4)
    c.rect(x, y, width, height, fill=1, stroke=1)
    for pid, px, py, pw, ph in pieces:
        sx, sy = x + px * scale, y + py * scale
        sw, sh = pw * scale, ph * scale
        c.setFillColor(PLY)
        c.setStrokeColor(TEAL)
        c.setLineWidth(.8)
        c.rect(sx, sy, sw, sh, fill=1, stroke=1)
        c.setFont('Arial-Bold', 8)
        c.setFillColor(INK)
        c.drawCentredString(sx + sw / 2, sy + sh / 2 + 2, pid)
        c.setFont('Arial', 7)
        c.drawCentredString(sx + sw / 2, sy + sh / 2 - 10, f'{pw} x {ph}')
        arrow_y = sy + sh * .22
        ax1, ax2 = sx + sw * .28, sx + sw * .72
        c.setStrokeColor(TEAL)
        c.setLineWidth(.7)
        c.line(ax1, arrow_y, ax2, arrow_y)
        c.line(ax2, arrow_y, ax2 - 5, arrow_y + 3)
        c.line(ax2, arrow_y, ax2 - 5, arrow_y - 3)
        c.setFont('Arial', 6)
        c.drawCentredString(sx + sw / 2, arrow_y + 5, 'VETA')
    txt(c, x, y - 20, f'Triplay {thickness} mm  |  hoja 2440 x 1220  |  dibujo proporcional', 8, MUTED)
    return height


def cover(c):
    header(c, 'V6', 'RESUMEN DEL PROYECTO', 'Plano constructivo, despiece y guía de fabricación', 1)
    panel(c, 48, 152, 360, 535, NAVY, NAVY)
    txt(c, 76, 641, 'DISEÑO DE TALLER', 12, LIME, True)
    para(c, 76, 586, 'Un gabinete de cocina, pieza por pieza.', 300, 30, 40, WHITE, True)
    rule(c, 76, 482, 376, colors.HexColor('#536b69'))
    for y, big, small in [(438, '1480', 'ANCHO NOMINAL'), (366, '850', 'ALTURA NOMINAL'), (294, '600', 'FONDO NOMINAL')]:
        txt(c, 76, y, big, 28, WHITE, True)
        txt(c, 206, y + 9, f'{small}  /  MM', 9, colors.HexColor('#b9d4d0'), True)
    para(c, 76, 218, 'Pino macizo + triplay + acero inoxidable AISI 304. Acabado negro ébano con veta visible.', 295, 11, 17, WHITE)
    c.drawImage(ImageReader(str(IMAGE)), 432, 214, width=710, height=473, mask='auto')
    panel(c, 432, 152, 710, 52, PALE)
    txt(c, 451, 176, 'VISTA EXPLOSIONADA DE REFERENCIA', 10, TEAL, True)
    txt(c, 768, 176, 'Imagen ilustrativa; fabricar según cotas y herrajes verificados.', 9, INK)
    c.showPage()


def isometric(c):
    header(c, 'A-01', 'ISOMÉTRICA Y DESCRIPCIÓN', 'Globos correlacionados con el explorador 3D del sitio', 2)
    panel(c, 48, 113, 734, 591, WHITE)
    c.drawImage(ImageReader(str(IMAGE)), 62, 145, width=706, height=471, mask='auto')
    # The image is an exploded illustration. Callouts identify component families.
    for x, y, n in [(360, 566, '01'), (305, 422, '02'), (355, 347, '03'),
                     (91, 329, '04'), (649, 239, '05'), (453, 510, '06'), (207, 183, '07')]:
        number(c, x, y, n)
    txt(c, 65, 130, 'GLOBOS DE IDENTIFICACIÓN  |  la vista es ilustrativa; las medidas están en A-02 a A-05.', 8, MUTED)
    panel(c, 800, 113, 342, 591, PALE)
    y = 668
    entries = [
        ('01', 'Cubierta inoxidable', 'AISI 304 de 1.2 mm sobre dos bases de triplay de 18 mm. Salpicadero de 50 mm.'),
        ('02', 'Bastidor de pino', 'Patas 70 x 70 y largueros, refuerzos y travesaños 70 x 40 mm.'),
        ('03', 'Dos repisas', 'Triplay de 18 mm; piezas de 1300 x 420 mm.'),
        ('04', 'Paneles laterales', 'Triplay de 15 mm; piezas de 780 x 420 mm.'),
        ('05', 'Puertas correderas', 'Dos blancos de 665 x 530 mm; tamaño final según riel y vano real.'),
        ('06', 'Rieles dobles', 'Perfiles superior e inferior de 1300 mm, con guías y topes.'),
        ('07', 'Niveladores', 'Cuatro unidades regulables de 40 mm nominales.'),
    ]
    for n, name, desc in entries:
        number(c, 829, y - 8, n, 14)
        txt(c, 855, y, name, 10, TEAL, True)
        y = para(c, 855, y - 17, desc, 259, 8, 11) - 18
    c.showPage()


def geometry(c):
    header(c, 'A-02', 'GEOMETRÍA GENERAL', 'Alzado, planta y lateral; cotas nominales', 3)
    # Front elevation, width 1480 represented at 0.4 scale.
    fx, fy, fw, fh = 76, 255, 592, 340
    c.setStrokeColor(NAVY); c.setLineWidth(1.5)
    c.rect(fx, fy, fw, fh, fill=0, stroke=1)
    c.setFillColor(WOOD)
    for x in (fx + 6, fx + fw - 34):
        c.rect(x, fy + 16, 28, fh - 38, fill=1, stroke=0)
    for y in (fy + 65, fy + 180, fy + 290):
        c.rect(fx + 34, y, fw - 68, 24, fill=1, stroke=0)
    c.setFillColor(STEEL); c.rect(fx, fy + fh - 16, fw, 16, fill=1, stroke=0)
    dimension(c, fx, fy + fh, fx + fw, fy + fh, '1480', 31)
    dimension(c, fx, fy, fx, fy + fh, '850', -24, True)
    txt(c, fx, fy - 31, 'ALZADO FRONTAL  |  esquema sin puertas', 10, TEAL, True)
    txt(c, fx + 65, fy + 246, 'Vano horizontal libre 1300', 9, MUTED)
    # Plan and side at right.
    px, py, pw, ph = 754, 430, 355, 145
    c.setStrokeColor(NAVY); c.rect(px, py, pw, ph, fill=0, stroke=1)
    c.setFillColor(PALE); c.rect(px + 5, py + 5, pw - 10, ph - 10, fill=1, stroke=0)
    for x in (px + 9, px + pw - 27):
        for y in (py + 9, py + ph - 27):
            c.setFillColor(WOOD); c.rect(x, y, 18, 18, fill=1, stroke=0)
    dimension(c, px, py + ph, px + pw, py + ph, '1480', 25)
    dimension(c, px + pw, py, px + pw, py + ph, '600', 20, True)
    txt(c, px, py - 28, 'PLANTA  |  estructura 1440 x 560 bajo cubierta', 9, TEAL, True)
    sx, sy, sw, sh = 777, 211, 218, 162
    c.setStrokeColor(NAVY); c.rect(sx, sy, sw, sh, fill=0, stroke=1)
    c.setFillColor(WOOD)
    for x in (sx + 8, sx + sw - 31): c.rect(x, sy + 12, 23, sh - 25, fill=1, stroke=0)
    for y in (sy + 39, sy + 95): c.rect(sx + 31, y, sw - 62, 17, fill=1, stroke=0)
    dimension(c, sx, sy, sx + sw, sy, '600', -30)
    txt(c, sx, sy - 50, 'LATERAL  |  panel entre postes 780 x 420', 9, TEAL, True)
    panel(c, 76, 104, 592, 90, PALE)
    txt(c, 95, 167, 'CADENA VERTICAL Y REFERENCIAS', 10, TEAL, True)
    para(c, 95, 148, 'Nivelador 40 + pata 780 + cubierta 30 = 850. El salpicadero posterior de 50 eleva la cota local a 900. Frente al usuario; respaldo hacia el muro.', 550, 9, 14)
    c.showPage()


def bill(c):
    header(c, 'A-03', 'LISTA DE PIEZAS', 'La misma nomenclatura se usa en los nidos de corte', 4)
    rows = [
        ('M1','Pata de pino','70 x 70','4','780','Pino macizo'),
        ('M2','Larguero','70 x 40','6','1300','Pino macizo'),
        ('M3','Refuerzo de repisa','70 x 40','2','1300','Pino macizo'),
        ('M4','Travesaño','70 x 40','7','420','Pino macizo'),
        ('T18-1','Repisa inferior','18','1','1300 x 420','Triplay'),
        ('T18-2','Repisa intermedia','18','1','1300 x 420','Triplay'),
        ('T18-3/4','Base de cubierta','18','2','740 x 600','Triplay'),
        ('T15-1/2','Panel lateral','15','2','780 x 420','Triplay'),
        ('T15-3/4','Puerta, blanco orientativo','15','2','665 x 530*','Triplay'),
        ('T9-1','Respaldo','9','1','1300 x 780','Triplay'),
        ('A1','Cubierta AISI 304','1.2','1','1480 x 600','Acero inoxidable'),
        ('A2','Salpicadero AISI 304','1.2','1','1480 x 50','Acero inoxidable'),
        ('H1','Nivelador regulable','-','4','40 nominal','Herraje'),
    ]
    y = draw_table(c, 48, 696, [95,330,110,90,170,295],
                   ['ID','PIEZA','SECCIÓN / ESP.','CANT.','CORTE MM','MATERIAL'], rows, 34, 9)
    panel(c, 48, 107, 1094, 101, PALE)
    txt(c, 66, 181, '* CORTE CONDICIONADO DE PUERTAS', 10, TEAL, True)
    para(c, 66, 161, 'El vano vertical entre repisa y travesaño es 542 mm. Los blancos de 665 x 530 mm son orientativos. Instalar perfiles, medir el vano en ambos extremos y calcular altura y holguras según el kit real antes de cortar.', 1055, 9, 14)
    txt(c, 66, 126, 'Compra base: 1 hoja de cada espesor de triplay (18, 15 y 9 mm); 2 polines de 70 x 70 x 2440; 8 barras de 70 x 40 x 2440.', 9, INK)
    c.showPage()


def plywood(c):
    header(c, 'A-04', 'NIDOS DE CORTE  /  18 Y 15 MM', 'Cotas de piezas y espacios para margen y sierra', 5)
    draw_sheet(c, 48, 371, 522, 'T-01  /  TRIPLAY 18 MM', 18, SHEET_18)
    draw_sheet(c, 620, 371, 522, 'T-02  /  TRIPLAY 15 MM', 15, SHEET_15)
    panel(c, 48, 132, 1094, 194, PALE)
    txt(c, 67, 298, 'REGLAS DE CORTE', 12, TEAL, True)
    y = 273
    for line in [
        'Margen nominal: 5 mm desde el borde de la hoja. Separación nominal entre piezas: 3 mm, equivalente al ancho de sierra supuesto.',
        'Confirmar escuadra, veta, espesor real y ancho efectivo de corte de la máquina antes de trazar sobre el tablero.',
        'Las piezas T15-3 y T15-4 son blancos orientativos. Su corte final se libera únicamente después de instalar y medir el riel.',
        'Rendimiento por área de pieza: 18 mm = 66.5 %; 15 mm = 45.7 %. No representa rendimiento neto por kerf.'
    ]:
        y = para(c, 67, y, '• ' + line, 1050, 10, 17) - 10
    c.showPage()


def wood(c):
    header(c, 'A-05', 'CORTE  /  9 MM Y PINO MACIZO', 'Piezas de respaldo y barras de estructura', 6)
    draw_sheet(c, 48, 390, 510, 'T-03  /  TRIPLAY 9 MM', 9, SHEET_9)
    panel(c, 48, 172, 510, 170, PALE)
    txt(c, 68, 313, 'RESPALDO Y APROVECHAMIENTO', 11, TEAL, True)
    para(c, 68, 290, 'T9-1: 1300 x 780 mm, una pieza. Área utilizada: 1.0140 m² de 2.9768 m² de tablero; rendimiento nominal 34.1 %.', 466, 9, 15)
    para(c, 68, 237, 'La suma de las tres hojas usa 4.3541 m² de 8.9304 m² disponibles: 48.8 % por área de piezas. Reservar los sobrantes identificados para pruebas de acabado y ajustes.', 466, 9, 15)
    panel(c, 592, 172, 550, 511, WHITE)
    txt(c, 612, 650, 'PINOS 70 x 70  /  2 POLINES DE 2440', 11, TEAL, True)
    for i, y in enumerate((603, 570), 1):
        c.setFillColor(PALE); c.rect(612, y, 500, 22, fill=1, stroke=0)
        for px, pw in ((0,780),(783,780)):
            c.setFillColor(WOOD); c.rect(612 + px/2440*500, y, pw/2440*500, 22, fill=1, stroke=0)
        txt(c, 619, y + 7, f'P{i}: M1 780 + M1 780 + sobrante', 8, INK, True)
    txt(c, 612, 534, 'BARRAS 70 x 40  /  8 UNIDADES DE 2440', 11, TEAL, True)
    for i in range(8):
        y = 501 - i * 34
        c.setFillColor(PALE); c.rect(612, y, 500, 23, fill=1, stroke=0)
        c.setFillColor(WOOD); c.rect(612, y, 1300/2440*500, 23, fill=1, stroke=0)
        desc = f'B{i+1}: {"M2" if i<6 else "M3"} 1300'
        if i < 4:
            count = 2 if i < 3 else 1
            desc += f' + {count} M4 de 420'
            for j in range(count):
                px = 1303 + j * 423
                c.setFillColor(colors.HexColor('#b6d9d6'))
                c.rect(612 + px/2440*500, y, 420/2440*500, 23, fill=1, stroke=0)
        txt(c, 619, y + 7, desc, 8, INK, True)
    para(c, 612, 206, 'Cotas nominales: se muestra una secuencia posible con kerf de 3 mm. Verificar longitud comercial y secciones reales después del cepillado.', 500, 8, 12)
    c.showPage()


def details(c):
    header(c, 'A-06', 'DETALLES Y MONTAJE', 'Interfaces críticas y orden recomendado', 7)
    blocks = [
        (48, 470, 'D1  CUBIERTA', 'Acero AISI 304 de 1.2 mm sobre base rígida de triplay de 18 mm y calzas. La junta x=740 queda sobre apoyo central. Confirmar plegado de 30 mm y salpicadero de 50 mm con taller de lámina.'),
        (605, 470, 'D2  RIELES Y PUERTAS', 'Vano horizontal nominal 1300 mm; dos hojas de 665 mm producen 30 mm de solape nominal. El vano vertical es 542 mm; instalar perfiles antes de determinar el alto definitivo de puertas.'),
        (48, 275, 'D3  UNIÓN DE PINO', 'Pata de 70 x 70 y largueros de 70 x 40 mm. Predrillar, controlar escuadra mediante diagonales y añadir escuadras interiores según herraje y cargas reales.'),
        (605, 275, 'D4  ANCLAJE Y CARGAS', 'Nivelar primero con las cuatro patas ajustables y después fijar a muro con escuadras y anclajes apropiados para el sustrato. El respaldo de 9 mm no es un elemento portante.'),
    ]
    for x, y, name, body in blocks:
        panel(c, x, y, 537, 173, PALE)
        txt(c, x + 19, y + 140, name, 12, TEAL, True)
        para(c, x + 19, y + 115, body, 495, 10, 16)
    # Simple vector details keep the important interfaces visible at print size.
    c.setFillColor(WOOD); c.rect(85, 497, 378, 18, fill=1, stroke=0)
    c.setFillColor(STEEL); c.rect(85, 516, 378, 5, fill=1, stroke=0)
    c.rect(85, 521, 4, 27, fill=1, stroke=0)
    txt(c, 476, 516, '30', 9, MUTED, True)
    c.setFillColor(STEEL)
    c.rect(647, 515, 448, 5, fill=1, stroke=0)
    c.rect(647, 489, 448, 5, fill=1, stroke=0)
    c.setFillColor(WOOD)
    c.rect(680, 494, 220, 21, fill=1, stroke=0)
    c.setFillColor(colors.HexColor('#b6d9d6'))
    c.rect(875, 494, 190, 21, fill=1, stroke=0)
    txt(c, 912, 479, '30 mm solape nominal', 8, MUTED)
    c.setFillColor(WOOD)
    c.rect(87, 299, 35, 68, fill=1, stroke=0)
    c.rect(122, 321, 275, 24, fill=1, stroke=0)
    c.setFillColor(NAVY)
    c.circle(145, 332, 3, fill=1, stroke=0)
    c.circle(163, 332, 3, fill=1, stroke=0)
    c.setFillColor(WOOD)
    c.rect(648, 303, 31, 58, fill=1, stroke=0)
    c.setFillColor(NAVY)
    c.rect(650, 297, 27, 6, fill=1, stroke=0)
    c.setStrokeColor(TEAL); c.setLineWidth(2)
    c.line(702, 313, 1085, 313)
    txt(c, 708, 325, 'Nivelar antes de fijar al muro', 8, MUTED)
    txt(c, 48, 245, 'SECUENCIA DE TALLER', 12, TEAL, True)
    steps = [
        '01 Replantear y medir el espacio', '02 Cortar y escuadrar madera',
        '03 Armar laterales y bastidor', '04 Colocar refuerzos y repisas',
        '05 Instalar paneles y respaldo', '06 Fijar base y cubierta',
        '07 Montar rieles y medir vano', '08 Cortar puertas, nivelar y anclar'
    ]
    for i, step in enumerate(steps):
        col, row = i % 4, i // 4
        txt(c, 48 + col * 277, 218 - row * 31, step, 9, INK)
    c.showPage()


def finish(c):
    header(c, 'A-07', 'ACABADO Y LIBERACIÓN', 'Condiciones de fabricación y revisión final', 8)
    panel(c, 48, 302, 530, 388, PALE)
    txt(c, 68, 657, 'NEGRO ÉBANO CON VETA VISIBLE', 12, TEAL, True)
    lines = [
        '1. Lijar pino y triplay con grano 120 y después 180.',
        '2. Retirar polvo y probar tinte y barniz en recortes del lote.',
        '3. Aplicar tinte negro ébano; mantener visible la veta.',
        '4. Sellar ambas caras, cantos y perforaciones.',
        '5. Aplicar 2 a 3 manos de poliuretano satinado compatible.',
        '6. Respetar los tiempos de secado y curado del fabricante.'
    ]
    y = 620
    for line in lines:
        y = para(c, 68, y, line, 485, 10, 16) - 20
    panel(c, 602, 302, 540, 388, WHITE)
    txt(c, 622, 657, 'SEGURIDAD Y CONTROL', 12, TEAL, True)
    y = 620
    for heading, body in [
        ('Corte y polvo', 'Protección ocular, auditiva y respiratoria; extracción de polvo y piezas sujetas.'),
        ('Tinte y barniz', 'Ventilar, evitar ignición y gestionar trapos y residuos según ficha de producto.'),
        ('Acero inoxidable', 'Desbarbar y plegar cantos; usar guantes resistentes al corte.'),
        ('Servicio en cocina', 'Sellar junta a muro, evitar agua estancada y revisar niveladores y anclaje.')
    ]:
        txt(c, 622, y, heading, 10, TEAL, True)
        y = para(c, 622, y - 19, body, 494, 9, 15) - 22
    panel(c, 48, 116, 1094, 154, PALE)
    txt(c, 68, 241, 'LIBERAR A CORTE FINAL SOLO DESPUÉS DE VERIFICAR', 12, TEAL, True)
    checks = [
        'Espacio disponible y verticalidad del muro', 'Secciones reales de pino y espesor de tableros',
        'Ancho de sierra, escuadra y orientación de veta', 'Kit de riel y vano real antes de cortar puertas',
        'Plegado y unión de acero con fabricante', 'Cargas previstas y anclaje apropiado para el muro'
    ]
    for i, item in enumerate(checks):
        col, row = i % 2, i // 2
        txt(c, 69 + col * 535, 213 - row * 26, '[  ]  ' + item, 9, INK)
    para(c, 48, 91, 'Este plano no certifica capacidad de carga ni incluye electricidad, gas o plomería. Validar con especialista cuando haya instalaciones o cargas elevadas.', 1080, 8, 12, MUTED)
    c.showPage()


def main():
    validate_cut_plans()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUTPUT), pagesize=(W, H), pageCompression=1)
    c.setTitle('Gabinete de cocina V6 - plano profesional de fabricación')
    c.setAuthor('Gabinete V5 / revisión V6')
    for draw in (cover, isometric, geometry, bill, plywood, wood, details, finish):
        draw(c)
    c.save()
    print(OUTPUT)


if __name__ == '__main__':
    main()
