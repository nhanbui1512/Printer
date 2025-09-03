from docx import Document
import win32print
import win32api
import os

# Mảng user
users = ["User1", "User2"]

# Máy in mặc định
printer_name = win32print.GetDefaultPrinter()

for user in users:
    # Mở file mẫu
    doc = Document("Doc1.docx")

    # Thay thế nội dung
    for para in doc.paragraphs:
        if "{{username}}" in para.text:
            print('co text')
            para.text = para.text.replace("{{username}}", user)

    # Lưu file tạm
    temp_file = f"temp_{user}.docx"
    doc.save(temp_file)

    # Gọi in (chuyển .docx -> in bằng Word)
    win32api.ShellExecute(
        0,
        "print",
        temp_file,
        f'/d:"{printer_name}"',
        ".",
        0
    )

    print(f"Đã gửi {user} tới máy in")

    # (Tuỳ chọn) Xoá file tạm
    # os.remove(temp_file)
