from manim import *
import math

# ==============================================================================
# PURE PYTHON LINEAR ALGEBRA HELPERS
# ==============================================================================

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def norm(v):
    return math.sqrt(dot(v, v))

def scalar_mul(c, v):
    return [c * x for x in v]

def add_vec(a, b):
    return [x + y for x, y in zip(a, b)]

def sub_vec(a, b):
    return [x - y for x, y in zip(a, b)]

def proj(u, v):
    d_vv = dot(v, v)
    if abs(d_vv) < 1e-9:
        return [0, 0, 0]
    return scalar_mul(dot(u, v) / d_vv, v)

# ==============================================================================
# MANIM SCENE
# ==============================================================================

class QRAndDiagonalization(ThreeDScene):
    def construct(self):
        # 1. INITIAL DATA
        a1_val = [2, 1, 1]
        a2_val = [1, 2, 1]
        a3_val = [1, 1, 2]
        
        q1_val = scalar_mul(1/norm(a1_val), a1_val)
        
        u2_val = sub_vec(a2_val, proj(a2_val, q1_val))
        q2_val = scalar_mul(1/norm(u2_val), u2_val)
        
        u3_val = sub_vec(sub_vec(a3_val, proj(a3_val, q1_val)), proj(a3_val, q2_val))
        q3_val = scalar_mul(1/norm(u3_val), u3_val)

        # ---------------------------------------------------------
        # SUBTITLE SYSTEM 
        # ---------------------------------------------------------
        current_sub = VGroup()
        
        def update_sub(text_str):
            nonlocal current_sub
            if current_sub in self.mobjects:
                self.remove(current_sub)
            
            text = Text(text_str, font_size=24, color=WHITE)
            bg = BackgroundRectangle(text, color=BLACK, fill_opacity=0.8, buff=0.2)
            current_sub = VGroup(bg, text).to_edge(DOWN, buff=0.2)
            self.add_fixed_in_frame_mobjects(current_sub)

        def subtle_pause(duration=3, focus=None):
            if focus is not None:
                effect_time = min(1.2, duration * 0.4)
                self.play(
                    focus.animate.set_color(YELLOW).scale(1.03),
                    run_time=effect_time,
                    rate_func=there_and_back
                )
                self.wait(duration - effect_time)
            else:
                self.wait(duration)

        # ---------------------------------------------------------
        # FIX: BILLBOARDING & TEXT OUTLINE CHO NHÃN 3D
        # ---------------------------------------------------------
        def get_3d_label(tex, pos, color=WHITE, font_size=42):
            lbl = MathTex(tex, color=color, font_size=font_size, background_stroke_width=3, background_stroke_color=BLACK)
            
            def face_camera(mob):
                new_mob = MathTex(tex, color=color, font_size=font_size, background_stroke_width=3, background_stroke_color=BLACK)
                new_mob.rotate(self.camera.get_phi(), axis=RIGHT)
                new_mob.rotate(self.camera.get_theta() + PI/2, axis=OUT)
                new_mob.move_to(pos)
                mob.become(new_mob)
                
            lbl.add_updater(face_camera)
            return lbl

        # ---------------------------------------------------------
        # PART A: INTRODUCTION -> TRANSITION TO 3D
        # ---------------------------------------------------------
        title = Text("QR Decomposition & Diagonalization", font_size=40).to_edge(UP)
        self.add_fixed_in_frame_mobjects(title)
        
        a_matrix = Matrix([[2, 1, 1], [1, 2, 1], [1, 1, 2]], 
                          left_bracket="(", right_bracket=")")
        a_label = MathTex("A = ")
        intro_group = VGroup(a_label, a_matrix).arrange(RIGHT).center()
        self.add_fixed_in_frame_mobjects(intro_group)

        update_sub("Let's consider a 3x3 symmetric matrix A.")
        self.play(Write(title), FadeIn(intro_group))
        subtle_pause(8.0, title)
        
        update_sub("We will extract its column vectors for Gram-Schmidt orthogonalization.")
        
        self.play(
            FadeOut(title),
            intro_group.animate.scale(0.6).to_corner(UL)
        )
        self.wait(0.8)

        # ---------------------------------------------------------
        # PART B: QR DECOMPOSITION
        # ---------------------------------------------------------
        # Hàm hỗ trợ vẽ vector 3D mọc từ gốc mượt mà
        def get_grow_arrow_anim(start, end, color=WHITE):
            # Khởi tạo đối tượng Arrow3D hoàn chỉnh 1 lần duy nhất
            arrow = Arrow3D(start=start, end=end, color=color)
            
            # GrowFromPoint thực hiện matrix transform để scale vector từ điểm start.
            # Đảm bảo vector mọc ra dài dần, mũi tên to dần đều mà không phải dựng lại hình 3D.
            anim = GrowFromPoint(arrow, point=start)
            
            return anim, arrow

        legend = VGroup(
            MathTex("a_k \\text{ (Original)}", color=WHITE),
            MathTex("u_k \\text{ (Orthogonal)}", color=GREEN),
            MathTex("q_k \\text{ (Orthonormal)}", color=YELLOW)
        ).arrange(DOWN, aligned_edge=LEFT).scale(0.6).to_corner(UR)
        
        legend_box = SurroundingRectangle(legend, color=BLACK, fill_opacity=0.7, stroke_color=WHITE, buff=0.2)
        legend_group = VGroup(legend_box, legend)
        
        legend.set_opacity(0)
        legend_box.set_fill(opacity=0)
        legend_box.set_stroke(opacity=0)
        self.add_fixed_in_frame_mobjects(legend_group)

        axes = ThreeDAxes(
            x_range=[-4, 4, 1], 
            y_range=[-4, 4, 1], 
            z_range=[-4, 4, 1],
            x_length=8, 
            y_length=8, 
            z_length=8
        )
        
        self.move_camera(phi=70 * DEGREES, theta=-30 * DEGREES, run_time=2)
        
        self.play(
            Create(axes, run_time=1.5), 
            legend.animate.set_opacity(1),
            legend_box.animate.set_fill(opacity=0.7).set_stroke(opacity=1)
        )

        def draw_vector_step_by_step(vec_val, label_str, col_idx):
            columns = a_matrix.get_columns()
            col_rect = SurroundingRectangle(columns[col_idx], color=YELLOW)
            self.add_fixed_in_frame_mobjects(col_rect)
            self.play(Create(col_rect, run_time=0.5))

            vx, vy, vz = vec_val
            pt_x = [vx, 0, 0]
            pt_y = [0, vy, 0]
            pt_z = [0, 0, vz]      
            pt_xy = [vx, vy, 0]
            pt_xyz = [vx, vy, vz]

            dot_x = Dot3D(pt_x, color=BLUE, radius=0.08)
            dot_y = Dot3D(pt_y, color=BLUE, radius=0.08)
            dot_z = Dot3D(pt_z, color=BLUE, radius=0.08)

            line_x = DashedLine(start=pt_x, end=pt_xy, color=GRAY)
            line_y = DashedLine(start=pt_y, end=pt_xy, color=GRAY)
            
            line_z_up = DashedLine(start=pt_xy, end=pt_xyz, color=GRAY)
            line_z_across = DashedLine(start=pt_z, end=pt_xyz, color=GRAY) 
            
            dot_xyz = Dot3D(pt_xyz, color=WHITE, radius=0.08)

            coord_text = f"({vx:g}, {vy:g}, {vz:g})"
            offset_pos = add_vec(pt_xyz, [0.3, 0.3, 0.2]) 
            coord_label = get_3d_label(coord_text, offset_pos, color=TEAL, font_size=24)

            self.play(FadeIn(dot_x), FadeIn(dot_y), FadeIn(dot_z), run_time=0.5)
            self.play(Create(line_x), Create(line_y), run_time=1)
            
            self.play(
                Create(line_z_up, run_time=2), 
                Create(line_z_across, run_time=2),
                FadeIn(dot_xyz, run_time=2),
                FadeIn(coord_label, run_time=2)
            )

            # TÍCH HỢP HIỆU ỨNG VẼ VECTOR ĐỘNG
            vec_label = get_3d_label(label_str, add_vec(vec_val, [0.3, 0, 0.3]))
            vec_length = norm(vec_val)
            dynamic_run_time = max(1.0, vec_length * 0.8)
            
            grow_anim, vec_arrow = get_grow_arrow_anim(ORIGIN, pt_xyz, color=WHITE)
            
            self.play(
                grow_anim.set_run_time(dynamic_run_time),
                FadeIn(vec_label, run_time=dynamic_run_time)
            )
            # Thêm đối tượng vào scene để duy trì sau update
            self.add(vec_arrow)
            
            self.play(
                FadeOut(dot_x), FadeOut(dot_y), FadeOut(dot_z), 
                FadeOut(line_x), FadeOut(line_y), FadeOut(line_z_up), FadeOut(line_z_across), FadeOut(dot_xyz),
                FadeOut(coord_label), 
                FadeOut(col_rect),
                run_time=0.5
            )
            return vec_arrow, vec_label

        update_sub("Let's construct the vectors from their column coordinates.")
        
        a1, lab_a1 = draw_vector_step_by_step(a1_val, "a_1", 0)
        a2, lab_a2 = draw_vector_step_by_step(a2_val, "a_2", 1)
        a3, lab_a3 = draw_vector_step_by_step(a3_val, "a_3", 2)
        
        self.wait(5.0)

        # Step 1
        update_sub("Step 1: Normalize a1 to obtain the first orthonormal vector q1.")
        
        self.play(
            a2.animate.set_color(DARK_GRAY).set_opacity(0.3), lab_a2.animate.set_color(DARK_GRAY),
            a3.animate.set_color(DARK_GRAY).set_opacity(0.3), lab_a3.animate.set_color(DARK_GRAY)
        )
        
        lab_q1 = get_3d_label("q_1", add_vec(q1_val, [0.3,0,-0.3]), color=YELLOW)
        q1_anim, q1 = get_grow_arrow_anim(ORIGIN, q1_val, color=YELLOW)
        
        # SỬA LỖI TẠI ĐÂY: Thêm animate làm mờ a1 và lab_a1 đồng thời khi q1 xuất hiện
        self.play(
            q1_anim.set_run_time(norm(q1_val) * 0.8), 
            FadeIn(lab_q1, run_time=norm(q1_val) * 0.8),
            a1.animate.set_color(DARK_GRAY).set_opacity(0.2), 
            lab_a1.animate.set_color(DARK_GRAY).set_opacity(0.5)
        )
        self.add(q1)
        subtle_pause(7, q1)

        # Step 2
        update_sub("Step 2: Project a2 onto q1, then subtract to get orthogonal vector u2.")
        
        self.play(
            a2.animate.set_color(WHITE).set_opacity(1), lab_a2.animate.set_color(WHITE)
        )
        
        p_a2_q1 = proj(a2_val, q1_val)
        proj_line2 = DashedLine(start=p_a2_q1, end=a2_val, color=GRAY)
        dist_line2 = norm(sub_vec(a2_val, p_a2_q1))
        self.play(Create(proj_line2, run_time=dist_line2 * 0.8))
        
        lab_u2 = get_3d_label("u_2", add_vec(u2_val, [0.3,0,0.3]), color=GREEN)
        u2_anim, u2 = get_grow_arrow_anim(ORIGIN, u2_val, color=GREEN)
        
        self.play(
            u2_anim.set_run_time(norm(u2_val) * 0.8), 
            FadeIn(lab_u2, run_time=norm(u2_val) * 0.8)
        )
        self.add(u2)
        
        para_line2 = DashedLine(start=u2_val, end=a2_val, color=GRAY) 
        self.play(Create(para_line2))
        self.wait(5)

        update_sub("Normalize u2 to obtain the second orthonormal vector q2.")
        q2 = Arrow3D(start=ORIGIN, end=q2_val, color=YELLOW)
        lab_q2 = get_3d_label("q_2", add_vec(q2_val, [0.3,0,0.3]), color=YELLOW)
        
        self.play(
            ReplacementTransform(u2, q2), # Thu ngắn u2 thành q2
            FadeOut(lab_u2), FadeIn(lab_q2), 
            a2.animate.set_color(DARK_GRAY).set_opacity(0.2), lab_a2.animate.set_color(DARK_GRAY).set_opacity(0.5),
            FadeOut(proj_line2), FadeOut(para_line2)
        )
        self.wait(7)

        # Step 3
        update_sub("Step 3: Consider the 2D subspace plane spanned by q1 and q2.")
        plane_size = 6
        plane_offset = plane_size / 2
        
        plane = Polygon(
            ORIGIN, 
            scalar_mul(plane_size, q1_val), 
            add_vec(scalar_mul(plane_size, q1_val), scalar_mul(plane_size, q2_val)), 
            scalar_mul(plane_size, q2_val),
            fill_opacity=0.4, color=TEAL, stroke_width=1, stroke_color=WHITE, shade_in_3d=True
        ).shift(scalar_mul(-plane_offset, add_vec(q1_val, q2_val)))
        
        self.play(FadeIn(plane))
        subtle_pause(5, plane)
        
        # Step 4
        update_sub("Project a3 onto this plane and subtract it to isolate u3.")
        
        self.play(
            a3.animate.set_color(WHITE).set_opacity(1), lab_a3.animate.set_color(WHITE)
        )
        
        p_a3_plane = add_vec(proj(a3_val, q1_val), proj(a3_val, q2_val))
        proj_line3 = DashedLine(start=p_a3_plane, end=a3_val, color=GRAY)
        self.play(Create(proj_line3))
        
        lab_u3 = get_3d_label("u_3", add_vec(u3_val, [0.3,0,0.3]), color=GREEN)
        u3_anim, u3 = get_grow_arrow_anim(ORIGIN, u3_val, color=GREEN)
        
        self.play(
            u3_anim.set_run_time(norm(u3_val) * 0.8), 
            FadeIn(lab_u3, run_time=norm(u3_val) * 0.8)
        )
        self.add(u3)
        
        para_line3 = DashedLine(start=u3_val, end=a3_val, color=GRAY) 
        self.play(Create(para_line3))
        self.wait(5)

        update_sub("Finally, normalize u3 to get q3.")
        q3 = Arrow3D(start=ORIGIN, end=q3_val, color=YELLOW)
        lab_q3 = get_3d_label("q_3", add_vec(q3_val, [0.4,0,0.4]), color=YELLOW)
        
        self.play(
            ReplacementTransform(u3, q3), 
            FadeOut(lab_u3), FadeIn(lab_q3),
            a3.animate.set_color(DARK_GRAY).set_opacity(0.2), lab_a3.animate.set_color(DARK_GRAY).set_opacity(0.5),
            FadeOut(proj_line3), FadeOut(para_line3), FadeOut(plane)
        )
        
        update_sub("These three vectors (q1, q2, q3) form the orthogonal matrix Q.")

        self.move_camera(
            phi=60 * DEGREES, 
            theta=15 * DEGREES, 
            run_time=6
        )
        self.wait(2)
        
        self.play(*[FadeOut(m) for m in self.mobjects if m != current_sub])

       # ---------------------------------------------------------
        # PART C: DETAILED DIAGONALIZATION 
        # ---------------------------------------------------------
        self.set_camera_orientation(phi=0, theta=-90 * DEGREES) 
        
        diag_title = Text("Diagonalization Process", color=WHITE).to_edge(UP)
        self.play(Write(diag_title))

        update_sub("First, we find eigenvalues by solving the characteristic equation.")
        eq1 = MathTex(r"\det(A - \lambda I) = 0", font_size=48).shift(UP*1.5)
        self.play(Write(eq1))
        subtle_pause(4, eq1)

        update_sub("We subtract lambda along the main diagonal of matrix A.")
        eq2 = MathTex(r"\begin{vmatrix} 2-\lambda & 1 & 1 \\ 1 & 2-\lambda & 1 \\ 1 & 1 & 2-\lambda \end{vmatrix} = 0", font_size=42).shift(UP*1.5)
        self.play(ReplacementTransform(eq1, eq2))
        self.wait(4)

        update_sub("Expanding and simplifying the determinant...")
        eq4 = MathTex(r"(2-\lambda)^3 - 3(2-\lambda) + 2 = 0", font_size=42).shift(UP*1.5)
        self.play(ReplacementTransform(eq2, eq4))
        self.wait(4)

        update_sub("...which factors beautifully into roots.")
        eq5 = MathTex(r"-(\lambda - 4)(\lambda - 1)^2 = 0", font_size=48).shift(UP*1.5)
        self.play(ReplacementTransform(eq4, eq5))
        self.wait(4)

        update_sub("Yielding our three eigenvalues.")
        # Phân tách mảng MathTex để dễ dàng trích xuất chính xác các con số bay vào D
        eq_lambda = MathTex(
            r"\lambda_1 = ", "4", r", \quad \lambda_2 = ", "1", r", \quad \lambda_3 = ", "1",
            font_size=42, color=YELLOW
        ).shift(UP*1.5)
        
        self.play(ReplacementTransform(eq5, eq_lambda))
        self.wait(4.5)
        self.play(eq_lambda.animate.next_to(diag_title, DOWN, buff=0.5))

        update_sub("Substitute each eigenvalue into (A - \lambda I)v = 0 to find eigenvectors.")
        
        # Định nghĩa các vector riêng độc lập bằng Matrix object để đồng bộ cấu trúc với P
        v1_label = MathTex(r"v_1 = ")
        v1_vec = Matrix([[1], [1], [1]], left_bracket="(", right_bracket=")")
        v1_group = VGroup(v1_label, v1_vec).arrange(RIGHT)

        v2_label = MathTex(r"v_2 = ")
        v2_vec = Matrix([[-1], [1], [0]], left_bracket="(", right_bracket=")")
        v2_group = VGroup(v2_label, v2_vec).arrange(RIGHT)

        v3_label = MathTex(r"v_3 = ")
        v3_vec = Matrix([[-1], [0], [1]], left_bracket="(", right_bracket=")")
        v3_group = VGroup(v3_label, v3_vec).arrange(RIGHT)

        vecs_group = VGroup(v1_group, v2_group, v3_group).arrange(RIGHT, buff=0.8).center().shift(UP*0.3)
        
        self.play(FadeIn(vecs_group, shift=UP))
        self.wait(6)

        update_sub("Matrix P is formed by eigenvectors, and D contains eigenvalues.")
        
        # Khởi tạo P và D
        p_mat = Matrix([[1, -1, -1], [1, 1, 0], [1, 0, 1]], left_bracket="(", right_bracket=")")
        p_group = VGroup(MathTex("P = "), p_mat).arrange(RIGHT) 

        d_mat = Matrix([[4, 0, 0], [0, 1, 0], [0, 0, 1]], left_bracket="(", right_bracket=")")
        d_group = VGroup(MathTex("D = "), d_mat).arrange(RIGHT)
        
        matrices_group = VGroup(p_group, d_group).arrange(RIGHT, buff=1.0).shift(DOWN*2)
        
        # Ẩn hoàn toàn các con số bên trong, chỉ giữ lại dấu ngoặc
        p_mat.get_entries().set_opacity(0)
        d_mat.get_entries().set_opacity(0)

        self.play(
            FadeIn(p_group[0]), FadeIn(p_mat.get_brackets()),
            FadeIn(d_group[0]), FadeIn(d_mat.get_brackets())
        )
        self.wait(4.5)

        # ---------------------------------------------------------
        # HIỆU ỨNG: VECTOR RIÊNG BAY VÀO MA TRẬN P
        # ---------------------------------------------------------
        update_sub("Eigenvectors fly in to become the columns of matrix P.")
        self.play(
            ReplacementTransform(v1_vec.get_entries(), p_mat.get_columns()[0].set_opacity(1)),
            ReplacementTransform(v2_vec.get_entries(), p_mat.get_columns()[1].set_opacity(1)),
            ReplacementTransform(v3_vec.get_entries(), p_mat.get_columns()[2].set_opacity(1)),
            FadeOut(v1_vec.get_brackets(), v2_vec.get_brackets(), v3_vec.get_brackets()),
            FadeOut(v1_label, v2_label, v3_label),
            run_time=3
        )
        self.wait(3)

        # ---------------------------------------------------------
        # HIỆU ỨNG: TRỊ RIÊNG BAY VÀO ĐƯỜNG CHÉO MA TRẬN D
        # ---------------------------------------------------------
        update_sub("Eigenvalues fly in to construct the diagonal matrix D.")
        
        # Trích xuất vị trí đường chéo (index 0, 4, 8) và vị trí số 0 trong cấu trúc array 1D của Manim Matrix
        d_diagonals = VGroup(d_mat.get_entries()[0], d_mat.get_entries()[4], d_mat.get_entries()[8])
        d_zeros = VGroup(*[d_mat.get_entries()[i] for i in [1, 2, 3, 5, 6, 7]])

        # eq_lambda[1], [3], [5] tương ứng với vị trí chuỗi "4", "1", "1" đã tách ở trên
        self.play(
            TransformFromCopy(eq_lambda[1], d_diagonals[0].set_opacity(1)),
            TransformFromCopy(eq_lambda[3], d_diagonals[1].set_opacity(1)),
            TransformFromCopy(eq_lambda[5], d_diagonals[2].set_opacity(1)),
            FadeIn(d_zeros.set_opacity(1)),
            run_time=4
        )
        self.wait(5)

        # Trượt hai ma trận lên trên để tạo đủ không gian cho 2 phương trình cuối
        self.play(
            FadeOut(eq_lambda),
            matrices_group.animate.move_to(UP * 1.2) # <-- SỬA TẠI ĐÂY: Thay .center() bằng .move_to(UP * 1.2)
        )
        self.wait(4)

        update_sub("Finally, we can express A as the product of P, D, and the inverse of P.")
        
        # SỬA TẠI ĐÂY: Giảm buff từ 0.8 xuống 0.5
        final_formula = MathTex(r"A = P D P^{-1}", color=YELLOW, font_size=48).next_to(matrices_group, DOWN, buff=0.5) 
        self.play(Write(final_formula))
        subtle_pause(5.5, final_formula)
        
        # Thêm dạng tường minh của các ma trận
        update_sub("Expanding the matrices, we get the original matrix A.")
        
        p_copy = p_mat.copy().scale(0.6)
        d_copy = d_mat.copy().scale(0.6)
        p_inv = p_mat.copy().scale(0.6)
        
        a_eq_label = MathTex("A = ", font_size=40)
        inv_label = MathTex("^{-1}", font_size=36)
        
        expanded_A_group = VGroup(a_eq_label, p_copy, d_copy, p_inv).arrange(RIGHT, buff=0.1)
        
        # SỬA TẠI ĐÂY: Giảm buff từ 0.6 xuống 0.4 để tránh chạm vào phụ đề
        expanded_A_group.next_to(final_formula, DOWN, buff=0.4) 
        
        inv_label.next_to(p_inv.get_brackets()[1], UR, buff=0.05).shift(DOWN*0.3 + LEFT*0.1)
        
        self.play(
            FadeIn(expanded_A_group, shift=UP*0.2),
            FadeIn(inv_label, shift=UP*0.2)
        )
        self.wait(10)
        
        update_sub("Thank you for watching!")
        self.wait(16)