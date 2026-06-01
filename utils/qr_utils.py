import qrcode
import os

def generate_qr(data: str, filepath: str) -> str:
    """
    data: 'USER_ID:1|NAME:Айжан|ROLE:STAFF'
    filepath: абсолют жол (сақтау орны)
    Қайтарады: сақталған файлдың жолы
    """
    # Папка бар екенін тексеру
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(filepath)
    return filepath