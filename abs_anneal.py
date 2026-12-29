"""ABS annealing: why the part bent (ABS_WhyBent) and how to do it right (ABS_HowToAnneal)."""
from manim import *
import numpy as np
from mlib import SafeScene, title, caption_top, fit_width, METAL, GRAYTXT, WARN, OK

ABS_C, HOT, COLD, SAND = "#4FC3F7", "#EF5350", "#4FC3F7", "#C8A96A"


def T(s, size=24, color=WHITE):
    return Text(s, font_size=size, color=color)


def strip(x0, x1, f, th, color, n=50):
    """A bar whose centre line follows y = f(u), u in [-1, 1]."""
    us = np.linspace(-1, 1, n)
    xs = (x0 + x1) / 2 + us * (x1 - x0) / 2
    up = [[x, f(u) + th / 2, 0] for x, u in zip(xs, us)]
    dn = [[x, f(u) - th / 2, 0] for x, u in zip(xs, us)]
    return Polygon(*up, *dn[::-1], color=color, fill_color=color, fill_opacity=0.9, stroke_width=1)


def temp_color(t):
    return interpolate_color(ManimColor(COLD), ManimColor(HOT), float(np.clip((t - 25) / 65, 0, 1)))


def steel(w, h, x, y):
    return Rectangle(width=w, height=h, color=METAL, fill_color=METAL, fill_opacity=0.85, stroke_width=1).move_to([x, y, 0])


class Lesson(SafeScene):
    cap = None

    def say(self, s, *anims, color=WHITE, hold=2.6, rt=0.8):
        new = caption_top(s, color=color, size=26)
        if self.cap is not None:
            self.play(FadeOut(self.cap), run_time=0.25)
        self.cap = new
        self.play(FadeIn(new, shift=DOWN * 0.15), *anims, run_time=rt)
        self.wait(hold + 0.9)

    def clear_stage(self, keep):
        rest = [m for m in self.mobjects if m not in (keep, self.cap)]
        for m in rest:
            m.clear_updaters()
        self.play(*[FadeOut(m) for m in rest], run_time=0.5)

    def heading(self, s):
        new = title(s, size=32)
        old = getattr(self, "head", None)
        if old is not None:
            self.clear_stage(old)
            self.play(FadeOut(old), FadeOut(self.cap or VGroup()), run_time=0.3)
            self.cap = None
        self.head = new
        self.play(FadeIn(new, shift=DOWN * 0.2), run_time=0.5)


