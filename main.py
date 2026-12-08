"""
main.py
Entry point of the Phishing Websites Dataset Visualizer (ET574 HW5).

Run with:  python main.py
"""

import wx

from PhishingVisualizerApp import PhishingVisualizerApp


def main():
    app = wx.App(False)
    PhishingVisualizerApp()
    app.MainLoop()


if __name__ == "__main__":
    main()
