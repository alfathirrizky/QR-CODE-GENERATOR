# pyrefly: ignore [missing-import]
from flask import Flask, request, send_file, send_from_directory, make_response
import qrcode
# pyrefly: ignore [missing-import]
from PIL import Image
import io
import os

app = Flask(__name__)

# Route untuk melayani file index.html
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

# Menangani preflight OPTIONS untuk CORS
@app.route('/generate', methods=['OPTIONS'])
def generate_options():
    response = make_response()
    response.headers.add("Access-Control-Allow-Origin", "*")
    response.headers.add("Access-Control-Allow-Headers", "Content-Type")
    response.headers.add("Access-Control-Allow-Methods", "POST, OPTIONS")
    return response

@app.route('/generate', methods=['POST'])
def generate_qr():
    qr_data = request.form.get('qr_data', 'https://www.bi.go.id')
    logo_file = request.files.get('qr_logo')

    # Buat QR code (Versi sederhana)
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M, # Menggunakan level menengah agar titik/kotak lebih sedikit
        box_size=10,
        border=2, # Mengurangi border luar agar lebih minimalis
    )
    qr.add_data(qr_data)
    qr.make(fit=True)

    # QR Code dasar
    img = qr.make_image(fill_color="black", back_color="white").convert('RGB')

    # Tambah logo jika ada
    if logo_file and logo_file.filename != '':
        try:
            logo = Image.open(logo_file.stream)
            logo = logo.convert("RGBA")
            
            # Buat ukuran logo menjadi proporsional (sekitar 18% dari QR Code agar QR code lebih renggang/sederhana)
            qr_width, qr_height = img.size
            logo_size = int(qr_width * 0.18)
            
            # Sesuaikan aspect ratio logo saat resize
            wpercent = (logo_size / float(logo.size[0]))
            hsize = int((float(logo.size[1]) * float(wpercent)))
            logo = logo.resize((logo_size, hsize), Image.Resampling.LANCZOS)
            
            # Buat frame/background putih (padding) agar QR code tidak tumpang tindih dengan logo
            padding = 12
            bg_width = logo.size[0] + (padding * 2)
            bg_height = logo.size[1] + (padding * 2)
            white_bg = Image.new('RGB', (bg_width, bg_height), 'white')
            
            # Tempel logo ke frame putih menggunakan alpha channel sebagai mask
            white_bg.paste(logo, (padding, padding), mask=logo)
            
            # Posisikan frame putih berisi logo di tengah-tengah QR code
            pos = ((qr_width - bg_width) // 2, (qr_height - bg_height) // 2)
            img.paste(white_bg, pos)
            
        except Exception as e:
            print("Error processing logo:", e)

    # Simpan hasil ke memory buffer
    img_io = io.BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)

    # Kirim file kembali dan tambahkan header CORS
    response = make_response(send_file(img_io, mimetype='image/png'))
    response.headers.add("Access-Control-Allow-Origin", "*")
    return response

if __name__ == '__main__':
    print("Server berjalan di http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
