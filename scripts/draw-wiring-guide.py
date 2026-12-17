"""Draw deterministic teaching diagrams; these are not physical pin layouts."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / 'docs' / 'images'
OUT.mkdir(parents=True, exist_ok=True)
BG, INK, MUTED = '#F5F7FA', '#172B42', '#52647A'
ORANGE, BLUE, RED, GREEN = '#B85A00', '#1766BE', '#C53643', '#167755'


def font(size, bold=False):
    name = 'Arial Bold.ttf' if bold else 'Arial.ttf'
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/' + name, size)


def text(d, xy, value, size=30, color=INK, bold=False):
    d.text(xy, value, font=font(size, bold), fill=color)


def box(d, xy, fill='white', outline='#DDE4ED', width=2):
    d.rounded_rectangle(xy, radius=24, fill=fill, outline=outline, width=width)


def wire(d, points, color, arrow=None):
    d.line(points, fill=color, width=9, joint='curve')
    if arrow:
        x, y = points[-1] if arrow == 'right' else points[0]
        direction = -1 if arrow == 'right' else 1
        d.polygon([(x, y), (x + direction * 24, y - 15),
                   (x + direction * 24, y + 15)], fill=color)


def node(d, x, y, color=INK):
    d.ellipse((x-10, y-10, x+10, y+10), fill=color)


def glossary():
    im = Image.new('RGB', (1800, 1120), BG)
    d = ImageDraw.Draw(im)
    text(d, (70, 48), '1. Read the names beside the metal pins', 48, bold=True)
    text(d, (70, 120), 'A pin is a metal leg or contact. A jumper wire joins one pin to another.', 31)
    rows = [
        ('TX', 'SEND DATA', 'The pin that sends information out.', ORANGE),
        ('RX', 'RECEIVE DATA', 'The pin that accepts incoming information.', BLUE),
        ('GND', 'GROUND', 'The shared electrical reference and power return.', INK),
        ('5V', 'POWER INPUT ON ESP32-CAM', 'Connect only to a confirmed regulated 5-volt supply.', RED),
        ('IO0', 'ESP32 BOOT SELECTOR', 'Letter I, letter O, digit 0; also called GPIO0.', GREEN),
    ]
    for i, (label, title, meaning, color) in enumerate(rows):
        y = 195 + i * 145
        box(d, (70, y, 1730, y+123))
        box(d, (95, y+20, 265, y+102), fill=color, outline=color)
        text(d, (120, y+32), label, 43, 'white', True)
        text(d, (300, y+20), title, 30, color, True)
        text(d, (300, y+67), meaning, 29)
    text(d, (70, 955), 'Memory aid: SEND (TX) goes to RECEIVE (RX).', 37, bold=True)
    text(d, (70, 1015), 'UART is the name of this serial data connection. Its data pins use 3.3 V.', 30)
    im.save(OUT / 'pin-names.png')


def connections():
    im = Image.new('RGB', (1800, 1480), BG)
    d = ImageDraw.Draw(im)
    text(d, (70, 45), '2. Planned connections — reference only', 48, bold=True)
    box(d, (70, 125, 1730, 220), fill='#FFF0D7', outline='#F0D49E')
    text(d, (95, 145), 'WAIT: confirm your board labels + power supply before connecting.', 32, '#7C4900', True)
    text(d, (70, 250), 'Pins below are grouped by purpose. This is NOT their physical order.', 31, bold=True)
    box(d, (80, 320, 590, 900), fill='#E2F1E9', outline='#B9DACB')
    box(d, (1130, 320, 1720, 900), fill='#E7EBF1', outline='#BCC8D7')
    text(d, (115, 345), 'ARDUINO NANO', 38, bold=True)
    text(d, (115, 395), 'USB cable stays connected to Mac', 24)
    text(d, (1170, 345), 'ESP32-CAM', 38, bold=True)
    text(d, (1170, 395), 'The small board with the camera', 25)

    text(d, (120, 460), 'TX  (core D0)', 34, ORANGE, True)
    text(d, (1170, 460), 'U0R  /  GPIO3  /  RX', 33, ORANGE, True)
    wire(d, [(590, 485), (1130, 485)], ORANGE, 'right')
    text(d, (665, 435), 'Nano sends to ESP32', 27, ORANGE)

    text(d, (120, 590), 'RX  (core D1)', 34, BLUE, True)
    text(d, (1170, 590), 'U0T  /  GPIO1  /  TX', 33, BLUE, True)
    wire(d, [(590, 615), (1130, 615)], BLUE, 'left')
    text(d, (665, 565), 'ESP32 sends to Nano', 27, BLUE)

    text(d, (120, 720), 'GND', 36, bold=True)
    text(d, (1170, 720), 'GND beside the 5V pin', 31, bold=True)
    wire(d, [(590, 745), (1130, 745)], INK)
    text(d, (665, 695), 'Common ground', 27)
    node(d, 850, 745)

    text(d, (1190, 820), 'IO0', 34, GREEN, True)
    text(d, (1490, 820), '5V', 34, RED, True)
    node(d, 1250, 900, GREEN)
    node(d, 1540, 900, RED)
    wire(d, [(1250, 900), (1250, 960), (850, 960)], GREEN)
    wire(d, [(850, 745), (850, 1190), (1130, 1190)], INK)
    node(d, 850, 960)
    text(d, (905, 978), 'Removable link for programming', 25, GREEN)

    box(d, (1130, 1040, 1720, 1280), fill='#FFF0F0', outline='#E8C3C7')
    text(d, (1165, 1072), 'EXTERNAL REGULATED 5 V', 30, RED, True)
    text(d, (1165, 1120), 'Existing supply: confirm rating + leads', 26)
    text(d, (1165, 1173), 'GND / negative', 29, bold=True)
    text(d, (1165, 1220), '1 A+ recommended; 2 A gives margin', 25)
    wire(d, [(1540, 1040), (1540, 900)], RED)
    text(d, (1570, 940), '+5 V', 30, RED, True)

    box(d, (80, 1040, 740, 1280))
    text(d, (110, 1070), 'Before this wiring:', 32, bold=True)
    text(d, (110, 1120), '1. Approve Nano bridge firmware.', 29)
    text(d, (110, 1165), '2. Test the Nano UART loopback.', 29)
    text(d, (110, 1210), '3. Assemble with both boards off.', 29)
    text(d, (70, 1325), 'Do not connect 5 V to TX, RX, or 3V3. Do not use a GND/R pin as ground.', 29, RED, True)
    text(d, (70, 1380), 'Use the ESP32 reset button with IO0 grounded for download mode; verify the button first.', 27)
    im.save(OUT / 'bridge-connections.png')


if __name__ == '__main__':
    glossary()
    connections()
