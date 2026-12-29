"""Fusing-anneal of printed ABS at 140-160 C. Scenes N1, N4, N5, N7 leave room for 3D footage composited afterwards."""
from manim import *
import numpy as np
from abs_anneal import Lesson, T, ABS_C, HOT, SAND, METAL, GRAYTXT, WARN, OK
from mlib import title, caption_top

# clip second -> clock hour (same map as the 3D footage), oven programme and lagging salt core (time constant 40 min)
HRS = np.arange(0, 12.02, 0.02)
OVEN = np.array([25 + 60 * h if h < 2.25 else 160 if h < 5.6 else 25 + 135 * np.exp(-(h - 5.6) / 2) for h in HRS])
CORE = np.full_like(HRS, 25.0)
for _i in range(1, len(HRS)):
    CORE[_i] = CORE[_i - 1] + (OVEN[_i] - CORE[_i - 1]) * 0.02 / (40 / 60)


def sec2h(t):
    return float(np.interp(t, [4, 13, 18, 26, 36], [0, 2.25, 3.6, 5.6, 12]))


class Timed(Lesson):
    """Cues at fixed clip seconds so the text matches the 3D footage."""

    def start(self, s):
        self.head = title(s, size=32)
        self.add(self.head)

    now = 0.0

    def play(self, *anims, **kw):
        # Scene.wait() also ends up here, as a Wait animation
        super().play(*anims, **kw)
        self.now += kw.get("run_time") or max(a.run_time for a in anims)

    def until(self, t):
        d = round((t - self.now) * 25) / 25
        if d > 0.05:
            self.wait(d)

    def cue(self, t, s, *anims, color=WHITE):
        self.until(t)
        new = caption_top(s, color=color, size=26)
        if self.cap is not None:
            self.play(FadeOut(self.cap), run_time=0.2)
        self.cap = new
        self.play(FadeIn(new), *anims, run_time=0.4)


class N1_Weak(Timed):
    def construct(self):
        self.start("ทำไมชิ้นพิมพ์อ่อนในแกน Z")
        self.cue(0.3, "พินยึดจากระบบดันงาน H2C ลองพิมพ์แบบตั้งขึ้น")
        z = VGroup(Arrow([3, -2.6, 0], [3, 0.6, 0], buff=0, color=YELLOW), T("แกน Z", 26, YELLOW).move_to([3.9, -0.4, 0]))
        self.cue(4.6, "ในชั้นเดียวกัน เส้นพลาสติกยาวต่อเนื่อง แต่ระหว่างชั้นแค่แปะติดกัน", FadeIn(z))
        self.cue(9, "ถ้าดึงตามแกน Z แรงทั้งหมดจะไปลงที่รอยต่อระหว่างชั้น", color=WARN)
        lab = T("แยกตรงรอยชั้น", 26, WARN).move_to([-3.2, -1.5, 0])
        arr = Arrow([-1.9, -1.5, 0], [-0.5, -1.5, 0], buff=0, color=WARN)
        self.until(12)
        self.play(FadeIn(lab), GrowArrow(arr), run_time=0.4)
        self.cue(14.5, "เราจะทำให้รอยต่อนี้หลอมเข้าหากัน")
        self.until(20)


