from fastapi import FastAPI
from pydantic import BaseModel, Field
from datetime import datetime

app = FastAPI(
    title="Quản lý sách",
    description="các chức năng quản lý thêm sửa xóa cập nhật sách",
    version="1.0.0"
)

CURRENT_YEAR = datetime.now().year

# Database giả lập dạng List chứa Dict
FAKE_BOOK_DB = [
    {"book_id": "B001", "title": "Dế Mèn Phiêu Lưu Ký",
        "author": "Tô Hoài", "published_year": 2023, "pages": 150, "bought": 20},
    {"book_id": "B002", "title": "Tắt Đèn", "author": "Ngô Tất Tố",
        "published_year": 2025, "pages": 200, "bought": 30}
]


# khuông mẫu xác thực dữ liệu sử dụng pydantic
class BookSchema(BaseModel):
    book_id: str = Field(..., description="Mã số sách")
    title: str = Field(..., description="Tên sách")
    author: str = Field(..., description="Tác giả")
    published_year: int = Field(
        None, gte=1000, lte=CURRENT_YEAR, description="Năm sản xuất")
    pages: int = Field(..., gt=0, lt=1000, description="Số trang sách")
    bought: int = Field(default=0, gte=0, lte=100000,
                        description="Số sách đã được bán")

# thiết kế endpoint
# xem sách


@app.get("/books", tags=["Quản lý sách"])
def get_books():

    if not FAKE_BOOK_DB:
        return {
            "message": "Hiện tại chưa có cuốn sách nào",
            "data": []
        }

    return {
        "message": "Danh sách các quyển sách hiện tại",
        "data": FAKE_BOOK_DB
    }

# xem chi tiết 1 quyển sách


@app.get("/books/detail", tags=["Quản lý sách"])
def book_details(book_id: str):

    book = next((b for b in FAKE_BOOK_DB if b.get("book_id", "Error").upper()
                == book_id.upper()), None)

    if not book:
        return {
            "message": "không tìm thấy quyển sách nào",
            "data": []
        }

    return book


# thêm sách mới
@app.post("/books", tags=["Quản lý sách"])
def add_new_book(book_input: BookSchema):

    new_book_dict = book_input.model_dump()

    # Thêm vào database tạm
    FAKE_BOOK_DB.append(new_book_dict)

    return {
        "message": "Thêm sách thành công!",
        "data": new_book_dict
    }

# cập nhật sách


@app.put("/books/update", tags=["Quản lý sách"], description="Cập nhật sách dựa trên id")
def update_book(book_id: str, new_title: str):

    is_found = False

    for b in FAKE_BOOK_DB:
        if b.get("book_id") == book_id.upper():
            b["title"] = new_title.title()
            is_found = True

            return {
                "message": "Đã cập nhật sách thành công!",
                "data": b
            }

    if not is_found:
        return {
            "message": "Không tìm thấy sách để cập nhật",
            "data": []
        }


@app.delete("/books/delete", tags=["Quản lý sách"])
def delete_book(book_id: str):

    is_found = False

    for i, b in enumerate(FAKE_BOOK_DB):
        if b.get("book_id") == book_id.upper():

            del FAKE_BOOK_DB[i]
            is_found = True

            return {
                "message": "Đã xóa sách thành công!",
                "data": FAKE_BOOK_DB
            }

    if not is_found:
        return {
            "message": "Không tìm thấy sách để xóa",
            "data": []
        }


@app.get("/books/statistics", tags=["Quản lý sách"])
def get_books_statistics():
    """
    Endpoint tính toán các số liệu thống kê của kho sách hiện tại:
    - Tổng số đầu sách
    - Tổng số lượng sách đã bán (bought)
    - Cuốn sách có số trang dày nhất
    - Cuốn sách bán chạy nhất
    """
    # Trường hợp kho sách trống hoàn toàn -> Trả về dữ liệu trống an toàn
    if not FAKE_BOOK_DB:
        return {
            "message": "Không thể tính toán thống kê vì kho sách đang rỗng.",
            "data": {
                "total_books": 0,
                "total_bought": 0,
                "thickest_book": None,
                "best_seller_book": None
            }
        }

    # 1. Tính tổng số đầu sách
    total_books = len(FAKE_BOOK_DB)

    # 2. Tính tổng số lượng sách đã bán (Sử dụng hàm sum và generator expression trong Python)
    total_bought = sum(b.get("bought", 0) for b in FAKE_BOOK_DB)

    # 3. Tìm cuốn sách dày nhất (Dựa vào trường 'pages')
    # Hàm max trong Python kết hợp key giúp tìm nhanh dict có giá trị 'pages' lớn nhất
    thickest_book = max(FAKE_BOOK_DB, key=lambda x: x.get("pages", 0))

    # 4. Tìm cuốn sách bán chạy nhất (Dựa vào trường 'bought')
    best_seller_book = max(FAKE_BOOK_DB, key=lambda x: x.get("bought", 0))

    # Trả về kết quả thống kê dạng JSON chuẩn chỉnh
    return {
        "message": "Lấy dữ liệu thống kê kho sách thành công!",
        "data": {
            "total_books": total_books,
            "total_bought": total_bought,
            "thickest_book": {
                "book_id": thickest_book.get("book_id"),
                "title": thickest_book.get("title"),
                "pages": thickest_book.get("pages")
            },
            "best_seller_book": {
                "book_id": best_seller_book.get("book_id"),
                "title": best_seller_book.get("title"),
                "bought": best_seller_book.get("bought")
            }
        }
    }

# GET /books/newest


@app.get("/books/newest", tags=['Quản lý sách'])
def get_newest_books():

    newest_book = [b for b in FAKE_BOOK_DB if b.get(
        "published_year") >= CURRENT_YEAR]

    if not newest_book:
        return {
            "message": f"Không có sách sản xuất trong năm {CURRENT_YEAR}",
            "data": []
        }

    return {
        "message": f"Danh sách các sách xuất bản trong năm {CURRENT_YEAR}",
        "data": newest_book
    }


@app.get("/books/popular", tags=["Quản lý sách"])
def get_popular_books():

    if not FAKE_BOOK_DB:
        return {
            "message": "Kho sách đang trống, không thể xếp hạng.",
            "data": []
        }

    # sử dụng sorted để sort các cuốn sách đc bán nhiều nhất

    sorted_books = sorted(
        FAKE_BOOK_DB, key=lambda x: x.get("bought", 0), reverse=True)

    return {
        "message": "Danh sách các cuốn sách phổ biến nhất (Đã xếp hạng từ bán chạy nhất xuống)",
        "data": sorted_books
    }