class ABS_WhyBent(Lesson):
    def construct(self):
        # 1 -- the event
        self.heading("อบ ABS ที่ 90 °C ทำไมงอ")
        t, sag = ValueTracker(25), ValueTracker(0)
        rails = VGroup(steel(0.7, 1.3, -3.2, -1.45), steel(0.7, 1.3, 3.2, -1.45), steel(9, 0.35, 0, -2.3))
        part = always_redraw(lambda: strip(-4, 4, lambda u: -0.6 - sag.get_value() * max(0, 1 - (u / 0.8) ** 2), 0.4,
                                           temp_color(t.get_value())))
        l_part = T("ชิ้นงาน ABS", 24, ABS_C).move_to([-3, 0.25, 0])
        l_st = T("ที่รองเหล็ก", 24, METAL).move_to([0, -2.85, 0])
        num = always_redraw(lambda: T(f"{t.get_value():.0f} °C", 44, temp_color(t.get_value())).move_to([3, 0.9, 0]))
        self.play(FadeIn(rails), FadeIn(part), FadeIn(l_part), FadeIn(l_st), FadeIn(num), run_time=0.8)
        self.say("90 °C ยังไม่ถึงจุดที่ ABS ไหลเหลว แต่ชิ้นงานงอไปแล้ว", hold=0.5)
        self.play(t.animate.set_value(90), run_time=2.5)
        self.play(sag.animate.set_value(0.7), run_time=2)
        self.say("มี 4 สาเหตุที่ทำให้งอได้ มาดูทีละข้อ", color=WARN, hold=2)

        # 2 -- softening
        self.heading("สาเหตุ 1: ร้อนจนนิ่ม รับน้ำหนักไม่ไหว")
        x = lambda c: -5.5 + (c - 70) / 40 * 11
        ax = Line([x(70), 0.7, 0], [x(110), 0.7, 0], color=GRAYTXT, stroke_width=5)
        zone = Line([x(84), 0.7, 0], [x(87), 0.7, 0], color=WARN, stroke_width=16)
        marks = VGroup()
        for c, s, col, up in ((80, "80 อบแนะนำ", OK, 1), (85.5, "84–87 เริ่มแอ่นใต้แรง (HDT)", WARN, 0),
                              (94, "94 ผิวเริ่มยุบ (Vicat)", WARN, 1), (105, "ราว 105 นิ่มเป็นยาง (Tg)", HOT, 0)):
            tick = Line([x(c), 0.55, 0], [x(c), 0.85, 0], color=col, stroke_width=4)
            lab = T(s, 21, col).next_to(tick, UP if up else DOWN, buff=0.15)
            if c == 94:
                lab.shift(RIGHT * (x(94) - 0.1 - lab.get_left()[0]))
            marks.add(VGroup(tick, lab))
        self.play(Create(ax), run_time=0.5)
        self.play(FadeIn(zone), LaggedStart(*[FadeIn(m) for m in marks], lag_ratio=0.5), run_time=2.5)
        ptr = VGroup(Triangle(color=YELLOW, fill_opacity=1).scale(0.14).rotate(PI),
                     T("ที่คุณอบ 90", 24, YELLOW)).arrange(UP, buff=0.1)
        ptr.move_to([x(90), 1.95, 0], aligned_edge=UP).shift(UP * 0.1)
        stem = Line([x(90), ptr.get_bottom()[1] - 0.05, 0], [x(90), 0.8, 0], color=YELLOW, stroke_width=3)
        self.play(FadeIn(ptr, shift=DOWN * 0.3), Create(stem), run_time=0.7)
        self.say("ที่ 90 °C เลยช่วง 84–87 °C ที่ ABS เริ่มแอ่นเมื่อมีแรงกดแล้ว", hold=3)
        s2 = ValueTracker(0)
        r2 = VGroup(steel(0.5, 0.8, -3, -2.2), steel(0.5, 0.8, 3, -2.2))
        p2 = always_redraw(lambda: strip(-3.5, 3.5, lambda u: -1.65 - s2.get_value() * max(0, 1 - (u / 0.85) ** 2), 0.3, HOT))
        g = VGroup(*[Arrow([a, -0.75, 0], [a, -1.4, 0], buff=0, color=YELLOW, stroke_width=4) for a in (-1.4, 0, 1.4)])
        l_g = T("น้ำหนักตัวเอง", 21, YELLOW).move_to([3.1, -0.95, 0])
        self.play(FadeIn(r2), FadeIn(p2), FadeIn(g), FadeIn(l_g), run_time=0.6)
        self.say("ถ้ารองแค่บางจุด ช่วงที่ลอยจะค่อยๆ ย้อยลงตลอดหลายชั่วโมงที่อบ", s2.animate.set_value(0.75), rt=2.5)

        # 3 -- residual stress
        self.heading("สาเหตุ 2: แรงที่ค้างอยู่จากการพิมพ์")
        curl = ValueTracker(0)
        cols = ["#0288D1", "#29B6F6", "#4FC3F7", "#81D4FA", "#B3E5FC"]

        def layers():
            c, out = curl.get_value(), VGroup()
            for i, col in enumerate(cols):
                sh = 0.09 * i * c
                out.add(strip(-3.6 + sh, 3.6 - sh, lambda u, i=i: -1.5 + i * 0.3 + c * u * u, 0.26, col))
            return out
        lay = always_redraw(layers)
        base = steel(9, 0.3, 0, -1.95)
        self.play(FadeIn(base), FadeIn(lay), run_time=0.7)
        self.say("ตอนพิมพ์ แต่ละชั้นเย็นแล้วอยากหด แต่ชั้นล่างที่แข็งแล้วดึงไว้")
        pull = VGroup(*[VGroup(Arrow([-4.9, y, 0], [-3.9, y, 0], buff=0, color=WARN), Arrow([4.9, y, 0], [3.9, y, 0], buff=0, color=WARN))
                        for y in (-0.3, -0.75)])
        l_p = T("แรงหดที่ค้างอยู่ในเนื้อ", 24, WARN).move_to([0, 0.5, 0])
        self.play(FadeIn(pull), FadeIn(l_p), run_time=0.6)
        self.say("เหมือนหนังยางที่ยืดค้างไว้ในชิ้นงาน ตอนเย็นเนื้อแข็ง จึงยังไม่ขยับ")
        self.play(FadeOut(pull), FadeOut(l_p), run_time=0.4)
        self.say("พออบจนนิ่ม แรงคลายตัว ชั้นบนหดมากกว่า ปลายจึงกระดก", curl.animate.set_value(0.9), rt=2.2, hold=3)

        # 4 -- expansion mismatch
        self.heading("สาเหตุ 3: ABS ยืดมากกว่าเหล็ก")
        k = ValueTracker(0)
        a_bar = always_redraw(lambda: Rectangle(width=6 + 1.17 * k.get_value(), height=0.45, color=ABS_C, fill_opacity=0.9,
                                                fill_color=ABS_C, stroke_width=1).move_to([-5, 0.9, 0], aligned_edge=LEFT))
        s_bar = always_redraw(lambda: Rectangle(width=6 + 0.16 * k.get_value(), height=0.45, color=METAL, fill_opacity=0.9,
                                                fill_color=METAL, stroke_width=1).move_to([-5, 0.0, 0], aligned_edge=LEFT))
        ref = DashedLine([1, 1.35, 0], [1, -0.4, 0], color=WHITE, stroke_width=2)
        la, ls = T("ABS", 24, ABS_C).move_to([-5.7, 0.9, 0]), T("เหล็ก", 24, METAL).move_to([-5.7, 0, 0])
        self.play(FadeIn(a_bar), FadeIn(s_bar), FadeIn(la), FadeIn(ls), Create(ref), run_time=0.7)
        self.say("ชิ้นยาว 100 mm เท่ากัน อุ่นจาก 25 เป็น 90 °C (ภาพขยายให้เห็นชัด)", k.animate.set_value(1), rt=2, hold=0.8)
        na, ns = T("ยืด 0.59 mm", 26, ABS_C).move_to([4.2, 0.9, 0]), T("ยืด 0.08 mm", 26, METAL).move_to([4.2, 0, 0])
        self.play(FadeIn(na), FadeIn(ns), run_time=0.5)
        self.wait(2)
        b = ValueTracker(0)
        st = steel(8, 0.3, 0, -2.75)
        cl = VGroup(steel(0.4, 0.75, -3.2, -2.25), steel(0.4, 0.75, 3.2, -2.25))
        arch = always_redraw(lambda: strip(-3, 3, lambda u: -2.35 + b.get_value() * (1 - u * u), 0.26, HOT))
        self.play(FadeIn(st), FadeIn(cl), FadeIn(arch), run_time=0.6)
        self.say("ถ้าหนีบปลายติดกับเหล็ก ส่วนที่ยืดเกิน 0.5 mm ไม่มีที่ไป จึงโก่งขึ้น", b.animate.set_value(0.95), rt=2.2)
        n4 = T("โก่งได้ราว 4.4 mm", 26, WARN).move_to([5.0, -1.4, 0])
        self.play(FadeIn(n4), run_time=0.5)
        self.say("ยืดเกินแค่ครึ่งมิล แต่โก่งได้กว่า 4 mm หนีบแน่นจึงไม่ช่วย", color=WARN, hold=3)

        # 5 -- uneven temperature
        self.heading("สาเหตุ 4: สองด้านร้อนไม่เท่ากัน")
        q = ValueTracker(0)
        tray = steel(8.5, 0.6, 0, -2.0)

        def two():
            c = q.get_value()
            f = lambda off: (lambda u: -1.45 + off + 0.75 * c * (1 - u * u))
            return VGroup(strip(-3.5, 3.5, f(0), 0.22, interpolate_color(ManimColor(COLD), ManimColor("#7E9BD0"), c)),
                          strip(-3.5 - 0.1 * c, 3.5 + 0.1 * c, f(0.22), 0.22, interpolate_color(ManimColor(COLD), ManimColor(HOT), c)))
        duo = always_redraw(two)
        l_t = T("เหล็กหนา ร้อนช้า เย็นช้า", 24, METAL).move_to([0, -2.75, 0])
        air = VGroup(*[Arrow([a, 1.5, 0], [a, 0.75, 0], buff=0, color=HOT, stroke_width=4) for a in (-3, -1.5, 0, 1.5, 3)])
        l_a = T("ลมร้อน", 24, HOT).move_to([4.7, 1.15, 0])
        self.play(FadeIn(tray), FadeIn(duo), FadeIn(l_t), FadeIn(air), FadeIn(l_a), run_time=0.7)
        self.say("เร่งไฟเร็ว ผิวบนโดนลมร้อนก่อน ผิวล่างยังเย็นตามเหล็ก", hold=1)
        self.say("ด้านที่ร้อนกว่ายืดมากกว่า ชิ้นจึงโค้ง", q.animate.set_value(1), rt=2, hold=2)
        self.say("เปิดตู้ให้เย็นเร็วก็งอได้แบบเดียวกัน แล้วแข็งค้างในรูปที่งอ", color=WARN, hold=3)

        # 6 -- diagnose
        self.heading("ดูรูปที่งอ แล้วเดาสาเหตุ")
        rows = [("กลางย้อยลงระหว่างจุดรอง", "นิ่ม + รองไม่เต็มผิว", lambda u: 0.35 * (u * u - 0.5), 1.45),
                ("ปลายกระดกขึ้น กลางติดถาด", "แรงค้างจากการพิมพ์", lambda u: 0.45 * abs(u) ** 3 - 0.15, -0.1),
                ("กลางโก่งขึ้นระหว่างจุดหนีบ", "ABS ยืดมากกว่าเหล็ก", lambda u: 0.35 * (0.5 - u * u), -1.65)]
        self.say("เทียบกับชิ้นของคุณ อาจเกิดหลายข้อพร้อมกัน", hold=0.6)
        for a, c, f, y in rows:
            ic = strip(-6, -3.2, lambda u, f=f, y=y: y + f(u), 0.17, HOT)
            extra = VGroup()
            if y > 1:
                extra.add(steel(0.25, 0.4, -5.8, y - 0.17), steel(0.25, 0.4, -3.4, y - 0.17))
            elif y > -1:
                extra.add(steel(3, 0.12, -4.6, y - 0.32))
            else:
                extra.add(steel(0.2, 0.5, -6.12, y - 0.17), steel(0.2, 0.5, -3.08, y - 0.17))
            t1 = T(a, 25).move_to([-2.4, y + 0.25, 0], aligned_edge=LEFT)
            t2 = T("→ " + c, 25, WARN).move_to([-2.4, y - 0.3, 0], aligned_edge=LEFT)
            self.play(FadeIn(ic), FadeIn(extra), FadeIn(t1, shift=RIGHT * 0.2), run_time=0.6)
            self.play(FadeIn(t2, shift=RIGHT * 0.2), run_time=0.5)
            self.wait(1.8)
        self.wait(2.5)


