"""
PhishingVisualizerApp.py
wxPython main window for the Phishing Websites Dataset Visualizer.
"""

import os

import wx
import matplotlib.pyplot as plt

from data_loader import DatasetError, PhishingDataset
from plots import CHARTS, pretty


class PhishingVisualizerApp(wx.Frame):
    """Main window: open a CSV file, choose a chart and show it in a pop-up."""

    def __init__(self, parent=None, title="Phishing Websites Dataset Visualizer"):
        super().__init__(parent, title=title, size=(860, 600))
        self.SetMinSize((780, 560))
        self.dataset = None
        self.last_figure = None

        self._build_menu()
        self._build_layout()
        self.CreateStatusBar()
        self.SetStatusText("Open the Phishing Websites CSV file to begin.")
        self._set_controls_enabled(False)

        self.Centre()
        self.Show()

    # ------------------------------------------------------------------ #
    # GUI construction
    # ------------------------------------------------------------------ #
    def _build_menu(self):
        file_menu = wx.Menu()
        open_item = file_menu.Append(wx.ID_OPEN, "&Open Dataset...\tCtrl+O")
        file_menu.AppendSeparator()
        exit_item = file_menu.Append(wx.ID_EXIT, "E&xit")

        help_menu = wx.Menu()
        about_item = help_menu.Append(wx.ID_ABOUT, "&About")

        menu_bar = wx.MenuBar()
        menu_bar.Append(file_menu, "&File")
        menu_bar.Append(help_menu, "&Help")
        self.SetMenuBar(menu_bar)

        self.Bind(wx.EVT_MENU, self.on_open, open_item)
        self.Bind(wx.EVT_MENU, lambda _e: self.Close(), exit_item)
        self.Bind(wx.EVT_MENU, self.on_about, about_item)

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
        main.Add(summary_box, 1, wx.EXPAND | wx.LEFT | wx.RIGHT, 15)

        # Chart options box
        options_box = wx.StaticBoxSizer(wx.HORIZONTAL, panel, "Visualization")
        self.chart_choice = wx.RadioBox(
            panel, label="Chart type", choices=list(CHARTS.keys()),
            majorDimension=1, style=wx.RA_SPECIFY_COLS)
        self.chart_choice.Bind(wx.EVT_RADIOBOX, self.on_chart_changed)
        options_box.Add(self.chart_choice, 0, wx.ALL, 5)

        right = wx.BoxSizer(wx.VERTICAL)
        right.Add(wx.StaticText(panel, label="Feature (for breakdown chart):"), 0, wx.BOTTOM, 4)
        self.feature_choice = wx.Choice(panel, size=(260, -1))
        right.Add(self.feature_choice, 0, wx.EXPAND | wx.BOTTOM, 15)

        self.show_btn = wx.Button(panel, label="Show Graph")
        self.show_btn.Bind(wx.EVT_BUTTON, self.on_show_graph)
        right.Add(self.show_btn, 0, wx.EXPAND | wx.BOTTOM, 6)

        self.save_btn = wx.Button(panel, label="Save Last Graph...")
        self.save_btn.Bind(wx.EVT_BUTTON, self.on_save_graph)
        right.Add(self.save_btn, 0, wx.EXPAND)

        options_box.Add(right, 1, wx.EXPAND | wx.ALL, 10)
        main.Add(options_box, 0, wx.EXPAND | wx.ALL, 15)

        panel.SetSizer(main)

    def _set_controls_enabled(self, enabled):
        self.chart_choice.Enable(enabled)
        self.show_btn.Enable(enabled)
        self.feature_choice.Enable(enabled and self._needs_feature())
        self.save_btn.Enable(enabled and self.last_figure is not None)

    def _needs_feature(self):
        name = self.chart_choice.GetStringSelection()
        return CHARTS[name][1]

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
            with wx.BusyCursor():
                dataset = PhishingDataset(path)
        except DatasetError as e:
            wx.MessageBox(str(e), "Invalid dataset", wx.OK | wx.ICON_ERROR)
            return
        except Exception as e:  # unexpected problem: never crash the GUI
            wx.MessageBox(f"Could not load file:\n{e}", "Error", wx.OK | wx.ICON_ERROR)
            return

        self.dataset = dataset
        self._show_summary()
        self._fill_features()
        self._set_controls_enabled(True)
        self.SetStatusText(f"Loaded {os.path.basename(path)} "
                           f"({len(dataset.df):,} websites)")

    def on_chart_changed(self, _evt):
        self.feature_choice.Enable(self.dataset is not None and self._needs_feature())

    def on_show_graph(self, _evt):
        if self.dataset is None:
            wx.MessageBox("Please open a dataset first.", "No data", wx.OK | wx.ICON_WARNING)
            return

        name = self.chart_choice.GetStringSelection()
        plot_function, needs_feature = CHARTS[name]
        try:
            if needs_feature:
                index = self.feature_choice.GetSelection()
                if index == wx.NOT_FOUND:
                    wx.MessageBox("Please select a feature.", "No feature",
                                  wx.OK | wx.ICON_WARNING)
                    return
                feature = self.feature_names_sorted[index]
                fig = plot_function(self.dataset, feature)
            else:
                fig = plot_function(self.dataset)
            fig.show()  # pop-up window
        except Exception as e:
            plt.close("all")
            wx.MessageBox(f"Could not create the graph:\n{e}", "Error",
                          wx.OK | wx.ICON_ERROR)
            return

        self.last_figure = fig
        self.save_btn.Enable(True)
        self.SetStatusText(f"Showing: {name}")

    def on_save_graph(self, _evt):
        if self.last_figure is None:
            return
        with wx.FileDialog(
            self,
            "Save graph as PNG",
            defaultFile="HW5.png",
            wildcard="PNG images (*.png)|*.png",
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
        ) as dlg:
            if dlg.ShowModal() != wx.ID_OK:
                return
            path = dlg.GetPath()
        if not path.lower().endswith(".png"):
            path += ".png"
        try:
            self.last_figure.savefig(path, dpi=120, bbox_inches="tight")
            self.SetStatusText(f"Graph saved to {path}")
        except Exception as e:
            wx.MessageBox(f"Could not save the graph:\n{e}", "Error",
                          wx.OK | wx.ICON_ERROR)

    def on_about(self, _evt):
        wx.MessageBox(
            "Phishing Websites Dataset Visualizer\n\n"
            "ET574 Homework 5 - NumPy, Pandas, Matplotlib and wxPython.\n"
            "Dataset: UCI Machine Learning Repository, Phishing Websites (ID 327).",
            "About", wx.OK | wx.ICON_INFORMATION)

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _show_summary(self):
        s = self.dataset.summary()
        top = self.dataset.feature_correlations().head(5)
        lines = [
            f"File: {self.dataset.path}",
            f"Websites (rows): {s['rows']:,}    Features: {s['features']}",
            f"Phishing: {s['phishing']:,} ({s['phishing_pct']:.1f}%)    "
            f"Legitimate: {s['legitimate']:,} ({100 - s['phishing_pct']:.1f}%)",
            f"Invalid rows removed: {s['dropped_rows']}",
            "",
            "Top 5 features most correlated with the result:",
        ]
        lines += [f"   {pretty(n)}: {v:+.3f}" for n, v in top.items()]
        self.summary_text.SetValue("\n".join(lines))

    def _fill_features(self):
        # Most informative features first
        self.feature_names_sorted = list(self.dataset.feature_correlations().index)
        self.feature_choice.SetItems([pretty(n) for n in self.feature_names_sorted])
        self.feature_choice.SetSelection(0)
