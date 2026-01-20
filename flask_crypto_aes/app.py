from flask import Flask, render_template, request
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from hashlib import sha256
import base64

app=Flask(__name__)
def pad(text):
    pad_len = 16 - (len(text) % 16)
    return text + chr(pad_len) * pad_len

def un_pad(text):
    pad_len = ord(text[-1])
    return text[:-pad_len]

def encrypt_aes(plain_text,key):
    iv = get_random_bytes(16)
    cipher = AES.new(key,AES.MODE_CBC,iv)
    
    encrypted = cipher.encrypt(pad(plain_text).encode())
    return base64.b64encode(iv+encrypted).decode('utf-8')

def decrypt_aes(encrypted_text,key):
    try:
        encrypted_data = base64.b64decode(encrypted_text)
        iv = encrypted_data[:16]
        encrypted_message = encrypted_data[16:]
        cipher = AES.new(key,AES.MODE_CBC,iv)
    
        decrypted=cipher.decrypt(encrypted_message).decode('utf-8')
        return un_pad(decrypted)
    except Exception:
        return None

@app.route("/", methods=["GET", "POST"])
def index():
    result = ""
    password = "mysecurepassword" 
    key = sha256(password.encode()).digest()

    if request.method == "POST":
        message = request.form["message"]

        decrypted_message = decrypt_aes(message, key)

        if decrypted_message is not None:
            result = f"Decrypted Message: {decrypted_message}"
        else:
            encrypted_message = encrypt_aes(message, key)
            result = f"Encrypted Message: {encrypted_message}"

    return render_template("index.html", result=result)

if __name__=="__main__":
    app.run(debug=True)