# E-Commerce Order Management API

REST API backend cho hệ thống bán hàng và quản lý đơn hàng, xây dựng bằng **FastAPI** và **MongoDB (Motor)** theo kiến trúc phân tầng, tập trung vào **bảo mật (Security-First)** và **tính toàn vẹn dữ liệu**.

## Tech Stack
- **Framework:** FastAPI (Python 3.12+, Async/Await)
- **Database:** MongoDB (Motor Async Driver)
- **Validation & Config:** Pydantic v2, `pydantic-settings`
- **Authentication:** JWT (JSON Web Token) & Password Hashing (Bcrypt)
- **API Docs:** Swagger UI / OpenAPI

## Tính năng & Kỹ thuật đã triển khai
- **Module 1 — Auth & Users:** Đăng ký, đăng nhập cấp JWT token, mã hóa mật khẩu bằng Bcrypt, phân quyền theo vai trò (`customer` / `admin`).
- **Module 2 — Products & Inventory:** CRUD sản phẩm, kiểm tra dữ liệu đầu vào chặt chẽ bằng Pydantic.
- **Module 3 — Orders & Concurrency Control:**
  - **Chống Race Condition (Overselling):** Sử dụng thao tác nguyên tử `find_one_and_update` kèm điều kiện `stock >= quantity` để trừ kho an toàn khi nhiều người cùng mua.
  - **Rollback thủ công:** Hoàn trả tồn kho cho các món đã trừ nếu đơn hàng nhiều sản phẩm gặp lỗi ở món tiếp theo.
  - **State Machine cho trạng thái đơn hàng:** Chỉ cho phép chuyển trạng thái hợp lệ (`pending` → `paid` → `shipped` → `completed` / `cancelled`).
  - **Background Tasks:** Gửi email xác nhận đơn hàng bất đồng bộ.
- **Bảo mật cấu hình:** Tách toàn bộ biến nhạy cảm (`MONGODB_URL`, `SECRET_KEY`, ...) ra `.env`, validate kiểu dữ liệu ngay khi khởi động với `pydantic-settings`.

## Cấu trúc thư mục
```text
backend-ecommerce-api/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py       # Đăng ký, đăng nhập
│   │       ├── deps.py       # Dependencies xác thực JWT & phân quyền
│   │       ├── orders.py     # Tạo đơn, lịch sử đơn (/me), cập nhật trạng thái
│   │       ├── products.py   # Quản lý sản phẩm & tồn kho
│   │       └── user.py       # Quản lý thông tin người dùng
│   ├── core/
│   │   ├── config.py         # Đọc & validate biến môi trường (.env)
│   │   └── security.py       # Hash mật khẩu & tạo/verify JWT
│   ├── db/
│   │   └── session.py        # Kết nối MongoDB (Motor)
│   ├── schemas/
│   │   ├── order.py
│   │   ├── product.py
│   │   └── user.py
│   └── main.py               # Entrypoint ứng dụng FastAPI
├── .env.example              # Mẫu biến môi trường
├── .gitignore
├── requirements.txt
└── README.md
