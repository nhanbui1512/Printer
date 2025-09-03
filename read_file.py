import zipfile
import shutil
import os
from lxml import etree
import win32print
import win32api
import time
import win32com.client


def replace_in_docx(input_path, output_path, replacements):
    temp_dir = "temp_docx"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.mkdir(temp_dir)

    with zipfile.ZipFile(input_path, 'r') as zip_ref:
        zip_ref.extractall(temp_dir)

    document_xml = os.path.join(temp_dir, "word", "document.xml")
    tree = etree.parse(document_xml)
    namespaces = {
        "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

    for node in tree.xpath("//w:t", namespaces=namespaces):
        for old, new in replacements.items():
            if node.text and old in node.text:
                node.text = node.text.replace(old, new)

    tree.write(document_xml, xml_declaration=True,
               encoding="utf-8", standalone="yes")

    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as docx:
        for foldername, subfolders, filenames in os.walk(temp_dir):
            for filename in filenames:
                filepath = os.path.join(foldername, filename)
                arcname = os.path.relpath(filepath, temp_dir)
                docx.write(filepath, arcname)

    shutil.rmtree(temp_dir)


def print_calling(users):
    printer_name = win32print.GetDefaultPrinter()

    for user in users:
        output_file = f"output_{user}.docx"
        replace_in_docx("content.docx", output_file, {"user_name": user})
        print(f"Đã tạo file {output_file}")

        print_docx_silent(output_file, printer_name)
        print(f"Đã gửi {output_file} tới máy in {printer_name}")

        # Chờ một chút để Windows kịp gửi file sang spooler
        time.sleep(3)

        # Xóa file sau khi in
        try:
            os.remove(output_file)
            print(f"Đã xóa file {output_file}")
        except Exception as e:
            print(f"Không thể xóa {output_file}: {e}")


def print_docx_silent(docx_path, printer_name=None):
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False  # ẩn Word

    doc = word.Documents.Open(os.path.abspath(docx_path))

    if printer_name:
        word.ActivePrinter = printer_name  # chọn máy in

    doc.PrintOut()  # in trực tiếp, không hiện hộp thoại

    doc.Close(False)
    word.Quit()

    # chờ một chút để spooler xử lý
    time.sleep(3)
