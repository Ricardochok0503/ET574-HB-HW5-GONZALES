"""
PhishingVisualizerApp.py
wxPython main window for the Phishing Websites Dataset Visualizer.
"""

import wx

from data_loader import DatasetError, PhishingDataset


class PhishingVisualizerApp(wx.Frame):
    """Main window: open a CSV file and show a summary of the dataset."""

    def __init__(self, parent=None, title="Phishing Websites Dataset Visualizer"):
        super().__init__(parent, title=title, size=(860, 600))
        self.SetMinSize((780, 560))
        self.dataset = None

        self._build_layout()

        self.Centre()
        self.Show()

    # ------------------------------------------------------------------ #
    # GUI construction
    # ------------------------------------------------------------------ #
    def _build_layout(self):
        panel = wx.Panel(self)
        main = wx.BoxSizer(wx.VERTICAL)

        header = wx.StaticText(panel, label="Phishing Websites Dataset Visualizer")
        font = header.GetFont()
        font.PointSize += 6
        font = font.Bold()
        header.SetFont(font)
        main.Add(header, 0, wx.ALIGN_CENTER | wx.TOP, 15)

        subtitle = wx.StaticText(
            panel, label="UCI Machine Learning Repository - Phishing Websites (ID 327)")
        main.Add(subtitle, 0, wx.ALIGN_CENTER | wx.BOTTOM, 10)

        open_btn = wx.Button(panel, label="Open Phishing Dataset...")
        btn_font = open_btn.GetFont()
        btn_font.PointSize += 2
        open_btn.SetFont(btn_font)
        open_btn.Bind(wx.EVT_BUTTON, self.on_open)
        main.Add(open_btn, 0, wx.ALIGN_CENTER | wx.ALL, 8)

        # Dataset summary box
        summary_box = wx.StaticBoxSizer(wx.VERTICAL, panel, "Dataset summary")
        self.summary_text = wx.TextCtrl(
            panel, value="No dataset loaded.", size=(-1, 150),
            style=wx.TE_MULTILINE | wx.TE_READONLY)
        summary_box.Add(self.summary_text, 1, wx.EXPAND | wx.ALL, 5)
        main.Add(summary_box, 1, wx.EXPAND | wx.ALL, 15)

        panel.SetSizer(main)

    # ------------------------------------------------------------------ #
    # Event handlers
    # ------------------------------------------------------------------ #
    def on_open(self, _evt):
        with wx.FileDialog(
            self,
            "Open Phishing Websites CSV",
            wildcard="CSV files (*.csv)|*.csv",
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST,
        ) as dlg:
            if dlg.ShowModal() != wx.ID_OK:
                return
            path = dlg.GetPath()

        try:
            self.dataset = PhishingDataset(path)
        except DatasetError as e:
            wx.MessageBox(str(e), "Invalid dataset", wx.OK | wx.ICON_ERROR)
            return

        self._show_summary()

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _show_summary(self):
        s = self.dataset.summary()
        lines = [
            f"File: {self.dataset.path}",
            f"Websites (rows): {s['rows']:,}    Features: {s['features']}",
            f"Phishing: {s['phishing']:,} ({s['phishing_pct']:.1f}%)    "
            f"Legitimate: {s['legitimate']:,} ({100 - s['phishing_pct']:.1f}%)",
            f"Invalid rows removed: {s['dropped_rows']}",
        ]
        self.summary_text.SetValue("\n".join(lines))