class ABS_HowToAnneal(Lesson):
    def construct(self):
        self.heading("วิธีอบ ABS ให้ไม่งอ")
        # oven on the left, temperature-time graph on the right: one clock drives both
        hr = ValueTracker(0)
        KX, KY = [0, 2.75, 10.75, 13.5], [25, 80, 80, 25]
        temp = lambda h: float(np.interp(h, KX, KY))
        X = lambda h: 0.9 + h / 14 * 5.4
        Y = lambda c: -2.3 + c / 100 * 3.9
        oven = Rectangle(width=5.2, height=3.9, color=METAL, stroke_width=6).move_to([-4, -0.45, 0])
        floor = steel(4.4, 0.22, -4, -2.05)
        box = VGroup(Line([-5.9, -0.6, 0], [-5.9, -1.93, 0]), Line([-5.9, -1.93, 0], [-2.1, -1.93, 0]),
                     Line([-2.1, -1.93, 0], [-2.1, -0.6, 0])).set_stroke(METAL, 6)
        rng = np.random.default_rng(3)
        sand = VGroup(Rectangle(width=3.7, height=0.95, stroke_width=0, fill_color=SAND, fill_opacity=0.55).move_to([-4, -1.42, 0]),
                      *[Dot([a, c, 0], radius=0.025, color="#8D6E3F") for a, c in
                        zip(rng.uniform(-5.75, -2.25, 90), rng.uniform(-1.85, -1.0, 90))])
        part = always_redraw(lambda: Rectangle(width=2.7, height=0.28, stroke_width=1, color=WHITE,
                                               fill_color=temp_color(temp(hr.get_value())), fill_opacity=1).move_to([-4, -1.35, 0]))
        l_o = T("ตู้อบลมร้อน", 22, METAL).move_to([-4, 1.15, 0])

        self.say("ขั้น 1: ใช้ตู้อบลมร้อนที่คุมอุณหภูมิได้ ไม่ใช้เตาอบอาหารหรือไมโครเวฟ",
                 Create(oven), FadeIn(floor), FadeIn(l_o), hold=2)
        probe = VGroup(Line([-1.95, 0.5, 0], [-2.4, -1.3, 0], color=YELLOW, stroke_width=4), Dot([-2.4, -1.3, 0], color=YELLOW))
        l_pr = T("หัววัดข้างชิ้นงาน", 21, YELLOW).move_to([-3.4, 0.3, 0])
        self.say("วางหัววัดอุณหภูมิใกล้ชิ้นงาน เพราะเลขบนหน้าตู้อาจคลาดได้หลายองศา", Create(probe), FadeIn(l_pr))

        self.say("ขั้น 2: วางถาดบนเหล็กเรียบ แล้วใส่ทรายแห้งละเอียด", FadeIn(box), FadeIn(sand), hold=1.8)
        self.say("ฝังชิ้นงานในทราย ทรายรองเต็มผิว จึงไม่มีช่วงลอยให้ย้อย", FadeIn(part, shift=DOWN * 0.8), rt=1.2)
        no = VGroup(T("ไม่หนีบ ไม่ขันสกรูติดเหล็ก", 28, WARN), T("ปล่อยให้ชิ้นยืดหดได้เอง", 24, GRAYTXT)).arrange(DOWN, buff=0.25).move_to([3.6, 0, 0])
        self.say("ถ้าไม่มีทราย ให้วางราบเต็มแผ่น รองกระดาษไข ชิ้นจะได้เลื่อนได้", FadeIn(no), hold=3)
        self.play(FadeOut(no), run_time=0.4)

        ax = VGroup(Arrow([0.9, -2.3, 0], [6.7, -2.3, 0], buff=0, color=GRAYTXT, stroke_width=3, max_tip_length_to_length_ratio=0.04),
                    Arrow([0.9, -2.3, 0], [0.9, 1.75, 0], buff=0, color=GRAYTXT, stroke_width=3, max_tip_length_to_length_ratio=0.05))
        lx = T("เวลา (ชั่วโมง)", 20, GRAYTXT).move_to([5.6, -2.95, 0])
        ly = T("°C", 20, GRAYTXT).move_to([0.5, 1.7, 0])
        ty = VGroup(*[T(str(c), 20, GRAYTXT).move_to([0.5, Y(c), 0]) for c in (25, 80)])
        hdt = DashedLine([0.95, Y(85.5), 0], [6.4, Y(85.5), 0], color=WARN, stroke_width=3)
        l_h = T("84–87 เริ่มแอ่นใต้แรง", 20, WARN).move_to([4.6, Y(85.5) + 0.27, 0])
        self.say("ขั้น 3: ใส่ชิ้นงานตั้งแต่ตู้ยังเย็น แล้วคุมอุณหภูมิตามกราฟนี้",
                 FadeIn(ax), FadeIn(lx), FadeIn(ly), FadeIn(ty), Create(hdt), FadeIn(l_h), hold=2)

        def path():
            h = hr.get_value()
            pts = [[X(a), Y(b), 0] for a, b in zip(KX, KY) if a < h] + [[X(h), Y(temp(h)), 0]]
            if len(pts) < 2:
                pts = [pts[0], [pts[0][0] + 0.01, pts[0][1], 0]]
            return VMobject(color=OK, stroke_width=6).set_points_as_corners(pts)
        curve = always_redraw(path)
        dot = always_redraw(lambda: Dot([X(hr.get_value()), Y(temp(hr.get_value())), 0], color=YELLOW, radius=0.09))
        now = always_redraw(lambda: T(f"{temp(hr.get_value()):.0f} °C", 34, temp_color(temp(hr.get_value()))).move_to([-5.7, 0.95, 0]))
        self.play(FadeOut(l_o), FadeIn(curve), FadeIn(dot), FadeIn(now), run_time=0.4)
        self.say("อุ่นขึ้นช้าๆ ราว 20 °C ต่อชั่วโมง ให้เหล็กกับ ABS ร้อนทันกัน", hr.animate.set_value(2.75), rt=3, hold=1.5)
        l1 = T("ขึ้น 20 °C/ชม.", 20, OK).move_to([3.3, Y(45), 0])
        self.play(FadeIn(l1), run_time=0.4)
        self.say("ขั้น 4: แช่ที่ 80 °C นาน 6–12 ชั่วโมง ต่ำกว่าเส้นที่เริ่มแอ่น", hr.animate.set_value(10.75), rt=3.5, hold=2)
        l2 = T("แช่ 80 °C 6–12 ชม.", 20, OK).move_to([X(6.75), Y(80) - 0.35, 0])
        self.play(FadeIn(l2), run_time=0.4)
        self.say("แรงค้างค่อยๆ คลาย ขณะที่ทรายพยุงรูปทรงไว้", hold=2)
        self.say("ขั้น 5: ปิดไฟ ไม่เปิดประตู ให้เย็นลงไม่เกินราว 20 °C ต่อชั่วโมง", hr.animate.set_value(13.5), rt=3, hold=2)
        self.say("เอาออกเมื่อต่ำกว่า 40 °C ถ้ารีบเปิด ผิวนอกหดก่อนแล้วงอได้", color=WARN, hold=3)

        self.heading("ก่อนอบชิ้นจริง")
        items = ["อบชิ้นทดสอบเล็กก่อน วัดขนาดก่อนและหลังอบ",
                 "เผื่อขนาดไว้ เพราะอบแล้วชิ้นจะหดได้",
                 "รูที่ต้องแม่น ให้เจาะหรือคว้านหลังอบ",
                 "ระบายอากาศ ABS ร้อนมีกลิ่นและไอ"]
        for i, s in enumerate(items):
            y = 1.7 - i * 0.85
            row = VGroup(T(str(i + 1), 30, OK), T(s, 28)).arrange(RIGHT, buff=0.4)
            row.move_to([-5, y, 0], aligned_edge=LEFT)
            self.play(FadeIn(row, shift=RIGHT * 0.3), run_time=0.5)
            self.wait(1.4)
        end = T("80 °C  ·  รองเต็มผิว  ·  ไม่หนีบ  ·  ขึ้นช้า ลงช้า", 32, YELLOW).move_to([0, -2.3, 0])
        fr = SurroundingRectangle(end, color=YELLOW, buff=0.25)
        self.play(FadeIn(end), Create(fr), run_time=0.8)
        self.wait(4)
