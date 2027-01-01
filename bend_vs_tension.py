"""Bending vs tension: how much does the core of a section help?
Square 10x10 mm, 1 mm wall, 8x8 core. Idealised core = 50% stiffness and strength."""
import os

from mlib import *

WALL_C = "#64B5F6"
CORE_C = "#81C784"
M_C = TORQUE
Y_C = "#FFEE58"
S_C = "#EF5350"
F_C = FORCE
I_C = "#FFB74D"


def section(side, center, core_op=0.85, wall_op=0.85):
    """10x10 section: wall ring (outer square) + 8x8 core drawn on top."""
    c = np.array(center, dtype=float)
    outer = Difference(Square(side), Square(side * 0.8), stroke_width=2, color=WHITE)
    outer.set_fill(WALL_C, wall_op).move_to(c)
    core = Square(side * 0.8, stroke_width=2, color=WHITE).set_fill(CORE_C, core_op).move_to(c)
    return VGroup(outer, core)


def txt(s, pos, color=WHITE, size=24, max_w=None):
    m = Text(s, font_size=size, color=color).move_to(pos)
    return fit_width(m, max_w) if max_w else m


def arrow(a, b, color, w=5):
    return Arrow(a, b, color=color, buff=0, stroke_width=w,
                 max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=20,
                 tip_length=0.18)