class N2_Fuse(Lesson):
    def construct(self):
        self.heading("เกิดอะไรขึ้นที่รอยต่อเมื่ออบ")
        p, tmp = ValueTracker(0), ValueTracker(25)
        y0 = -0.75
        up = Rectangle(width=9, height=2.1, stroke_width=0, fill_color="#0D3B5C", fill_opacity=1).move_to([-1.6, y0 + 1.05, 0])
        dn = Rectangle(width=9, height=2.1, stroke_width=0, fill_color="#16324A", fill_opacity=1).move_to([-1.6, y0 - 1.05, 0])
        seam = always_redraw(lambda: Line([-6.1, y0, 0], [2.9, y0, 0], color=WHITE, stroke_width=3,
                                          stroke_opacity=1 - 0.9 * p.get_value()))
        voids = always_redraw(lambda: VGroup(*[Ellipse(width=0.75 * (1 - 0.85 * p.get_value()), height=0.34 * (1 - 0.85 * p.get_value()),
                                                       color=BLACK, fill_color=BLACK, fill_opacity=1, stroke_color=GRAYTXT, stroke_width=2)
                                               .move_to([x, y0, 0]) for x in (-5.1, -2.75, -0.4, 1.95)]))
        rng = np.random.default_rng(4)
        spec = [(x, s, rng.uniform(0, 6), rng.uniform(0.12, 0.2)) for s in (1, -1) for x in np.linspace(-5.6, 2.4, 9)]

        def chains():
            q, g = p.get_value(), VGroup()
            for x, s, ph, amp in spec:
                v = np.linspace(0, 1, 26)
                y = y0 + s * (0.3 - 1.25 * q + (1.45 + 1.25 * q) * v)
                xs = x + amp * np.sin(9 * v + ph) + amp * 0.6 * np.sin(17 * v + 2 * ph)
                g.add(VMobject(color="#4FC3F7" if s > 0 else "#FFB74D", stroke_width=4)
                      .set_points_smoothly([[a, b, 0] for a, b in zip(xs, y)]))
            return g
        ch = always_redraw(chains)
        l1, l2 = T("ชั้นบน", 24, "#4FC3F7").move_to([4.0, 0.5, 0]), T("ชั้นล่าง", 24, "#FFB74D").move_to([4.0, -2.0, 0])
        l3 = T("รอยต่อ", 24).move_to([4.0, y0, 0])
        num = always_redraw(lambda: T(f"{tmp.get_value():.0f} °C", 40, HOT if tmp.get_value() > 105 else ABS_C).move_to([5.7, 1.5, 0]))
        self.play(FadeIn(up), FadeIn(dn), FadeIn(voids), FadeIn(seam), FadeIn(ch), FadeIn(num), FadeIn(l1), FadeIn(l2), FadeIn(l3), run_time=0.8)
        self.say("เส้นสีคือสายโมเลกุลยาวๆ ของ ABS ช่องดำคือโพรงระหว่างเส้นที่พิมพ์")
        self.say("อบ 80 °C สายยังขยับข้ามชั้นไม่ได้ จึงได้แค่คลายแรงค้าง", tmp.animate.set_value(80), rt=1.5, color=WARN)
        self.say("เลย 105 °C (Tg) เนื้อเริ่มเป็นยาง สายเริ่มเลื้อยได้", tmp.animate.set_value(110), p.animate.set_value(0.12), rt=1.5)
        self.say("ที่ 140–160 °C สายเลื้อยข้ามรอยต่อไปพันกัน และโพรงเล็กลง", tmp.animate.set_value(160), p.animate.set_value(1), rt=5, hold=3)
        self.say("ABS ไม่ได้เรียงตัวเป็นระเบียบ มันแข็งขึ้นเพราะสายพันกันข้ามชั้น", color=OK, hold=3.4)

        self.heading("แข็งขึ้นแค่ไหน: ผลดึงแยกชั้นในงานวิจัย")
        base = Line([-5.6, -2.3, 0], [5.6, -2.3, 0], color=GRAYTXT, stroke_width=3)
        self.play(Create(base), run_time=0.4)
        k = 3.6 / 40
        for x, v, s, col, lab in ((-4.2, 21.07, "21", GRAYTXT, "ไม่อบ"), (-1.4, 20.57, "21", ABS_C, "อบ 120 °C"), (1.4, 34.22, "34", OK, "อบ 160 °C")):
            b = Rectangle(width=1.5, height=v * k, stroke_width=0, fill_color=col, fill_opacity=0.9).move_to([x, -2.3, 0], aligned_edge=DOWN)
            self.play(GrowFromEdge(b, DOWN), FadeIn(T(lab, 24).move_to([x, -2.65, 0])), run_time=0.7)
            self.play(FadeIn(T(s + " MPa", 26, col).next_to(b, UP, buff=0.12)), run_time=0.3)
        full = DashedLine([-5.6, -2.3 + 40 * k, 0], [3.0, -2.3 + 40 * k, 0], color=YELLOW, stroke_width=3)
        self.play(Create(full), FadeIn(T("เนื้อ ABS เต็ม ราว 40", 24, YELLOW).move_to([4.8, -2.3 + 40 * k, 0])), run_time=0.6)
        self.say("120 °C นาน 2 ชั่วโมงยังไม่ช่วย ต้องไปถึง 140–160 °C")
        g1 = T("เป้า 1: Z ดีขึ้น", 24, ABS_C).move_to([4.8, 0.2, 0])
        g1b = T("ลอง 140 °C เสี่ยงน้อย", 22, GRAYTXT).move_to([4.8, -0.2, 0])
        g2 = T("เป้า 2: ใกล้เนื้อเต็ม", 24, OK).move_to([4.8, -1.0, 0])
        g2b = T("160 °C เสี่ยงเสียรูปสุด", 22, GRAYTXT).move_to([4.8, -1.4, 0])
        self.say("สองเป้าหมายของคุณใช้วิธีเดียวกัน ต่างกันที่อุณหภูมิ", FadeIn(g1), FadeIn(g1b), FadeIn(g2), FadeIn(g2b), hold=4)
        self.say("แต่ที่อุณหภูมินี้ชิ้นนิ่ม ต้องมีอะไรพยุงรอบด้าน เราใช้เกลือป่น", color=WARN, hold=3)


