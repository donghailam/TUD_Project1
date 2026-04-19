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
        
        # Thêm giải thích chi tiết về QR decomposition
        qr_explain = Tex(
            r"QR Decomposition: Factor matrix $A$ into $A = Q R$ where\\"
            r"$Q$ is orthogonal ($Q^T Q = I$) and $R$ is upper triangular.",
            font_size=28, color=BLUE
        ).next_to(intro_group, DOWN, buff=1.5)
        self.play(Write(qr_explain), run_time=3)
        subtle_pause(8.0, title)
        self.play(FadeOut(qr_explain))
        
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
        
        # Thêm giải thích về Gram-Schmidt process
        gram_schmidt_explain = Tex(
            r"Gram-Schmidt Process: Convert linearly independent vectors\\"
            r"into an orthonormal set $q_1, q_2, q_3$ where each $q_i$ is orthogonal\\"
            r"to all previous vectors and has unit length.",
            font_size=24, color=GREEN
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(gram_schmidt_explain)
        self.play(Write(gram_schmidt_explain), run_time=4)
        self.wait(5.0)
        self.play(FadeOut(gram_schmidt_explain))

        # Step 1
        update_sub("Step 1: Normalize a1 to obtain the first orthonormal vector q1.")
        
        # Thêm giải thích về normalization
        norm_explain = Tex(
            r"Normalization: $q_1 = \frac{a_1}{\|a_1\|}$\\"
            r"makes the vector unit length: $\|q_1\| = 1$",
            font_size=28, color=YELLOW
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(norm_explain)
        self.play(Write(norm_explain), run_time=2)
        
        # Add calculation display
        norm_a1 = norm(a1_val)
        calc_q1 = MathTex(
            r"q_1 = \frac{a_1}{\|a_1\|} = \frac{",
            f"({a1_val[0]}, {a1_val[1]}, {a1_val[2]})",
            r"}{",
            f"{norm_a1:.3f}",
            r"} = ",
            f"({q1_val[0]:.3f}, {q1_val[1]:.3f}, {q1_val[2]:.3f})",
            font_size=24, color=YELLOW
        ).to_edge(DOWN).shift(UP*0.5)
        self.add_fixed_in_frame_mobjects(calc_q1)
        self.play(Write(calc_q1), run_time=2)
        
        self.play(FadeOut(norm_explain))
        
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
        self.play(FadeOut(calc_q1))

        # Step 2
        update_sub("Step 2: Project a2 onto q1, then subtract to get orthogonal vector u2.")
        
        # Thêm giải thích về orthogonalization
        ortho_explain = Tex(
            r"Orthogonalization: Remove component parallel to $q_1$\\"
            r"$u_2 = a_2 - \text{proj}_{q_1}(a_2)$\\"
            r"so that $u_2 \cdot q_1 = 0$",
            font_size=26, color=GREEN
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(ortho_explain)
        self.play(Write(ortho_explain), run_time=3)
        
        # Add projection calculation
        dot_a2_q1 = dot(a2_val, q1_val)
        proj_val = proj(a2_val, q1_val)
        calc_proj = MathTex(
            r"a_2 \cdot q_1 = ",
            f"({a2_val[0]}) \cdot ({q1_val[0]:.3f}) + ({a2_val[1]}) \cdot ({q1_val[1]:.3f}) + ({a2_val[2]}) \cdot ({q1_val[2]:.3f}) = {dot_a2_q1:.3f}",
            r"\\ \text{proj}_{q_1}(a_2) = \frac{a_2 \cdot q_1}{q_1 \cdot q_1} q_1 = \frac{",
            f"{dot_a2_q1:.3f}",
            r"}{1.000} \cdot q_1 = ",
            f"({proj_val[0]:.3f}, {proj_val[1]:.3f}, {proj_val[2]:.3f})",
            font_size=20, color=GREEN
        ).to_edge(DOWN).shift(UP*0.5)
        self.add_fixed_in_frame_mobjects(calc_proj)
        self.play(Write(calc_proj), run_time=3)
        
        self.play(FadeOut(ortho_explain))
        
        self.play(
            a2.animate.set_color(WHITE).set_opacity(1), lab_a2.animate.set_color(WHITE)
        )
        
        p_a2_q1 = proj(a2_val, q1_val)
        proj_line2 = DashedLine(start=p_a2_q1, end=a2_val, color=GRAY)
        dist_line2 = norm(sub_vec(a2_val, p_a2_q1))
        self.play(Create(proj_line2, run_time=dist_line2 * 0.8))
        
        lab_u2 = get_3d_label("u_2", add_vec(u2_val, [0.2,-0.3,0.2]), color=GREEN)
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
        lab_q2 = get_3d_label("q_2", add_vec(q2_val, [0.5,0.3,0.3]), color=YELLOW)
        
        self.play(
            ReplacementTransform(u2, q2), # Thu ngắn u2 thành q2
            FadeOut(lab_u2), FadeIn(lab_q2), 
            a2.animate.set_color(DARK_GRAY).set_opacity(0.2), lab_a2.animate.set_color(DARK_GRAY).set_opacity(0.5),
            FadeOut(proj_line2), FadeOut(para_line2)
        )
        self.wait(7)
        self.play(FadeOut(calc_proj))

        # Step 3
        update_sub("Step 3: Consider the 2D subspace plane spanned by q1 and q2.")
        
        # Thêm giải thích về subspace
        subspace_explain = Tex(
            r"Subspace: The plane spanned by $q_1$ and $q_2$\\"
            r"contains all linear combinations $c_1 q_1 + c_2 q_2$",
            font_size=26, color=TEAL
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(subspace_explain)
        self.play(Write(subspace_explain), run_time=3)
        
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
        self.play(FadeOut(subspace_explain))
        
        # Step 4
        update_sub("Project a3 onto this plane and subtract it to isolate u3.")
        
        # Thêm giải thích về projection onto plane
        plane_proj_explain = Tex(
            r"Project onto plane: Remove components in $q_1$ and $q_2$ directions\\"
            r"$u_3 = a_3 - \text{proj}_{q_1}(a_3) - \text{proj}_{q_2}(a_3)$\\"
            r"so $u_3$ is orthogonal to both $q_1$ and $q_2$",
            font_size=24, color=GREEN
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(plane_proj_explain)
        self.play(Write(plane_proj_explain), run_time=4)
        
        # Add projection calculation for a3
        proj_a3_q1 = proj(a3_val, q1_val)
        proj_a3_q2 = proj(a3_val, q2_val)
        proj_plane = add_vec(proj_a3_q1, proj_a3_q2)
        calc_proj3 = MathTex(
            r"\text{proj}_{q_1}(a_3) = ",
            f"({proj_a3_q1[0]:.3f}, {proj_a3_q1[1]:.3f}, {proj_a3_q1[2]:.3f})",
            r"\\ \text{proj}_{q_2}(a_3) = ",
            f"({proj_a3_q2[0]:.3f}, {proj_a3_q2[1]:.3f}, {proj_a3_q2[2]:.3f})",
            r"\\ \text{proj}_{\text{plane}}(a_3) = \text{proj}_{q_1} + \text{proj}_{q_2} = ",
            f"({proj_plane[0]:.3f}, {proj_plane[1]:.3f}, {proj_plane[2]:.3f})",
            font_size=20, color=GREEN
        ).to_edge(DOWN).shift(UP*0.5)
        self.add_fixed_in_frame_mobjects(calc_proj3)
        self.play(Write(calc_proj3), run_time=3)
        
        self.play(FadeOut(plane_proj_explain))
        
        self.play(
            a3.animate.set_color(WHITE).set_opacity(1), lab_a3.animate.set_color(WHITE)
        )
        
        p_a3_plane = add_vec(proj(a3_val, q1_val), proj(a3_val, q2_val))
        proj_line3 = DashedLine(start=p_a3_plane, end=a3_val, color=GRAY)
        self.play(Create(proj_line3))
        
        lab_u3 = get_3d_label("u_3", add_vec(u3_val, [0.2,-0.3,0.2]), color=GREEN)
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
        lab_q3 = get_3d_label("q_3", add_vec(q3_val, [0.5,0.3,0.4]), color=YELLOW)
        
        self.play(
            ReplacementTransform(u3, q3), 
            FadeOut(lab_u3), FadeIn(lab_q3),
            a3.animate.set_color(DARK_GRAY).set_opacity(0.2), lab_a3.animate.set_color(DARK_GRAY).set_opacity(0.5),
            FadeOut(proj_line3), FadeOut(para_line3), FadeOut(plane)
        )
        
        update_sub("These three vectors (q1, q2, q3) form the orthogonal matrix Q.")
        
        # Thêm giải thích về matrix Q
        q_matrix_explain = Tex(
            r"Matrix Q: Columns are the orthonormal vectors $q_1, q_2, q_3$\\"
            r"Properties: $Q^T Q = I$ (orthogonal) and $Q^T = Q^{-1}$",
            font_size=26, color=YELLOW
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(q_matrix_explain)
        self.play(Write(q_matrix_explain), run_time=3)

        self.move_camera(
            phi=60 * DEGREES, 
            theta=15 * DEGREES, 
            run_time=6
        )
        self.wait(2)
        
        self.play(FadeOut(calc_proj3))
        
        # Display Q matrix
        q_matrix = Matrix([
            [f"{q1_val[0]:.3f}", f"{q2_val[0]:.3f}", f"{q3_val[0]:.3f}"],
            [f"{q1_val[1]:.3f}", f"{q2_val[1]:.3f}", f"{q3_val[1]:.3f}"],
            [f"{q1_val[2]:.3f}", f"{q2_val[2]:.3f}", f"{q3_val[2]:.3f}"]
        ], left_bracket="(", right_bracket=")")
        q_label = MathTex("Q = ")
        q_group = VGroup(q_label, q_matrix).arrange(RIGHT).to_corner(UL).scale(0.7)
        self.add_fixed_in_frame_mobjects(q_group)
        self.play(FadeIn(q_group))
        
        # Compute R = Q^T A
        def transpose(mat):
            return [[mat[j][i] for j in range(len(mat))] for i in range(len(mat[0]))]
        
        def mat_mul(A, B):
            return [[sum(a*b for a,b in zip(A_row, B_col)) for B_col in zip(*B)] for A_row in A]
        
        A = [[2,1,1],[1,2,1],[1,1,2]]
        Q = [[q1_val[0], q2_val[0], q3_val[0]],
             [q1_val[1], q2_val[1], q3_val[1]],
             [q1_val[2], q2_val[2], q3_val[2]]]
        QT = transpose(Q)
        R = mat_mul(QT, A)
        
        r_matrix = Matrix([
            [f"{R[0][0]:.3f}", f"{R[0][1]:.3f}", f"{R[0][2]:.3f}"],
            [f"{R[1][0]:.3f}", f"{R[1][1]:.3f}", f"{R[1][2]:.3f}"],
            [f"{R[2][0]:.3f}", f"{R[2][1]:.3f}", f"{R[2][2]:.3f}"]
        ], left_bracket="(", right_bracket=")")
        r_label = MathTex("R = Q^T A = ")
        r_group = VGroup(r_label, r_matrix).arrange(RIGHT).next_to(q_group, DOWN, buff=0.5).scale(0.7)
        self.add_fixed_in_frame_mobjects(r_group)
        self.play(FadeIn(r_group))
        
        update_sub("And R is the upper triangular matrix from Q^T A.")
        
        # Thêm giải thích về matrix R
        r_matrix_explain = Tex(
            r"Matrix R: Upper triangular matrix from $R = Q^T A$\\"
            r"Contains coefficients of projections in Gram-Schmidt process",
            font_size=26, color=BLUE
        ).to_edge(DOWN).shift(UP*0.5)
        self.add_fixed_in_frame_mobjects(r_matrix_explain)
        self.play(Write(r_matrix_explain), run_time=3)
        self.wait(5)
        self.play(FadeOut(q_matrix_explain), FadeOut(r_matrix_explain))
        
        self.play(*[FadeOut(m) for m in self.mobjects if m != current_sub])

       # ---------------------------------------------------------
        # PART C: DETAILED DIAGONALIZATION 
        # ---------------------------------------------------------
        self.set_camera_orientation(phi=0, theta=-90 * DEGREES) 
        
        diag_title = Text("Diagonalization Process", color=WHITE).to_edge(UP)
        self.play(Write(diag_title))

        update_sub("First, we find eigenvalues by solving the characteristic equation.")
        
        # Thêm giải thích về characteristic equation
        char_eq_explain = Tex(
            r"Characteristic Equation: $\det(A - \lambda I) = 0$\\"
            r"Finds scalar $\lambda$ where $A - \lambda I$ becomes singular\\"
            r"(has zero determinant)",
            font_size=24, color=RED
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(char_eq_explain)
        self.play(Write(char_eq_explain), run_time=3)
        
        eq1 = MathTex(r"\det(A - \lambda I) = 0", font_size=48).shift(UP*1.5)
        self.play(Write(eq1))
        subtle_pause(4, eq1)
        self.play(FadeOut(char_eq_explain))

        update_sub("We subtract lambda along the main diagonal of matrix A.")
        eq2 = MathTex(r"\begin{vmatrix} 2-\lambda & 1 & 1 \\ 1 & 2-\lambda & 1 \\ 1 & 1 & 2-\lambda \end{vmatrix} = 0", font_size=42).shift(UP*1.5)
        self.play(ReplacementTransform(eq1, eq2))
        self.wait(4)

        update_sub("Expanding and simplifying the determinant...")
        
        # Thêm giải thích về determinant expansion
        det_expand_explain = Tex(
            r"Determinant Expansion: For 3x3 matrix,\\"
            r"$\det = a_{11}(a_{22}a_{33}-a_{23}a_{32}) - a_{12}(a_{21}a_{33}-a_{23}a_{31}) + a_{13}(a_{21}a_{32}-a_{22}a_{31})$",
            font_size=22, color=ORANGE
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(det_expand_explain)
        self.play(Write(det_expand_explain), run_time=4)
        
        eq4 = MathTex(r"(2-\lambda)^3 - 3(2-\lambda) + 2 = 0", font_size=42).shift(UP*1.5)
        self.play(ReplacementTransform(eq2, eq4))
        self.wait(4)
        self.play(FadeOut(det_expand_explain))

        update_sub("...which factors beautifully into roots.")
        eq5 = MathTex(r"-(\lambda - 4)(\lambda - 1)^2 = 0", font_size=48).shift(UP*1.5)
        self.play(ReplacementTransform(eq4, eq5))
        self.wait(4)

        update_sub("Yielding our three eigenvalues.")
        
        # Thêm giải thích về eigenvalues
        eigen_explain = Tex(
            r"Eigenvalues: Solutions to characteristic equation\\"
            r"$\lambda = 4$ (multiplicity 1), $\lambda = 1$ (multiplicity 2)\\"
            r"Matrix has algebraic multiplicity for repeated roots",
            font_size=24, color=YELLOW
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(eigen_explain)
        self.play(Write(eigen_explain), run_time=3)
        
        # Phân tách mảng MathTex để dễ dàng trích xuất chính xác các con số bay vào D
        eq_lambda = MathTex(
            r"\lambda_1 = ", "4", r", \quad \lambda_2 = ", "1", r", \quad \lambda_3 = ", "1",
            font_size=42, color=YELLOW
        ).shift(UP*1.5)
        
        self.play(ReplacementTransform(eq5, eq_lambda))
        self.wait(4.5)
        self.play(eq_lambda.animate.next_to(diag_title, DOWN, buff=0.5))
        self.play(FadeOut(eigen_explain))

        update_sub("Substitute each eigenvalue into (A - \lambda I)v = 0 to find eigenvectors.")
        
        # Thêm giải thích về eigenvectors
        eigenvec_explain = Tex(
            r"Eigenvectors: For each $\lambda$, solve $(A - \lambda I)\mathbf{v} = \mathbf{0}$\\"
            r"Find non-zero vectors $\mathbf{v}$ in null space of $A - \lambda I$",
            font_size=24, color=GREEN
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(eigenvec_explain)
        self.play(Write(eigenvec_explain), run_time=3)
        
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
        self.play(FadeOut(eigenvec_explain))

        update_sub("Matrix P is formed by eigenvectors, and D contains eigenvalues.")
        
        # Thêm giải thích về diagonalization
        diag_explain = Tex(
            r"Diagonalization: $A = P D P^{-1}$ where\\"
            r"$P$ has eigenvectors as columns, $D$ has eigenvalues on diagonal\\"
            r"Only works if matrix has enough linearly independent eigenvectors",
            font_size=24, color=BLUE
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(diag_explain)
        self.play(Write(diag_explain), run_time=4)
        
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
        self.play(FadeOut(diag_explain))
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
        
        # Thêm giải thích về ý nghĩa của diagonalization
        final_explain = Tex(
            r"Meaning: Matrix powers become easy: $A^n = P D^n P^{-1}$\\"
            r"Diagonal matrix $D^n$ has eigenvalues raised to power n\\"
            r"Useful for differential equations, stability analysis, etc.",
            font_size=24, color=PURPLE
        ).to_edge(DOWN).shift(UP*1.5)
        self.add_fixed_in_frame_mobjects(final_explain)
        self.play(Write(final_explain), run_time=4)
        self.wait(5)
        self.play(FadeOut(final_explain))
        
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
