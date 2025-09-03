import wx
from read_file import print_calling
import json
import os

DATA_FILE = "recipients.json"


class PrinterDialog(wx.Dialog):
    def __init__(self, parent, printers):
        super().__init__(parent, title="Chọn máy in", size=(300, 200))
        self.selected_printer = None

        vbox = wx.BoxSizer(wx.VERTICAL)

        # Tạo radio box cho danh sách máy in
        self.radio_box = wx.RadioBox(
            self, label="Máy in khả dụng", choices=printers, majorDimension=1, style=wx.RA_SPECIFY_COLS
        )
        vbox.Add(self.radio_box, 1, wx.ALL | wx.EXPAND, 10)

        # Nút OK / Cancel
        btns = self.CreateSeparatedButtonSizer(wx.OK | wx.CANCEL)
        vbox.Add(btns, 0, wx.ALL | wx.EXPAND, 10)

        self.SetSizer(vbox)

    def get_selection(self):
        return self.radio_box.GetStringSelection()


class RecipientManager(wx.Frame):

    def __init__(self):
        super().__init__(parent=None, title="Quản lý người nhận", size=(500, 400))
        panel = wx.Panel(self)
        self.sort_ascending = True   # mặc định sắp xếp A-Z

        # --- Search box ---
        search_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.search_ctrl = wx.TextCtrl(panel)
        # lắng nghe thay đổi text
        self.search_ctrl.Bind(wx.EVT_TEXT, self.on_search)
        search_sizer.Add(wx.StaticText(panel, label="Tìm: "),
                         0, wx.ALL | wx.CENTER, 5)
        search_sizer.Add(self.search_ctrl, 1, wx.ALL | wx.EXPAND, 5)

        # --- ChecklistBox ---
        self.recipients = self.load_data()
        self.filtered = self.recipients[:]  # danh sách đang hiển thị
        self.checklist = wx.CheckListBox(panel, choices=self.filtered)

        # --- Buttons CRUD + Print ---
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        add_btn = wx.Button(panel, label="Thêm")
        edit_btn = wx.Button(panel, label="Sửa")
        del_btn = wx.Button(panel, label="Xóa")
        print_btn = wx.Button(panel, label="In đã chọn")
        sort_btn = wx.Button(panel, label="Sắp xếp")

        add_btn.Bind(wx.EVT_BUTTON, self.on_add)
        edit_btn.Bind(wx.EVT_BUTTON, self.on_edit)
        del_btn.Bind(wx.EVT_BUTTON, self.on_delete)
        sort_btn.Bind(wx.EVT_BUTTON, self.on_sort)

        print_btn.Bind(wx.EVT_BUTTON, self.on_print_selected)

        for b in [add_btn, edit_btn, del_btn, sort_btn, print_btn]:
            btn_sizer.Add(b, 0, wx.ALL, 5)

        # --- Layout ---
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        main_sizer.Add(search_sizer, 0, wx.EXPAND)
        main_sizer.Add(self.checklist, 1, wx.ALL | wx.EXPAND, 5)
        main_sizer.Add(btn_sizer, 0, wx.CENTER)
        panel.SetSizer(main_sizer)

        self.Show()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.recipients, f, ensure_ascii=False, indent=2)

    def refresh_checklist(self, filter_text=""):
        """Cập nhật danh sách hiển thị theo filter_text"""
        if filter_text.strip():
            self.filtered = [
                name for name in self.recipients if filter_text.lower() in name.lower()]
        else:
            self.filtered = self.recipients[:]

        self.checklist.Set(self.filtered)

    def on_add(self, event):
        dlg = wx.TextEntryDialog(self, "Nhập tên người nhận mới:", "Thêm")
        if dlg.ShowModal() == wx.ID_OK:
            name = dlg.GetValue().strip()
            if name:
                self.recipients.append(name)
                self.save_data()
                self.refresh_checklist(self.search_ctrl.GetValue())
        dlg.Destroy()

    def on_edit(self, event):
        sel = self.checklist.GetSelection()
        if sel == wx.NOT_FOUND:
            wx.MessageBox("Hãy chọn một tên để sửa!", "Thông báo")
            return
        old_name = self.filtered[sel]
        dlg = wx.TextEntryDialog(
            self, "Sửa tên người nhận:", "Sửa", value=old_name)
        if dlg.ShowModal() == wx.ID_OK:
            new_name = dlg.GetValue().strip()
            if new_name:
                idx = self.recipients.index(old_name)
                self.recipients[idx] = new_name
                self.save_data()
                self.refresh_checklist(self.search_ctrl.GetValue())
        dlg.Destroy()

    def on_delete(self, event):
        sel = self.checklist.GetSelection()
        if sel == wx.NOT_FOUND:
            wx.MessageBox("Hãy chọn một tên để xóa!", "Thông báo")
            return
        name = self.filtered[sel]
        self.recipients.remove(name)
        self.save_data()
        self.refresh_checklist(self.search_ctrl.GetValue())

    def on_search(self, event):
        """Tự động lọc khi thay đổi text"""
        text = self.search_ctrl.GetValue()
        self.refresh_checklist(text)

    def on_print_selected(self, event):
        selections = [self.filtered[i] for i in range(
            len(self.filtered)) if self.checklist.IsChecked(i)]

        if selections:
            # wx.MessageBox("\n".join(selections), "Người nhận đã chọn")
            print_calling(selections)
        else:
            wx.MessageBox("Chưa chọn người nhận nào!", "Thông báo")

    def on_sort(self, event):
        self.recipients.sort(key=str.lower, reverse=not self.sort_ascending)
        self.sort_ascending = not self.sort_ascending
        self.save_data()
        self.refresh_checklist(self.search_ctrl.GetValue())


if __name__ == "__main__":
    app = wx.App(False)
    frame = RecipientManager()
    app.MainLoop()