class N3_Shop(Lesson):
    def page(self, head, rows, foot):
        self.heading(head)
        self.say(foot, hold=0.2)
        for i, (a, b) in enumerate(rows):
            y = 1.75 - i * 0.8
            dot = Circle(radius=0.2, color=OK, stroke_width=3).move_to([-6.2, y, 0])
            n = T(str(i + 1), 20, OK).move_to(dot)
            t1 = T(a, 26).move_to([-5.7, y, 0], aligned_edge=LEFT)
            t2 = T(b, 23, GRAYTXT).move_to([0.3, y, 0], aligned_edge=LEFT)
            self.play(FadeIn(dot), FadeIn(n), FadeIn(t1, shift=RIGHT * 0.2), FadeIn(t2), run_time=0.45)
            self.wait(1.9)
        self.wait(2)

    def construct(self):
        self.page("ของที่ต้องซื้อ", [
            ("เกลือป่นละเอียด 2 kg", "อัดรอบชิ้น พยุงไม่ให้เสียรูป"),
            ("กล่องโลหะ ราว 15×10×8 cm", "ใส่เกลือกับชิ้นงาน ห้ามใช้พลาสติก"),
            ("เครื่องวัดอุณหภูมิ Type K 2 หัว", "หัวหนึ่งวัดลมในตู้ อีกหัวฝังในเกลือ"),
            ("ถุงมือกันความร้อน", "กล่องร้อน 160 °C และหนัก"),
            ("แปรงขนอ่อน", "ปัดเกลือออกจากชิ้น"),
            ("หน้ากากกรองไอสารอินทรีย์", "กันไอสไตรีนตอนเปิดตู้")], "ซื้อ 6 อย่างนี้ เกลือยิ่งละเอียด ผิวชิ้นยิ่งเรียบ")
        self.page("ของที่มีอยู่แล้ว หรือหาในบ้านได้", [
            ("เส้น ABS ราว 25 g", "พิมพ์พินทดสอบ 9 ตัว infill 100%"),
            ("ตู้อบลมร้อน 160 °C", "ห้ามใช้ทำอาหารอีก"),
            ("พัดลมดูดอากาศ", "ตั้งตู้ในที่ระบายอากาศออกนอกห้อง"),
            ("เวอร์เนียร์", "วัดก่อนและหลังอบ"),
            ("ปากกาจับ ถัง น้ำ ตาชั่งแขวน", "ทดสอบว่าหักที่กี่กิโล")], "เช็กของพวกนี้ก่อนเริ่ม")


class N4_Pack(Timed):
    def construct(self):
        self.start("ขั้น 1: ฝังชิ้นในเกลือ")
        self.cue(0.3, "ไล่ความชื้นเกลือก่อน 120 °C 1 ชั่วโมง แล้วปล่อยให้เย็น")
        self.cue(4, "เทเกลือรองก้นหนาราว 3 cm เคาะกล่องให้แน่น เกลี่ยให้เรียบ")
        dist = T("เว้นห่างกันและห่างผนังราว 1 cm", 23, YELLOW).move_to([0, -3.55, 0])
        self.cue(9, "วางพินทดสอบนอนราบบนเกลือ (ภาพผ่ากล่องให้เห็นข้างใน)", FadeIn(dist))
        l = VGroup(T("หัววัด", 21, YELLOW).move_to([2.5, 2.28, 0]))
        self.cue(14.5, "ปักหัววัดให้ปลายอยู่ข้างชิ้น นี่คืออุณหภูมิจริงที่ชิ้นได้รับ", FadeOut(dist), FadeIn(l))
        self.cue(19, "เทเกลือกลบทีละชั้น เคาะแน่นทุกชั้น ให้เกลืออัดทุกด้าน")
        self.cue(27, "ท่วมชิ้นอย่างน้อย 3 cm ถ้าเกลือหลวม ชิ้นจะไหลไปตามช่องว่าง", color=WARN)
        self.cue(33, "ปิดฝาหรือหุ้มฟอยล์ เจาะรูให้สายหัววัดออก", FadeOut(l))
        self.until(40)


