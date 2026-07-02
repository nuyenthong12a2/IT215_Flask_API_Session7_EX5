from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from datetime import datetime

app = FastAPI(title="Hệ thống Hủy đơn hàng - Kiến trúc chuẩn hóa Response")


orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"}
]


def create_unified_response(status_code: int, message: str, data: dict = None, error: str = None, path: str = ""):
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.now().isoformat(),
        "path": path
    }


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=create_unified_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Dữ liệu gửi lên không hợp lệ hoặc sai kiểu dữ liệu.",
            error=str(exc.errors()),
            path=request.url.path
        )
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=create_unified_response(
            status_code=exc.status_code,
            message=exc.detail,
            error="HTTP_BUSINESS_ERROR",
            path=request.url.path
        )
    )


@app.exception_handler(Exception)
async def global_runtime_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=create_unified_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Hệ thống gặp sự cố runtime gián đoạn. Vui lòng liên hệ Admin.",
            error="INTERNAL_SERVER_ERROR",
            path=request.url.path
        )
    )



@app.delete("/orders/{order_id}")
def cancel_order(order_id: int, request: Request):
 
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy đơn hàng với ID {order_id}."
        )
    
  
    if order["status"] == "DELIVERED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Đơn hàng đã được giao thành công. Không thể hủy bỏ!"
        )
    if order["status"] == "CANCELLED":
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Đơn hàng này đã được hủy từ trước."
        )

   
    order["status"] = "CANCELLED"

  
    return create_unified_response(
        status_code=status.HTTP_200_OK,
        message="Hủy đơn hàng thành công.",
        data={"order_id": order["id"], "code": order["code"], "status": order["status"]},
        path=request.url.path
    )