# Đồ Án 1: Ma Trận và Cơ Sở của Tính Toán Khoa Học

**Phần 2: Phân Rã Ma Trận (QR) và Trực Quan Hóa bằng Manim**

## Thông tin đồ án

- **Môn học:** Toán Ứng Dụng và Thống Kê (MTH00051)
- **Cơ sở đào tạo:** Khoa Công nghệ Thông tin, Trường Đại học Khoa học Tự nhiên - ĐHQG TP.HCM (FIT-HCMUS)
- **Sinh viên thực hiện:** Tuấn-anh Trương
- **MSSV:** 24120260

---

## Mô tả dự án

Thư mục này (`part2/`) chứa mã nguồn và video thành phẩm cho Phần 2 của Đồ án 1. Mục tiêu của phần này là sử dụng thư viện **Manim Community** để trực quan hóa quá trình trực giao hóa Gram-Schmidt (Phân rã QR) trong không gian 3D và quá trình chéo hóa ma trận.

Video đáp ứng đầy đủ các yêu cầu kỹ thuật:

- **Phần A:** Giới thiệu bài toán và hiển thị ma trận $A$ kích thước 3x3.
- **Phần B:** Trực quan hóa chi tiết quá trình trực giao hóa Gram-Schmidt tạo ra các vector trực chuẩn $q_1, q_2, q_3$.
- **Phần C:** Trình bày quá trình chéo hóa ma trận, hiển thị các giá trị riêng, vector riêng và phương trình $A = P D P^{-1}$.

**Đặc biệt:** Toàn bộ các phép toán đại số tuyến tính (tích vô hướng, chuẩn hóa, hình chiếu) đều được **tự cài đặt bằng Python thuần**, hoàn toàn không sử dụng thư viện `NumPy` hay `SciPy` theo đúng yêu cầu học thuật.

---

## Yêu cầu hệ thống và Cài đặt

### 1. Môi trường yêu cầu

- **Python:** Phiên bản `>= 3.10`.
- **FFmpeg:** Phần mềm bắt buộc phải cài đặt ở cấp độ hệ điều hành (OS) để Manim có thể xuất video.
- **LaTeX (Tùy chọn nhưng khuyến nghị):** Cần thiết để render các công thức toán học phức tạp (TeXLive hoặc MiKTeX).

### 2. Cài đặt thư viện (Dependencies)

Mở terminal tại thư mục `part2/` và chạy lệnh sau để cài đặt các thư viện Python cần thiết thông qua `pip`:

```bash
pip install -r requirements.txt
```

---

## Hướng dẫn chạy code và Xuất video

Tệp mã nguồn chính chứa kịch bản Manim là `manim_scene.py`. Class thực thi cảnh quay là `QRAndDiagonalization`.

Để render video, hãy sử dụng các lệnh sau trong terminal:

### 1. Xuất video chất lượng 720p (30 FPS) - Khuyến nghị để test nhanh:

```bash
manim -pqm manim_scene.py QRAndDiagonalization
```

### 2. Xuất video chất lượng 1080p (60 FPS) - Chất lượng cao (High Quality):

```bash
manim -pqh manim_scene.py QRAndDiagonalization
```

### Giải thích các cờ (flags) của lệnh:

- `-p` (preview): Tự động mở video sau khi render xong.
- `-q` (quality): Chọn chất lượng render
  - `l` = 480p
  - `m` = 720p
  - `h` = 1080p
  - `k` = 4K

Mức `m` (720p) đạt tiêu chuẩn tối thiểu của đồ án.

---

Sau khi render, thư mục `media/` sẽ tự động được tạo ra.

Bạn có thể tìm thấy video thành phẩm `.mp4` tại:

```
media/videos/manim_scene/1080p60/QRAndDiagonalization.mp4
```

(Hãy đổi tên tệp này thành `demo_video.mp4` để nộp bài).

---

## Cấu trúc mã nguồn (`manim_scene.py`)

Mã nguồn được chia thành 2 phần chính với nguyên tắc Clean Code:

### 1. Pure Python Linear Algebra Helpers

Các hàm hỗ trợ tính toán vector cơ bản (vì không dùng NumPy):

- `dot(a, b)`: Tích vô hướng.
- `norm(v)`: Chuẩn vector (độ dài).
- `scalar_mul(c, v)`: Nhân vô hướng.
- `add_vec(a, b)`, `sub_vec(a, b)`: Cộng/trừ vector.
- `proj(u, v)`: Hình chiếu của vector $u$ lên $v$.

---

### 2. Manim Scene (`QRAndDiagonalization`)

#### Giao diện & Phụ đề

- Hệ thống phụ đề động (`update_sub`) giải thích từng bước cho người xem.
- Hàm `get_3d_label` giúp nhãn vector luôn hướng về camera (billboarding).

#### Part A

- Khởi tạo ma trận ban đầu và chuyển đổi sang mặt phẳng tọa độ 3D.

#### Part B (Gram-Schmidt)

- Vẽ từng vector gốc $a_1, a_2, a_3$ từ tọa độ cột.
- Hiệu ứng trực quan:
  - Chiếu vector (Projection)
  - Thu ngắn và chuẩn hóa (Normalize)
    → Tạo các vector trực chuẩn $q_1, q_2, q_3$.

- Khắc họa mặt phẳng không gian con (Subspace plane) sinh bởi $q_1$ và $q_2$ bằng `Polygon`.

#### Part C (Diagonalization)

- Đổi góc nhìn camera về mặt phẳng 2D.
- Trình bày trực quan việc tìm giá trị riêng (eigenvalues) qua định thức:
  $$\det(A - \lambda I) = 0$$
- Lắp ráp các vector riêng vào ma trận $P$ và giá trị riêng vào ma trận đường chéo $D$ thông qua hiệu ứng `TransformFromCopy`.
- Chốt lại bằng công thức phân rã:
  $$A = P D P^{-1}$$

---

## Tài liệu tham khảo

- Tài liệu chính thức của Manim Community (v0.18).