class BendVsTension(SafeScene):
    def beat(self, name, t):
        self.wait(t)
        d = os.environ.get("SNAP_DIR")
        if d:
            self.renderer.update_frame(self, ignore_skipping=True)
            self.renderer.camera.get_image().save(os.path.join(d, name + ".png"))

    def say(self, s, color=GRAYTXT):
        new = caption_top(s, color=color, size=25, max_w=12.5)
        if getattr(self, "cap", None) is None:
            self.play(FadeIn(new, shift=UP * 0.15), run_time=0.5)
        else:
            self.play(FadeOut(self.cap, shift=UP * 0.15), run_time=0.25)
            self.play(FadeIn(new, shift=UP * 0.15), run_time=0.35)
        self.cap = new

    def head(self, s):
        new = title(s, size=30)
        if getattr(self, "ttl", None) is None:
            self.play(FadeIn(new), run_time=0.5)
        else:
            self.play(ReplacementTransform(self.ttl, new), run_time=0.6)
        self.ttl = new

    def clear_stage(self):
        keep = [self.ttl]
        gone = [m for m in self.mobjects if m not in keep]
        self.play(*[FadeOut(m) for m in gone], run_time=0.6)
        self.cap = None

    def construct(self):
        self.intro()
        self.tension()
        self.bending()
        self.why_y2()
        self.example()
        self.half_core()
        self.conclusion()

    # ------------------------------------------------------------------ 0
    def intro(self):
        self.head("ตอนดัด ข้างในช่วยไหม?")
        sec = section(3.2, [-0.5, -0.5, 0])
        wl = txt("ผนัง (ผิวนอก)", [-4.6, 0.6, 0], WALL_C)
        cl = txt("แกนใน (infill)", [3.7, -0.5, 0], CORE_C)
        a1 = arrow(wl.get_right() + RIGHT * 0.15, [-1.95, 0.6, 0], WALL_C)
        a2 = arrow(cl.get_left() + LEFT * 0.15, [0.3, -0.5, 0], CORE_C)
        head = txt("หน้าตัดของแท่ง", [-0.5, -2.6, 0], GRAYTXT, 22)
        self.say("ขอแก้คำพูดก่อน: ที่ว่าข้างในไม่ช่วยอะไรเลยตอนดัด พูดแรงเกินไป", WARN)
        self.play(FadeIn(sec, scale=0.9), FadeIn(head), run_time=0.8)
        self.play(GrowArrow(a1), FadeIn(wl), GrowArrow(a2), FadeIn(cl), run_time=0.8)
        self.beat("00a_correction", 3.0)
        self.say("ที่ถูกคือ: ข้างในยังช่วย แต่ช่วยน้อยกว่าผิวนอก  มาดูว่าทำไม", OK)
        self.beat("00b_intro", 3.0)
        self.clear_stage()

    # ------------------------------------------------------------------ 1
    def tension(self):
        self.head("1) แรงดึง: ทุกจุดบนหน้าตัดรับเท่ากัน")
        h = 2.4
        bar = Rectangle(width=3.2, height=h, color=WHITE, stroke_width=2)
        bar.set_fill(METAL, 0.35).move_to([-3.2, -0.5, 0])
        xf = bar.get_right()[0]
        fa = arrow([-4.85, -0.5, 0], [-6.2, -0.5, 0], F_C, 9)
        fl = MathTex("F", color=F_C, font_size=48).next_to(fa, UP, buff=0.15)
        fb_lbl = txt("ผ่าแท่ง มองแรงที่รอยตัด", [-3.2, -2.35, 0], GRAYTXT, 21)
        ys = np.linspace(-h / 2 + 0.15, h / 2 - 0.15, 7)
        st = VGroup(*[arrow([xf, -0.5 + y, 0], [xf + 1.1, -0.5 + y, 0], S_C) for y in ys])
        sl = MathTex(r"\sigma", color=S_C, font_size=48).move_to([xf + 0.55, 1.15, 0])
        sec = section(h, [1.8, -0.5, 0])
        al = MathTex("A", font_size=50).move_to([1.8, 1.15, 0])
        al2 = txt("หน้าตัดที่รอยผ่า", [1.8, -2.35, 0], GRAYTXT, 21)
        eq = MathTex(r"\sigma", "=", "{F", r"\over", "A}", font_size=64).move_to([5.1, -0.4, 0])
        eq[0].set_color(S_C)
        eq[2].set_color(F_C)

        self.say("ดึงแท่ง แล้วผ่ากลางดูแรงที่หน้าตัด")
        self.play(FadeIn(bar), GrowArrow(fa), FadeIn(fl), FadeIn(fb_lbl), run_time=0.9)
        self.play(LaggedStart(*[GrowArrow(a) for a in st], lag_ratio=0.1), FadeIn(sl), run_time=1.4)
        self.say("ลูกศรยาวเท่ากันหมด: เส้นใยข้างในกับผิวนอกรับความเค้นเท่ากัน", OK)
        self.play(FadeIn(sec), FadeIn(al), FadeIn(al2), run_time=0.8)
        self.beat("01a_uniform", 2.5)
        self.say("ความเค้น = แรงดึง F หารด้วยพื้นที่ทั้งหน้าตัด A")
        self.play(FadeIn(eq), run_time=0.6)
        self.play(Indicate(eq[2], color=WHITE), Indicate(fa, color=WHITE, scale_factor=1.1), run_time=1.3)
        self.play(Indicate(eq[4], color=WHITE), Indicate(al, color=Y_C),
                  Indicate(sec, color=Y_C, scale_factor=1.05), run_time=1.3)
        self.say("พื้นที่ทุก 1 ตร.มม. ช่วยเท่ากัน ดังนั้นข้างในหาย แรงที่รับได้ก็หายตามพื้นที่", WARN)
        self.beat("01b_eq", 3.5)
        self.clear_stage()

    # ------------------------------------------------------------------ 2
    def bending(self):
        self.head("2) ดัด: กลางหน้าตัดแทบไม่ถูกใช้")
        h = 2.6
        beam = Rectangle(width=7.0, height=1.6, color=WHITE, stroke_width=2)
        beam.set_fill(METAL, 0.35).move_to([0, -0.2, 0])
        beam.insert_n_curves(60)
        mid = DashedLine([-3.5, -0.2, 0], [3.5, -0.2, 0], color=Y_C, stroke_width=3)
        bend = lambda p: p + np.array([0, 0.085 * p[0] ** 2 - 0.55, 0])
        top_l = txt("ผิวบน หดสั้นลง (อัด)", [0, 1.35, 0], "#42A5F5", 22)
        bot_l = txt("ผิวล่าง ยืดออก (ดึง)", [0, -2.45, 0], S_C, 22)
        self.say("งอแท่งเป็นรูปโค้ง")
        self.play(FadeIn(beam), FadeIn(mid), run_time=0.7)
        self.play(beam.animate.apply_function(bend), mid.animate.apply_function(bend), run_time=2.0)
        self.play(FadeIn(top_l), FadeIn(bot_l), run_time=0.6)
        self.say("เส้นกลาง (เส้นประ) ยาวเท่าเดิม ไม่ยืดไม่หด = แกนสะเทิน", Y_C)
        self.beat("02a_bent", 3.0)
        self.clear_stage()

        yc = -0.6
        bar = Rectangle(width=3.0, height=h, color=WHITE, stroke_width=2)
        bar.set_fill(METAL, 0.35).move_to([-3.4, yc, 0])
        xf = bar.get_right()[0]
        xl = bar.get_left()[0]
        na = DashedLine([xl - 0.1, yc, 0], [xf + 1.7, yc, 0], color=Y_C, stroke_width=3)
        na_l = txt("แกนสะเทิน σ = 0", [xf + 3.0, yc, 0], Y_C, 21)
        marc = Arc(radius=0.75, start_angle=110 * DEGREES, angle=140 * DEGREES,
                   arc_center=[xl - 0.15, yc, 0], color=M_C, stroke_width=7)
        marc.add_tip(tip_length=0.22, tip_width=0.22)
        ml = MathTex("M", color=M_C, font_size=50).move_to([xl - 1.4, yc, 0])
        ys = np.linspace(-h / 2, h / 2, 9)
        st = VGroup()
        for y in ys:
            if abs(y) < 0.05:
                continue
            ln = 1.5 * abs(y) / (h / 2)
            a, b = [xf, yc + y, 0], [xf + ln, yc + y, 0]
            st.add(arrow(a, b, S_C) if y < 0 else arrow(b, a, "#42A5F5"))
        prof = Line([xf + 1.5, yc + h / 2, 0], [xf + 1.5, yc - h / 2, 0], stroke_width=2,
                    color=GRAYTXT)
        prof.put_start_and_end_on(np.array([xf + 1.5, yc + h / 2, 0]), np.array([xf, yc, 0]))
        prof2 = Line([xf, yc, 0], [xf + 1.5, yc - h / 2, 0], stroke_width=2, color=GRAYTXT)
        comp = txt("อัด", [xf + 2.1, yc + 1.15, 0], "#42A5F5", 22)
        tens = txt("ดึง", [xf + 2.1, yc - 1.15, 0], S_C, 22)
        yarr = DoubleArrow([xf - 0.5, yc, 0], [xf - 0.5, yc + h * 0.375, 0], buff=0,
                           color=Y_C, stroke_width=4, tip_length=0.14)
        yl = MathTex("y", color=Y_C, font_size=46).next_to(yarr, LEFT, buff=0.12)

        sec = section(2.1, [4.9, -1.75, 0])
        il = MathTex("I", color=I_C, font_size=50).next_to(sec, LEFT, buff=0.3)
        il2 = txt("รูปร่างหน้าตัด", [4.9, -3.15, 0], GRAYTXT, 20)
        eq = MathTex(r"\sigma", "=", "{M", "y", r"\over", "I}", font_size=62).move_to([5.1, 0.9, 0])
        eq[0].set_color(S_C)
        eq[2].set_color(M_C)
        eq[3].set_color(Y_C)
        eq[5].set_color(I_C)

        self.say("ผ่ากลางคานที่ถูกดัดด้วยโมเมนต์ M แล้วดูความเค้นที่หน้าตัด")
        self.play(FadeIn(bar), FadeIn(na), Create(marc), FadeIn(ml), run_time=1.0)
        self.play(LaggedStart(*[GrowArrow(a) for a in st], lag_ratio=0.12),
                  Create(prof), Create(prof2), FadeIn(comp), FadeIn(tens), run_time=2.0)
        self.play(FadeIn(na_l), run_time=0.5)
        self.say("ความเค้นเป็นเส้นตรง: ศูนย์ที่กลาง สูงสุดที่ผิว", OK)
        self.beat("02b_linear", 3.0)
        self.say("y คือระยะจากแกนสะเทิน  ยิ่งไกล ยิ่งยืดมาก ยิ่งรับแรงมาก")
        self.play(FadeIn(yarr), FadeIn(yl), FadeIn(sec), FadeIn(il), FadeIn(il2), FadeIn(eq), run_time=0.9)
        self.play(Indicate(eq[2], color=WHITE), Indicate(marc, color=WHITE, scale_factor=1.05), run_time=1.2)
        self.play(Indicate(eq[3], color=WHITE), Indicate(yarr, color=WHITE), run_time=1.2)
        self.play(Indicate(eq[5], color=WHITE), Indicate(sec, color=I_C, scale_factor=1.07),
                  Indicate(il, color=WHITE), run_time=1.2)
        self.beat("02c_eq", 2.5)
        self.clear_stage()

    # ------------------------------------------------------------------ 3
    def why_y2(self):
        self.head("3) ทำไมผิวนอกคุ้มกว่า: ได้เปรียบ 2 ต่อ")
        side = 3.6
        c = np.array([-3.6, -0.7, 0])
        sec = section(side, c, 0.45, 0.45)
        na = DashedLine(c + LEFT * 2.1, c + RIGHT * 2.1, color=Y_C, stroke_width=3)
        dy = side / 10
        ylev = 3.5 * dy
        strip = Rectangle(width=side, height=dy, stroke_width=3, color=WHITE)
        strip.set_fill(S_C, 0.9).move_to(c + UP * ylev)
        dal = MathTex("dA", font_size=42).move_to(c + RIGHT * 2.45 + UP * ylev)
        yarr = DoubleArrow(c + LEFT * 2.0, c + LEFT * 2.0 + UP * ylev, buff=0, color=Y_C,
                           stroke_width=4, tip_length=0.14)
        yl = MathTex("y", color=Y_C, font_size=46).next_to(yarr, LEFT, buff=0.12)

        e1 = MathTex("dF", "=", r"\sigma", r"\,dA", "=", r"{M y \over I}", r"\,dA", font_size=46)
        e2 = MathTex("dM", "=", "y", r"\,dF", "=", r"{M y^2 \over I}", r"\,dA", font_size=46)
        e3 = MathTex("I", "=", r"\int", r"y^2", r"\,dA", font_size=54)
        e1.move_to([2.6, 1.15, 0])
        e2.move_to([2.6, -0.45, 0])
        e3.move_to([2.6, -2.15, 0])
        e1[2].set_color(S_C)
        e2[2].set_color(Y_C)
        e3[0].set_color(I_C)
        e3[3].set_color(Y_C)

        self.say("ดูแถบบาง ๆ หนึ่งแถบบนหน้าตัด พื้นที่ dA อยู่สูง y")
        self.play(FadeIn(sec), FadeIn(na), run_time=0.7)
        self.play(FadeIn(strip), FadeIn(dal), FadeIn(yarr), FadeIn(yl), run_time=0.8)
        self.beat("03a_strip", 2.0)
        self.say("ต่อที่ 1: ไกลแกน จึงเค้นมาก  แรงบนแถบ dF จึงมาก (แปรตาม y)", S_C)
        dal2 = MathTex("dA", r",\,", r"\sigma", r",\,", "dF", font_size=38).move_to(c + RIGHT * 2.75 + UP * ylev)
        dal2[2].set_color(S_C)
        marc = Arc(radius=0.55, start_angle=110 * DEGREES, angle=140 * DEGREES,
                   arc_center=c + LEFT * 2.35, color=M_C, stroke_width=6)
        marc.add_tip(tip_length=0.18, tip_width=0.18)
        mlb = MathTex("M", color=M_C, font_size=42).move_to(c + LEFT * 3.2 + DOWN * 0.55)
        self.play(FadeIn(e1), ReplacementTransform(dal, dal2), Create(marc), FadeIn(mlb), run_time=0.8)
        self.play(Indicate(e1[2], color=WHITE), Indicate(strip, color=WHITE, scale_factor=1.05), run_time=1.3)
        self.beat("03b_force", 2.0)
        self.say("ต่อที่ 2: แขนโมเมนต์ y ก็ยาว  โมเมนต์ต้านจึงแปรตาม y กำลังสอง", Y_C)
        self.play(FadeIn(e2), run_time=0.6)
        self.play(Indicate(e2[2], color=WHITE), Indicate(yarr, color=WHITE), run_time=1.3)
        self.beat("03c_moment", 2.0)
        self.say("รวม dM ทุกแถบต้องได้ M พอดี จึงได้ I = ผลรวม y กำลังสอง คูณ dA", I_C)
        self.play(FadeIn(e3), run_time=0.7)
        self.play(Indicate(e3[3], color=WHITE), Indicate(yarr, color=WHITE),
                  Indicate(e3[4], color=WHITE), Indicate(strip, color=WHITE, scale_factor=1.05), run_time=1.3)
        self.beat("03d_I", 2.0)
        self.play(FadeOut(e1, e2, e3, dal2, marc, mlb), run_time=0.5)

        bars = VGroup()
        for i in range(10):
            y = (i - 4.5) * dy
            ln = 3.6 * (y / (4.5 * dy)) ** 2
            r = Rectangle(width=max(ln, 0.05), height=dy * 0.7, stroke_width=0)
            r.set_fill(I_C, 0.9).move_to(c + RIGHT * (2.4 + max(ln, 0.05) / 2) + UP * y)
            bars.add(r)
        bl = txt("น้ำหนักที่แต่ละแถบช่วยต้านโมเมนต์", [2.9, -0.35, 0], I_C, 22)
        bl2 = MathTex(r"\propto y^2", color=I_C, font_size=46).move_to([2.9, -1.05, 0])
        self.say("เทียบทีละแถบ: แถบกลางแทบเป็นศูนย์ แถบริมช่วยมากที่สุด", OK)
        self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.08), run_time=1.8)
        self.play(FadeIn(bl), FadeIn(bl2), run_time=0.6)
        self.beat("03e_bars", 3.5)
        self.clear_stage()

    # ------------------------------------------------------------------ 4
    def dims(self, c, side):
        """10 mm outer, 8 mm core, 1 mm wall dimension marks around a section."""
        c = np.array(c, dtype=float)
        h = side / 2
        d10 = DoubleArrow(c + [-h, -h - 0.35, 0], c + [h, -h - 0.35, 0], buff=0,
                          stroke_width=3, tip_length=0.14, color=WALL_C)
        t10 = txt("b = 10 มม.", c + np.array([0, -h - 0.7, 0]), WALL_C, 21)
        k = h * 0.8
        d8 = DoubleArrow(c + [-k, 0, 0], c + [k, 0, 0], buff=0, stroke_width=3,
                         tip_length=0.14, color=BLACK)
        t8 = txt("8 มม.", c + np.array([0, 0.33, 0]), BLACK, 22)
        t1 = txt("ผนัง 1 มม.", c + np.array([-h - 1.1, h - 0.15, 0]), WALL_C, 20)
        l1 = Line(t1.get_right() + RIGHT * 0.1, c + [-h * 0.9, h - 0.15, 0], color=WALL_C,
                  stroke_width=3)
        return VGroup(d10, t10), VGroup(d8, t8), VGroup(t1, l1)

    def example(self):
        self.head("4) ตัวอย่างตัวเลข: หน้าตัด 10 x 10 มม.")
        c = [-3.4, -0.35, 0]
        sec = section(3.2, c)
        d10, d8, d1 = self.dims(c, 3.2)
        a1 = MathTex("A", "=", "10^2", "=", "100", font_size=44).move_to([2.6, 1.45, 0])
        a2 = MathTex(r"A_{core}", "=", "8^2", "=", "64", r"\;(64\%)", font_size=44).move_to([2.6, 0.55, 0])
        i1 = MathTex("I", "=", r"{10^4 \over 12}", "=", "833", font_size=44).move_to([2.6, -0.75, 0])
        i2 = MathTex(r"I_{core}", "=", r"{8^4 \over 12}", "=", "341", r"\;(41\%)", font_size=44)
        i2.move_to([2.6, -2.15, 0])
        for e, col in ((a2, CORE_C), (i2, CORE_C), (a1, WALL_C), (i1, WALL_C)):
            e[0].set_color(col)
        a2[5].set_color(Y_C)
        i2[5].set_color(Y_C)
        unit = txt("A หน่วย มม.²  ·  I หน่วย มม.⁴", [2.6, -3.15, 0], GRAYTXT, 19)

        self.say("ผนังหนา 1 มม. แกนในขนาด 8 x 8 มม.")
        self.play(FadeIn(sec), FadeIn(d10), FadeIn(d8), FadeIn(d1), run_time=0.9)
        self.beat("04a_section", 2.0)
        self.say("พื้นที่: แกนในกินถึง 64% ของหน้าตัด")
        self.play(FadeIn(a1), Indicate(sec[0], color=WHITE, scale_factor=1.05), run_time=1.2)
        self.play(FadeIn(a2), Indicate(sec[1], color=WHITE, scale_factor=1.08), run_time=1.2)
        self.beat("04b_area", 2.5)
        self.say("แต่ค่า I (สี่เหลี่ยมจัตุรัส I = b กำลังสี่ / 12) แกนในมีแค่ 41%", OK)
        self.play(FadeIn(i1), FadeIn(unit), Indicate(d10, color=WHITE, scale_factor=1.05), run_time=1.2)
        self.play(FadeIn(i2), Indicate(d8, color=WHITE, scale_factor=1.05),
                  Indicate(sec[1], color=WHITE, scale_factor=1.08), run_time=1.2)
        self.beat("04c_I", 4.0)
        self.clear_stage()

    # ------------------------------------------------------------------ 5
    def half_core(self):
        self.head("5) ถ้าแกนในได้ผลแค่ครึ่งเดียว")
        c = [-4.4, -0.35, 0]
        sec = section(3.0, c)
        wl = txt("ผนัง 100%", [-4.4, 1.6, 0], WALL_C, 22)
        cl = txt("แกนใน 50%", [-4.4, -2.35, 0], CORE_C, 22)
        self.say("สมมติ (แบบอุดมคติ) แกนในแข็งและแรงเหลือ 50% ของเนื้อตัน")
        self.play(FadeIn(sec), FadeIn(wl), FadeIn(cl), run_time=0.8)
        self.play(sec[1].animate.set_fill(CORE_C, 0.4), run_time=0.8)

        t1 = txt("ดึง (ตามพื้นที่ A)", [2.0, 1.65, 0], S_C, 25)
        e1 = MathTex("0.36", "+", r"0.64 \times 0.5", "=", "0.68", font_size=48).move_to([2.0, 0.85, 0])
        t2 = txt("ดัด (ตาม I)", [2.0, -0.25, 0], TORQUE, 25)
        e2 = MathTex("0.59", "+", r"0.41 \times 0.5", "=", "0.80", font_size=48).move_to([2.0, -1.05, 0])
        for e in (e1, e2):
            e[0].set_color(WALL_C)
            e[2].set_color(CORE_C)
            e[4].set_color(Y_C)
        note = txt("เทียบกับแท่งตัน = 1.00", [2.0, -2.35, 0], GRAYTXT, 21)
        self.play(FadeIn(t1), FadeIn(e1[0]), Indicate(sec[0], color=WHITE, scale_factor=1.05), run_time=1.2)
        self.play(FadeIn(e1[1:]), Indicate(sec[1], color=WHITE, scale_factor=1.08),
                  FadeIn(note), run_time=1.3)
        self.beat("05a_tension", 2.5)
        self.play(FadeIn(t2), FadeIn(e2[0]), Indicate(sec[0], color=WHITE, scale_factor=1.05), run_time=1.2)
        self.play(FadeIn(e2[1:]), Indicate(sec[1], color=WHITE, scale_factor=1.08), run_time=1.3)
        self.say("ดัดเหลือราว 80%: ผิวนอกเริ่มครากก่อน คิดแบบยืดหยุ่นเชิงเส้น", OK)
        self.beat("05b_bend", 4.0)

        self.play(FadeOut(t1, e1, t2, e2, note), run_time=0.5)
        base, H = -2.4, 3.6

        def bar(x, v, col):
            r = Rectangle(width=0.9, height=H * v, stroke_width=0).set_fill(col, 0.9)
            r.move_to([x, base + H * v / 2, 0])
            n = txt(f"{round(v * 100)}%", [x, base + H * v + 0.28, 0], WHITE, 24)
            return r, n

        def pair(x0, vt, vb, label):
            r1, n1 = bar(x0, vt, S_C)
            r2, n2 = bar(x0 + 1.15, vb, TORQUE)
            k1 = txt("ดึง", [x0, base - 0.3, 0], S_C, 21)
            k2 = txt("ดัด", [x0 + 1.15, base - 0.3, 0], TORQUE, 21)
            lb = txt(label, [x0 + 0.575, base - 0.8, 0], GRAYTXT, 21)
            return VGroup(r1, r2), VGroup(n1, n2, k1, k2, lb)

        axis = Line([-1.2, base, 0], [6.0, base, 0], stroke_width=2, color=GRAYTXT)
        b1, l1 = pair(-0.3, 0.68, 0.80, "แกนใน 50%")
        b2, l2 = pair(3.5, 0.36, 0.59, "ไม่มีแกนใน (กลวง)")
        self.say("แรงที่รับได้ เทียบกับแท่งตัน")
        self.play(Create(axis), *[GrowFromEdge(r, DOWN) for r in b1], FadeIn(l1), run_time=1.2)
        self.beat("05c_chart50", 2.5)
        self.say("เอาแกนในออกหมด: ดึงเหลือ 36% แต่ดัดยังเหลือ 59%", WARN)
        empty = sec[1].animate.set_fill(opacity=0.0)
        cl2 = txt("กลวง", [-4.4, -2.35, 0], GRAYTXT, 22)
        self.play(empty, ReplacementTransform(cl, cl2),
                  *[GrowFromEdge(r, DOWN) for r in b2], FadeIn(l2), run_time=1.4)
        self.beat("05d_chart0", 5.0)
        self.clear_stage()

    # ------------------------------------------------------------------ 6
    def conclusion(self):
        self.head("สรุปสำหรับการทดสอบที่บ้าน")
        l1 = txt("ทดสอบดัด: ผิวนอกแบกงานส่วนใหญ่ infill ผิดพลาดจึงถูกบังไปมาก", [0, 1.7, 0], TORQUE, 28, 12.5)
        l2 = txt("ทดสอบดึง: ทุกพื้นที่นับเท่ากัน infill ผิดพลาดเห็นชัด", [0, 0.6, 0], S_C, 28, 12.5)
        l3 = txt("อยากรู้ว่า infill ช่วยแค่ไหน ให้ทดสอบดึง", [0, -0.6, 0], OK, 32, 12.5)
        c1 = txt("ข้อจำกัด: \"infill 50% = แกนในได้ผล 50%\" เป็นการสมมติให้คิดง่าย", [0, -2.0, 0], GRAYTXT, 22, 12.5)
        c2 = txt("ลายตาราง (grid) ที่พิมพ์จริง ความแข็งและความแรงขึ้นกับทิศที่ดึงหรือดัด", [0, -2.6, 0], GRAYTXT, 22, 12.5)
        self.play(FadeIn(l1, shift=UP * 0.2), run_time=0.8)
        self.beat("06a", 3.0)
        self.play(FadeIn(l2, shift=UP * 0.2), run_time=0.8)
        self.beat("06b", 3.0)
        self.play(FadeIn(l3, shift=UP * 0.2), run_time=0.8)
        self.play(FadeIn(c1), FadeIn(c2), run_time=0.8)
        self.beat("06c", 6.0)
