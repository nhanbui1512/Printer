import win32com.client
import win32print

# Lấy máy in mặc định
printer_name = win32print.GetDefaultPrinter()
print("Máy in mặc định:", printer_name)

# Đường dẫn đến file cần in
doc_path = r"D:\Print\example.docx"  # Đường dẫn đầy đủ đến file .docx

# Mở Word và in
word = win32com.client.Dispatch("Word.Application")
word.Visible = False  # Không hiển thị cửa sổ Word

# Mở tài liệu
doc = word.Documents.Open(doc_path)

# In tài liệu
doc.PrintOut()

# Đóng tài liệu và Word
doc.Close(False)
word.Quit()