class N5_Heat(Timed):
    def construct(self):
        self.start("ขั้น 2: อบ โดยดูอุณหภูมิในเกลือ")
        ck = ValueTracker(0)
        ck.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(ck)
        X, Y = lambda h: 1.4 + h / 12 * 5.0, lambda c: -2.4 + c / 180 * 4.2
        ax = VGroup(Line([1.4, -2.4, 0], [6.5, -2.4, 0], color=GRAYTXT), Line([1.4, -2.4, 0], [1.4, 1.9, 0], color=GRAYTXT))
        ticks = VGroup(*[T(str(c), 19, GRAYTXT).move_to([1.0, Y(c), 0]) for c in (25, 105, 160)],
                       *[T(str(h), 19, GRAYTXT).move_to([X(h), -2.65, 0]) for h in (0, 3, 6, 9, 12)],
                       T("ชั่วโมง", 19, GRAYTXT).move_to([X(10.5), -2.98, 0]), T("°C", 19, GRAYTXT).move_to([1.0, 1.85, 0]))
        tg = DashedLine([1.4, Y(105), 0], [6.5, Y(105), 0], color=WARN, stroke_width=2)

        def curve(arr, col):
            def f():
                h = sec2h(ck.get_value())
                n = max(2, int(h / 0.02) + 1)
                idx = np.unique(np.linspace(0, n - 1, min(n, 70)).astype(int))
                return VMobject(color=col, stroke_width=5).set_points_as_corners([[X(HRS[i]), Y(arr[i]), 0] for i in idx])
            return always_redraw(f)
        cur = lambda arr: float(np.interp(sec2h(ck.get_value()), HRS, arr))
        n1 = always_redraw(lambda: T(f"ลมในตู้ {cur(OVEN):.0f} °C", 28, HOT).move_to([-5.0, -2.3, 0]))
        n2 = always_redraw(lambda: T(f"ในเกลือ {cur(CORE):.0f} °C", 28, YELLOW).move_to([-1.9, -2.3, 0]))
        self.add(n1, n2)
        self.cue(0.2, "เส้นแดงคือลมในตู้ เส้นเหลืองคือเกลือข้างชิ้นงาน", FadeIn(ax), FadeIn(ticks), Create(tg))
        self.add(curve(OVEN, HOT), curve(CORE, YELLOW))
        self.cue(4, "ใส่ตั้งแต่ตู้เย็น แล้วขึ้นราว 60 °C ต่อชั่วโมง")
        self.cue(9, "เกลือร้อนตามช้ามาก ตู้ถึงแล้วไม่ได้แปลว่าชิ้นถึง", color=WARN)
        self.cue(13.3, "ตู้ถึงเป้าแล้ว แต่ในเกลือยังขาดอยู่เกือบ 40 °C รอต่อ")
        self.cue(18, "ในเกลือถึงเป้าลบ 5 °C แล้วจึงเริ่มจับเวลา 2 ชั่วโมง", color=OK)
        self.cue(22.3, "อย่าให้เกิน 165 °C เพราะที่ 180 °C ในงานวิจัยชิ้นเสียรูป", color=WARN)
        self.cue(26, "ปิดไฟ ไม่เปิดประตู ปล่อยเย็นในเกลือจนต่ำกว่า 50 °C")
        self.cue(32, "ตอนชิ้นยังนิ่ม ห้ามขยับกล่อง เกลือคือแม่พิมพ์ของมัน")
        note = T("เวลาในกราฟเป็นค่ากะ ให้เชื่อหัววัด", 20, GRAYTXT).move_to([4.0, 2.2, 0])
        self.until(37)
        self.play(FadeIn(note), run_time=0.4)
        self.until(40)


class N6_After(Lesson):
    def construct(self):
        self.heading("ขั้น 3: เอาออกแล้วตรวจ")
        rows = [("เทเกลือออก ปัดด้วยแปรง", "เกลือที่ติดผิวล้างน้ำออกได้"),
                ("เป่าและผึ่งให้แห้งสนิท", "เช็ดกล่องกับตู้ด้วย เกลือทำให้เหล็กเป็นสนิม"),
                ("วัดขนาดซ้ำทุกจุดเดิม", "เส้นผ่านศูนย์กลาง ความยาว และความตรง"),
                ("แต่งให้สวมได้", "ขัดพิน หรือคว้านรู 8 mm หลังอบ"),
                ("จดค่าที่หดหรือบวม", "ใช้เผื่อขนาดตอนพิมพ์รอบหน้า")]
        self.say("อบแบบนี้ขนาดเปลี่ยนได้ ชิ้นที่ต้องสวมกันจึงต้องวัดใหม่ทุกครั้ง", color=WARN, hold=0.8)
        for i, (a, b) in enumerate(rows):
            y = 1.6 - i * 0.9
            self.play(FadeIn(T(str(i + 1), 30, OK).move_to([-6.1, y, 0])), FadeIn(T(a, 27).move_to([-5.6, y, 0], aligned_edge=LEFT)),
                      FadeIn(T(b, 23, GRAYTXT).move_to([-0.2, y, 0], aligned_edge=LEFT)), run_time=0.5)
            self.wait(2.1)
        self.wait(2)


