"""
Luxury turtle clock: sweeping hands, Roman numerals, moon phase,
24-hour dial, weekday dial and date window.
Press T to change theme.
"""
import datetime
import math
import tkinter
import turtle

# face, inner face, metal, metal shade, ivory, second hand
THEMES = [
    ("#0d0f14", "#151922", "#d8b45a", "#7d6128", "#f4ead2", "#e0433f"),  # black & gold
    ("#08152e", "#0e2248", "#cfd8e6", "#66758f", "#ffffff", "#ff9f43"),  # sapphire
    ("#2a1519", "#3a1e24", "#e8b4a0", "#99604f", "#fff1ea", "#7fd6c2"),  # rose gold
]
theme = 0


def point(angle, r, cx=0, cy=0):
    """Clock coordinates: 0 degrees is 12 o'clock, clockwise."""
    a = math.radians(angle)
    return cx + r * math.sin(a), cy + r * math.cos(a)


def polygon(t, points, fill, outline=None, width=1):
    t.penup()
    t.goto(points[0])
    t.pensize(width)
    t.color(outline or fill, fill)
    if outline:
        t.pendown()
    t.begin_fill()
    for p in points[1:] + points[:1]:
        t.goto(p)
    t.end_fill()
    t.penup()


def circle(t, cx, cy, r, fill, outline=None, width=1):
    polygon(t, [point(i * 3, r, cx, cy) for i in range(120)], fill, outline, width)


def line(t, start, end, color, width):
    t.penup()
    t.goto(start)
    t.color(color)
    t.pensize(width)
    t.pendown()
    t.goto(end)
    t.penup()


def text(t, x, y, value, color, size, style="normal", font="Georgia"):
    t.penup()
    t.goto(x, y - size * 0.8)
    t.color(color)
    t.write(value, align="center", font=(font, size, style))


def draw_face(t):
    face, inner, metal, shade, ivory, _ = THEMES[theme]
    t.clear()
    screen.bgcolor("#050608")

    # Layered bezel
    for r, color in [(290, shade), (284, metal), (270, shade), (264, ivory),
                     (260, shade), (256, face)]:
        circle(t, 0, 0, r, color)
    for i in range(72):                       # fluted rim
        line(t, point(i * 5, 272), point(i * 5 + 2, 283), shade, 2)

    # Sunburst centre
    circle(t, 0, 0, 170, inner, shade, 2)
    for i in range(90):
        line(t, point(i * 4, 25), point(i * 4, 168), face, 1)

    # Minute track and hour markers
    for i in range(60):
        if i % 5:
            line(t, point(i * 6, 238), point(i * 6, 248), ivory, 1)
        else:
            a = i * 6
            polygon(t, [point(a, 225), point(a - 1.3, 238),
                        point(a, 251), point(a + 1.3, 238)], metal)

    numerals = ["XII", "I", "II", "III", "IV", "V",
                "VI", "VII", "VIII", "IX", "X", "XI"]
    for i, n in enumerate(numerals):
        x, y = point(i * 30, 200)
        text(t, x, y, n, ivory, 22 if i % 3 == 0 else 16, "bold")

    text(t, 0, 101, "chronometer", ivory, 10, "italic")

    # Left: 24-hour dial
    circle(t, -100, 0, 52, face, metal, 2)
    for i in range(24):
        line(t, point(i * 15, 45 if i % 6 else 41, -100), point(i * 15, 49, -100), metal, 1)
    for value, angle in [("24", 0), ("6", 90), ("12", 180), ("18", 270)]:
        x, y = point(angle, 31, -100)
        text(t, x, y, value, ivory, 8)

    # Right: weekday dial
    circle(t, 100, 0, 52, face, metal, 2)
    for i, day in enumerate("MTWTFSS"):
        x, y = point(i * 360 / 7, 39, 100)
        text(t, x, y, day, ivory, 9, "bold")

    # Date window
    polygon(t, [(-62, -130), (62, -130), (62, -158), (-62, -158)], ivory, metal, 3)


def draw_moon(t, now_utc):
    face, _, metal, _, ivory, _ = THEMES[theme]
    new_moon = datetime.datetime(2000, 1, 6, 18, 14, tzinfo=datetime.timezone.utc)
    phase = ((now_utc - new_moon).total_seconds() / 86400 / 29.530588) % 1
    r, cy = 27, -82
    circle(t, 0, cy, r + 5, face, metal, 2)
    circle(t, 0, cy, r, "#333844")
    k = math.cos(2 * math.pi * phase)
    ys = [-r + i * r / 15 for i in range(31)]
    width = [math.sqrt(max(r * r - y * y, 0)) for y in ys]
    side = 1 if phase < 0.5 else -1           # lit side: right, then left
    limb = [(side * w, cy + y) for y, w in zip(ys, width)]
    edge = [(side * k * w, cy + y) for y, w in zip(ys, width)]
    polygon(t, limb + edge[::-1], ivory)


def hand(t, angle, length, half_width, tail, cx=0, cy=0):
    """A faceted two-tone hand with a drop shadow."""
    metal, shade = THEMES[theme][2], THEMES[theme][3]
    tip = point(angle, length, cx, cy)
    back = point(angle + 180, tail, cx, cy)
    left = point(angle - 90, half_width, cx, cy)
    right = point(angle + 90, half_width, cx, cy)
    polygon(t, [(x + 4, y - 5) for x, y in (tip, right, back, left)], "#030405")
    polygon(t, [tip, left, back], metal)
    polygon(t, [tip, right, back], shade)


def tick():
    try:
        now = datetime.datetime.now()
        face, _, metal, _, ivory, red = THEMES[theme]
        second = now.second + now.microsecond / 1e6
        minute = now.minute + second / 60
        hour = now.hour + minute / 60

        moving.clear()
        draw_moon(moving, datetime.datetime.now(datetime.timezone.utc))
        text(moving, 0, -144, now.strftime("%d %b %Y").upper(), face, 12, "bold")
        text(moving, 0, 70, now.strftime("%H:%M:%S"), ivory, 15, "bold", "Courier")

        hand(moving, hour * 15, 40, 4, 8, -100)
        day = now.weekday() * 360 / 7
        hand(moving, day, 30, 4, 8, 100)
        circle(moving, -100, 0, 4, ivory)
        circle(moving, 100, 0, 4, ivory)

        hand(moving, hour * 30, 135, 10, 28)   # 30 degrees per hour
        hand(moving, minute * 6, 210, 8, 35)

        a = second * 6
        line(moving, point(a + 180, 55), point(a, 238), red, 2)
        circle(moving, *point(a + 180, 45), 9, red)
        circle(moving, 0, 0, 12, metal)
        circle(moving, 0, 0, 5, red)

        screen.update()
        screen.ontimer(tick, 50)
    except (turtle.Terminator, tkinter.TclError):
        pass                                   # window was closed


def next_theme():
    global theme
    theme = (theme + 1) % len(THEMES)
    draw_face(static)


screen = turtle.Screen()
screen.setup(680, 680)
screen.title("Luxury Clock - press T to change theme")
screen.tracer(0)

static = turtle.Turtle(visible=False)
moving = turtle.Turtle(visible=False)

draw_face(static)
screen.onkey(next_theme, "t")
screen.listen()
tick()
screen.mainloop()
