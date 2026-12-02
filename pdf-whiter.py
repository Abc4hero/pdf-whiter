#Идея в следующем. medianBlur с большим ядром (51) даёт "карту фона".
#Деление на неё компенсирует серый налёт и тени по краям.
#Затем порог 220 забирает остатки серого до чистого белого.
import pymupdf #pdf туда-сюда
import cv2
import numpy as np

SRC = "scan.pdf"
DST = "scan_white.pdf"
DPI = 300

def whiten(img_gray):
    bg = cv2.medianBlur(img_gray, 51) #оценим фон
    norm = cv2.divide(img_gray, bg, scale=255) #отделим его
    return np.where(norm > 220, 255, norm).astype(np.uint8) #всё светлее 220 теперь белый

doc = pymupdf.open(SRC)
out_doc = pymupdf.open()

for page in doc: #многостраничность - да
    pix = page.get_pixmap(dpi=DPI)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    if pix.n == 4:
        img = cv2.cvtColor(img, cv2.COLOR_RGBA2RGB) #альфу убираем
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY) # теперь чб
    white = whiten(gray)

    ok, buf = cv2.imencode(".png", white) #обратно в png
    rect = pymupdf.Rect(0, 0, pix.width, pix.height)
    new_page = out_doc.new_page(width=pix.width, height=pix.height) #теперь размер
    new_page.insert_image(rect, stream=buf.tobytes())  #вставляем страницу

out_doc.save(DST, deflate=True)
print("Done:", DST)