class N7_Test(Timed):
    def construct(self):
        self.start("ขั้น 4: ทดสอบว่าแข็งขึ้นจริงไหม")
        self.cue(0.3, "จับหัวพินให้แน่น แขวนถังผ่านร่องลิ่มของพิน")
        self.cue(6, "ค่อยๆ เติมน้ำจนพินหัก แล้วชั่งถังพร้อมน้ำ")
        t = VGroup(T("ระยะแขวนต้องเท่ากันทุกตัว", 24, YELLOW), T("พินตั้งแบบไม่อบ คาดว่าหักราว 6 kg", 24),
                   T("(คำนวณจากสเปก Bambu ABS)", 20, GRAYTXT)).arrange(DOWN, buff=0.25, aligned_edge=LEFT).scale(0.92).move_to([4.6, 0.3, 0])
        self.until(9)
        self.play(FadeIn(t), run_time=0.4)
        self.cue(12.5, "ใส่แว่นกันเศษ และวางของรองใต้ถัง", color=WARN)
        self.cue(17.6, "หักแล้วจดน้ำหนัก ตัวไหนรับได้มากกว่า คือรอยชั้นติดกันดีกว่า")
        self.until(26)


class N8_Plan(Lesson):
    def construct(self):
        self.heading("แผนทดลอง: พิน 9 ตัว พิมพ์ตั้งทั้งหมด")
        xs = (-4.7, -1.2, 1.7, 4.8)
        head = ("กลุ่ม", "จำนวน", "ในเกลือ", "ได้รู้อะไร")
        rows = [("A ไม่อบ", "3 ตัว", "-", "ค่าเริ่มต้น", GRAYTXT), ("B เป้า 1", "3 ตัว", "140 °C 2 ชม.", "Z ดีขึ้นไหม", ABS_C),
                ("C เป้า 2", "3 ตัว", "160 °C 2 ชม.", "ใกล้เนื้อเต็มไหม", OK)]
        self.play(*[FadeIn(T(s, 24, YELLOW).move_to([x, 1.7, 0])) for x, s in zip(xs, head)],
                  Create(Line([-6.3, 1.35, 0], [6.4, 1.35, 0], color=GRAYTXT, stroke_width=2)), run_time=0.6)
        for i, r in enumerate(rows):
            self.play(*[FadeIn(T(s, 25, r[4] if j == 0 else WHITE).move_to([x, 0.85 - i * 0.8, 0])) for j, (x, s) in enumerate(zip(xs, r))], run_time=0.5)
            self.wait(1.2)
        self.say("ทำ B ก่อน ถ้ารูปทรงยังดี ค่อยขึ้นไปทำ C", hold=3)
        x = T("พิมพ์ตั้งเฉพาะตัวทดสอบ เพื่อวัดแรงยึดระหว่างชั้น", 25, WARN).move_to([0, -1.75, 0])
        x2 = T("พินใช้งานจริงยังพิมพ์นอน ให้แรงวิ่งตามเส้นพลาสติก", 25, WARN).move_to([0, -2.3, 0])
        self.play(FadeIn(x), FadeIn(x2), run_time=0.5)
        self.wait(4.5)
        self.heading("จำสั้นๆ")
        for i, s in enumerate(("อัดเกลือแห้งให้แน่นทุกด้าน", "เริ่มจับเวลาเมื่อในเกลือถึงเป้า ไม่ใช่ตู้", "140 °C ก่อน แล้วค่อย 160 °C", "เย็นในเกลือจนต่ำกว่า 50 °C",
                               "วัดขนาด แต่ง แล้วทดสอบเทียบกับตัวไม่อบ")):
            self.play(FadeIn(VGroup(T(str(i + 1), 30, OK), T(s, 29)).arrange(RIGHT, buff=0.4).move_to([-4.2, 1.8 - i * 0.85, 0], aligned_edge=LEFT), shift=RIGHT * 0.2), run_time=0.45)
            self.wait(1.5)
        self.wait(4)
