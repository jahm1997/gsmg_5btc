import cv2, os
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
qr_path = os.path.join(BASE_DIR, "qr_extracted.png")
if os.path.exists(qr_path):
    detector = cv2.QRCodeDetector()
    val, pts, qrcode = detector.detectAndDecode(cv2.imread(qr_path))
    print("QR decoded:", val)
else:
    print("qr_extracted.png not found")

# What about puzzle.png text?
# Let's inspect what text is in puzzle.png below the red line!

