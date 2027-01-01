# Author: JOHNSON OLUMIDE BOLAJI
# App: DILIGENT SIGNAL GOLD (Exness Standard Cent XAUUSDc MT5)
import json
import os
import threading
import time
import webbrowser
import requests
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, Line
from kivy.core.text import Label as CoreLabel
from kivymd.app import MDApp
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.toast import toast

# Pre-configured for your GitHub repository: diligentstudyclass-dot/diligent-signal-gold
GITHUB_RAW_URL = "https://raw.githubusercontent.com/diligentstudyclass-dot/diligent-signal-gold/main/signals.json"

KV = """
MDScreen:
    md_bg_color: 0.03, 0.05, 0.09, 1

    MDBoxLayout:
        orientation: 'vertical'

        MDTopAppBar:
            title: "DILIGENT SIGNAL GOLD"
            md_bg_color: 0.06, 0.09, 0.16, 1
            specific_text_color: 0.98, 0.75, 0.14, 1
            right_action_items: [["refresh", lambda x: app.refresh_everything()]]

        MDBoxLayout:
            size_hint_y: None
            height: dp(36)
            padding: [dp(14), dp(2)]
            md_bg_color: 0.05, 0.08, 0.14, 1

            MDLabel:
                id: header_stats
                text: "DILIGENT SIGNAL GOLD · Syncing 24/7 XAUUSDc..."
                font_style: "Caption"
                bold: True
                theme_text_color: "Custom"
                text_color: 0.2, 0.85, 0.5, 1

        MDBottomNavigation:
            panel_color: 0.06, 0.09, 0.16, 1
            text_color_active: 0.98, 0.75, 0.14, 1

            # TAB 1: LIVE / RUNNING SIGNALS
            MDBottomNavigationItem:
                name: 'live_tab'
                text: 'Signals'
                icon: 'broadcast'

                ScrollView:
                    MDBoxLayout:
                        id: live_box
                        orientation: 'vertical'
                        padding: dp(14)
                        spacing: dp(14)
                        adaptive_height: True

            # TAB 2: LIVE XAUUSDc CANDLESTICK CHART WITH SIGNAL OVERLAY & ZOOM
            MDBottomNavigationItem:
                name: 'chart_tab'
                text: 'Live Chart'
                icon: 'chart-candlestick'

                MDBoxLayout:
                    orientation: 'vertical'
                    padding: dp(10)
                    spacing: dp(8)

                    MDBoxLayout:
                        orientation: 'horizontal'
                        spacing: dp(6)
                        size_hint_y: None
                        height: dp(42)

                        MDRaisedButton:
                            text: "15m"
                            md_bg_color: 0.11, 0.16, 0.27, 1
                            elevation: 0
                            on_release: app.set_chart_tf("15m", "5d")

                        MDRaisedButton:
                            text: "1H"
                            md_bg_color: 0.11, 0.16, 0.27, 1
                            elevation: 0
                            on_release: app.set_chart_tf("1h", "1mo")

                        MDRaisedButton:
                            text: "4H"
                            md_bg_color: 0.11, 0.16, 0.27, 1
                            elevation: 0
                            on_release: app.set_chart_tf("1h", "3mo")

                        MDRaisedButton:
                            text: "Zoom +"
                            md_bg_color: 0.15, 0.22, 0.36, 1
                            elevation: 0
                            on_release: app.zoom_chart(-10)

                        MDRaisedButton:
                            text: "Zoom -"
                            md_bg_color: 0.15, 0.22, 0.36, 1
                            elevation: 0
                            on_release: app.zoom_chart(10)

                        MDRaisedButton:
                            text: "Reset Zoom"
                            md_bg_color: 0.98, 0.75, 0.14, 1
                            text_color: 0, 0, 0, 1
                            elevation: 0
                            on_release: app.reset_chart_zoom()

                    MDLabel:
                        id: chart_signal_banner
                        text: "Loading Exness XAUUSDc live chart & active setup..."
                        font_style: "Caption"
                        bold: True
                        theme_text_color: "Custom"
                        text_color: 0.98, 0.75, 0.14, 1
                        size_hint_y: None
                        height: dp(24)

                    GoldCandleChart:
                        id: candle_chart

            # TAB 3: HISTORY TAB WITH PERMANENT CUSTOM DATE & STATUS FILTERS
            MDBottomNavigationItem:
                name: 'history_tab'
                text: 'History'
                icon: 'history'

                MDBoxLayout:
                    orientation: 'vertical'

                    MDCard:
                        orientation: 'vertical'
                        padding: dp(10)
                        spacing: dp(8)
                        md_bg_color: 0.06, 0.09, 0.16, 1
                        radius: [0, 0, 14, 14]
                        adaptive_height: True

                        MDBoxLayout:
                            orientation: 'horizontal'
                            spacing: dp(8)
                            size_hint_y: None
                            height: dp(48)

                            MDTextField:
                                id: start_date_input
                                hint_text: "From (YYYY-MM-DD)"
                                mode: "rectangle"
                                font_size: "13sp"

                            MDTextField:
                                id: end_date_input
                                hint_text: "To (YYYY-MM-DD)"
                                mode: "rectangle"
                                font_size: "13sp"

                            MDRaisedButton:
                                text: "APPLY"
                                md_bg_color: 0.98, 0.75, 0.14, 1
                                text_color: 0, 0, 0, 1
                                on_release: app.apply_and_save_filters()

                            MDFlatButton:
                                text: "CLEAR"
                                theme_text_color: "Custom"
                                text_color: 0.95, 0.35, 0.35, 1
                                on_release: app.clear_filters()

                        ScrollView:
                            do_scroll_y: False
                            size_hint_y: None
                            height: dp(38)

                            MDBoxLayout:
                                id: status_chips_box
                                orientation: 'horizontal'
                                spacing: dp(6)
                                adaptive_width: True

                        MDLabel:
                            id: filter_summary_lbl
                            text: "Showing All Closed Trades"
                            font_style: "Caption"
                            theme_text_color: "Custom"
                            text_color: 0.65, 0.75, 0.85, 1
                            adaptive_height: True

                    ScrollView:
                        MDBoxLayout:
                            id: history_box
                            orientation: 'vertical'
                            padding: dp(14)
                            spacing: dp(14)
                            adaptive_height: True
"""

CLOSED_STATUS_OPTIONS = ["ALL", "COMPLETED", "CANCELLED", "SL HIT", "EXITED", "CLOSED"]


class GoldCandleChart(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.candles = []
        self.active_signal = None
        self.visible_count = 45
        self.pan_offset = 0
        self._touch_x = None
        self.bind(pos=self.redraw, size=self.redraw)

    def set_data(self, candles, active_signal):
        self.candles = candles
        self.active_signal = active_signal
        self.redraw()

    def zoom(self, delta):
        if not self.candles:
            return
        self.visible_count = max(12, min(len(self.candles), self.visible_count + delta))
        self.redraw()

    def reset_zoom(self):
        self.visible_count = 45
        self.pan_offset = 0
        self.redraw()

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self._touch_x = touch.x
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if self._touch_x is not None and self.collide_point(*touch.pos) and self.candles:
            dx = touch.x - self._touch_x
            if abs(dx) > 12:
                shift = int(dx / 12)
                max_pan = max(0, len(self.candles) - self.visible_count)
                self.pan_offset = max(0, min(max_pan, self.pan_offset + shift))
                self._touch_x = touch.x
                self.redraw()
            return True
        return super().on_touch_move(touch)

    def _draw_tag(self, text, y_pos, bg_rgb):
        lbl = CoreLabel(text=text, font_size=22, bold=True)
        lbl.refresh()
        tex = lbl.texture
        pad_x, pad_y = 8, 4
        tag_w, tag_h = tex.width + pad_x * 2, tex.height + pad_y * 2
        tag_x = self.right - tag_w - 6
        tag_y = max(self.y + 4, min(self.top - tag_h - 4, y_pos - tag_h / 2))

        Color(*bg_rgb, 0.92)
        Rectangle(pos=(tag_x, tag_y), size=(tag_w, tag_h))

        Color(0.03, 0.05, 0.09, 1)
        Rectangle(texture=tex, pos=(tag_x + pad_x, tag_y + pad_y), size=tex.size)

    def redraw(self, *args):
        self.canvas.clear()
        with self.canvas:
            Color(0.05, 0.08, 0.14, 1)
            Rectangle(pos=self.pos, size=self.size)

            if not self.candles or self.width <= 0 or self.height <= 0:
                return

            end_idx = len(self.candles) - self.pan_offset
            start_idx = max(0, end_idx - self.visible_count)
            subset = self.candles[start_idx:end_idx]
            if not subset:
                return

            prices = [c["h"] for c in subset] + [c["l"] for c in subset]
            sig = self.active_signal
            if sig:
                prices.extend([float(sig["entry"]), float(sig["tp1"]), float(sig["tp2"]), float(sig["sl"])])

            p_min, p_max = min(prices), max(prices)
            pad = (p_max - p_min) * 0.08 if p_max > p_min else 5.0
            p_min -= pad
            p_max += pad
            p_span = p_max - p_min

            def price_to_y(price):
                return self.y + ((price - p_min) / p_span) * self.height

            Color(0.12, 0.17, 0.28, 1)
            for i in range(1, 5):
                gy = self.y + (self.height * i / 5.0)
                Line(points=[self.x, gy, self.right, gy], width=1)

            chart_w = self.width - 135
            step = chart_w / max(1, len(subset))
            body_w = max(3, step * 0.62)

            for idx, c in enumerate(subset):
                cx = self.x + (idx + 0.5) * step
                oy, cy = price_to_y(c["o"]), price_to_y(c["c"])
                hy, ly = price_to_y(c["h"]), price_to_y(c["l"])
                is_bull = c["c"] >= c["o"]

                Color(*(0.13, 0.78, 0.52, 1) if is_bull else (0.93, 0.28, 0.34, 1))
                Line(points=[cx, ly, cx, hy], width=1.1)
                bottom_y = min(oy, cy)
                bh = max(2, abs(cy - oy))
                Rectangle(pos=(cx - body_w / 2, bottom_y), size=(body_w, bh))

            live_price = subset[-1]["c"]
            ly_live = price_to_y(live_price)
            Color(0.98, 0.75, 0.14, 0.85)
            Line(points=[self.x, ly_live, self.right - 6, ly_live], width=1.2)
            self._draw_tag(f"LIVE {live_price:.2f}", ly_live, (0.98, 0.75, 0.14))

            if sig:
                levels = [
                    (f"SL {sig['sl']}", float(sig["sl"]), (0.95, 0.30, 0.35)),
                    (f"ENTRY {sig['entry']}", float(sig["entry"]), (0.95, 0.97, 1.0)),
                    (f"TP1 {sig['tp1']}", float(sig["tp1"]), (0.20, 0.85, 0.50)),
                    (f"TP2 {sig['tp2']}", float(sig["tp2"]), (0.15, 0.72, 0.42)),
                ]
                for label_txt, lvl_price, rgb in levels:
                    yp = price_to_y(lvl_price)
                    Color(*rgb, 0.95)
                    Line(points=[self.x, yp, self.right - 6, yp], width=1.5, dash_length=8, dash_offset=4)
                    self._draw_tag(label_txt, yp, rgb)


class DiligentSignalGoldApp(MDApp):
    def build(self):
        self.title = "DILIGENT SIGNAL GOLD"
        self.theme_cls.theme_style = "Dark"
        self.latest_db = {"signals": [], "stats": {}, "woodie": {}}
        self.chart_tf = ("15m", "5d")
        self.prefs_path = os.path.join(self.user_data_dir, "filter_prefs.json")
        self.prefs = self._load_persistent_prefs()
        return Builder.load_string(KV)

    def on_start(self):
        self.root.ids.start_date_input.text = self.prefs.get("start_date", "")
        self.root.ids.end_date_input.text = self.prefs.get("end_date", "")
        self._build_status_chips()
        self.refresh_everything()
        Clock.schedule_interval(lambda dt: self.refresh_everything(), 60)

    def refresh_everything(self):
        self.load_cloud_signals()
        self.load_chart_candles()

    def set_chart_tf(self, interval, range_str):
        self.chart_tf = (interval, range_str)
        self.load_chart_candles()
        toast(f"Chart Timeframe: {interval.upper()}")

    def zoom_chart(self, delta):
        self.root.ids.candle_chart.zoom(delta)

    def reset_chart_zoom(self):
        self.root.ids.candle_chart.reset_zoom()
        toast("Chart Zoom Reset")

    def load_chart_candles(self):
        threading.Thread(target=self._fetch_candles_bg, daemon=True).start()

    def _fetch_candles_bg(self):
        try:
            interval, rng = self.chart_tf
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X?interval={interval}&range={rng}"
            res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=12).json()
            q = res["chart"]["result"][0]["indicators"]["quote"][0]
            candles = [
                {"o": round(float(o), 2), "h": round(float(h), 2), "l": round(float(l), 2), "c": round(float(c), 2)}
                for o, h, l, c in zip(q["open"], q["high"], q["low"], q["close"])
                if None not in (o, h, l, c)
            ]
            Clock.schedule_once(lambda dt: self._update_chart_widget(candles))
        except Exception:
            pass

    def _update_chart_widget(self, candles):
        all_sigs = self.latest_db.get("signals", [])
        active = next((s for s in all_sigs if s.get("status") in ["PENDING", "ACTIVE", "TP1_HIT"]), None)
        self.root.ids.candle_chart.set_data(candles, active)
        if active:
            self.root.ids.chart_signal_banner.text = (
                f"ACTIVE {active['direction']} XAUUSDc · Single Entry: {active['entry']} | "
                f"TP1: {active['tp1']} | TP2: {active['tp2']} | SL: {active['sl']}"
            )
        else:
            self.root.ids.chart_signal_banner.text = "DILIGENT SIGNAL GOLD · No active setup open"

    def _load_persistent_prefs(self):
        if os.path.exists(self.prefs_path):
            try:
                with open(self.prefs_path, "r") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"start_date": "", "end_date": "", "status_filter": "ALL"}

    def _save_persistent_prefs(self):
        os.makedirs(os.path.dirname(self.prefs_path), exist_ok=True)
        with open(self.prefs_path, "w") as f:
            json.dump(self.prefs, f)

    def _build_status_chips(self):
        chip_box = self.root.ids.status_chips_box
        chip_box.clear_widgets()
        active_status = self.prefs.get("status_filter", "ALL")

        for st in CLOSED_STATUS_OPTIONS:
            is_selected = (st == active_status)
            btn = MDRaisedButton(
                text=st,
                md_bg_color=(0.98, 0.75, 0.14, 1) if is_selected else (0.11, 0.16, 0.27, 1),
                theme_text_color="Custom",
                text_color=(0, 0, 0, 1) if is_selected else (0.85, 0.9, 0.98, 1),
                elevation=0,
                on_release=lambda x, status_val=st: self.select_status_filter(status_val)
            )
            chip_box.add_widget(btn)

    def select_status_filter(self, status_val):
        self.prefs["status_filter"] = status_val
        self._save_persistent_prefs()
        self._build_status_chips()
        self._render_all()
        toast(f"History Filter: {status_val}")

    def apply_and_save_filters(self):
        self.prefs["start_date"] = self.root.ids.start_date_input.text.strip()
        self.prefs["end_date"] = self.root.ids.end_date_input.text.strip()
        self._save_persistent_prefs()
        self._render_all()
        toast("Custom date filter saved permanently")

    def clear_filters(self):
        self.prefs = {"start_date": "", "end_date": "", "status_filter": "ALL"}
        self.root.ids.start_date_input.text = ""
        self.root.ids.end_date_input.text = ""
        self._save_persistent_prefs()
        self._build_status_chips()
        self._render_all()
        toast("All history filters cleared")

    def copy_value(self, label_name, value):
        Clipboard.copy(str(value))
        toast(f"Copied {label_name}: {value}")

    def _format_time_ago(self, created_epoch):
        if not created_epoch:
            return "Just now"
        diff = max(0, int(time.time()) - int(created_epoch))
        if diff < 60:
            return "Signal created just now"
        elif diff < 3600:
            return f"Signal created {diff // 60}m ago"
        elif diff < 86400:
            return f"Signal created {diff // 3600}h {(diff % 3600) // 60}m ago"
        return f"Signal created {diff // 86400}d ago"

    def load_cloud_signals(self):
        threading.Thread(target=self._fetch_json, daemon=True).start()

    def _fetch_json(self):
        try:
            url = f"{GITHUB_RAW_URL}?t={int(time.time())}"
            res = requests.get(url, timeout=12).json()
            self.latest_db = res
            Clock.schedule_once(lambda dt: self._render_all())
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self.root.ids.header_stats, "text", "Syncing cloud JSON..."))

    def _make_copy_btn(self, title, val, text_color):
        return MDRaisedButton(
            text=f"{title}\n{val}",
            md_bg_color=(0.11, 0.16, 0.27, 1),
            theme_text_color="Custom",
            text_color=text_color,
            size_hint_x=0.25,
            elevation=0,
            on_release=lambda x: self.copy_value(title, val)
        )

    def _build_signal_card(self, s):
        is_sell = s["direction"] == "SELL"
        dir_color = (0.95, 0.3, 0.35, 1) if is_sell else (0.2, 0.85, 0.5, 1)
        status = s.get("status", "ACTIVE")
        pips = s.get("pips", 0)
        pips_txt = f"  ({pips:+d} pips)" if pips != 0 else ""
        ago_txt = self._format_time_ago(s.get("created_epoch"))
        tl = s.get("timeline", {})

        card = MDCard(orientation='vertical', padding=14, spacing=8, md_bg_color=(0.07, 0.11, 0.19, 1), radius=[14], adaptive_height=True)
        card.add_widget(MDLabel(
            text=f"XAUUSDc · {s['direction']} ({s['confidence']}%)   [{status}{pips_txt}]",
            bold=True, theme_text_color="Custom", text_color=dir_color, adaptive_height=True
        ))
        card.add_widget(MDLabel(
            text=f"⏱ {ago_txt}   |   {s.get('reason', '')}",
            font_style="Caption", bold=True, theme_text_color="Custom", text_color=(0.98, 0.75, 0.14, 1), adaptive_height=True
        ))

        btn_row = MDBoxLayout(orientation='horizontal', spacing=6, size_hint_y=None, height=54)
        btn_row.add_widget(self._make_copy_btn("ENTRY", s["entry"], (0.95, 0.97, 1, 1)))
        btn_row.add_widget(self._make_copy_btn("TP1", s["tp1"], (0.2, 0.85, 0.5, 1)))
        btn_row.add_widget(self._make_copy_btn("TP2", s["tp2"], (0.2, 0.85, 0.5, 1)))
        btn_row.add_widget(self._make_copy_btn("SL", s["sl"], (0.95, 0.3, 0.35, 1)))
        card.add_widget(btn_row)

        card.add_widget(MDRaisedButton(
            text="OPEN METATRADER 5 (XAUUSDc)",
            md_bg_color=(0.98, 0.75, 0.14, 1),
            text_color=(0, 0, 0, 1),
            size_hint_x=1,
            elevation=0,
            on_release=lambda x: webbrowser.open("metatrader5://")
        ))

        timeline_text = (
            f"• Published:   {tl.get('published', s.get('time_wat', '--'))}\n"
            f"• Opened:      {tl.get('opened', 'Pending')}\n"
            f"• TP1 Hit:      {tl.get('tp1_hit', 'Pending')}\n"
            f"• TP2 Hit:      {tl.get('tp2_hit', 'Pending')}\n"
            f"• SL Hit:        {tl.get('sl_hit', 'Pending')}\n"
            f"• Closed:       {tl.get('closed', 'Pending')}"
        )
        card.add_widget(MDLabel(
            text=timeline_text,
            font_style="Caption", theme_text_color="Custom", text_color=(0.78, 0.84, 0.92, 1), adaptive_height=True
        ))
        return card

    def _render_all(self):
        db = self.latest_db
        stats = db.get("stats", {})
        w = db.get("woodie", {})
        self.root.ids.header_stats.text = (
            f"Synced: {db.get('updated_wat', '--')}  |  "
            f"Wins: {stats.get('wins',0)} · Net: {stats.get('total_pips',0):+d} pips"
        )

        live_box = self.root.ids.live_box
        live_box.clear_widgets()
        if w:
            banner = MDCard(orientation='vertical', padding=12, md_bg_color=(0.07, 0.11, 0.19, 1), radius=[12], adaptive_height=True)
            banner.add_widget(MDLabel(
                text=f"Exness XAUUSDc: {w.get('LIVE')}  |  Woodie PP: {w.get('PP')}  |  R1: {w.get('R1')} · S1: {w.get('S1')}",
                font_style="Caption", bold=True, theme_text_color="Custom", text_color=(0.98, 0.75, 0.14, 1), adaptive_height=True
            ))
            live_box.add_widget(banner)

        all_signals = db.get("signals", [])
        active_signals = [s for s in all_signals if s.get("status") in ["PENDING", "ACTIVE", "TP1_HIT"]]
        closed_signals = [s for s in all_signals if s.get("status") not in ["PENDING", "ACTIVE", "TP1_HIT"]]

        if not active_signals:
            live_box.add_widget(MDLabel(text="No active XAUUSDc trades right now. Cloud scanner running every 15m...", theme_text_color="Custom", text_color=(0.7, 0.8, 0.9, 1), adaptive_height=True))
        else:
            for s in active_signals:
                live_box.add_widget(self._build_signal_card(s))

        if self.root.ids.candle_chart.candles:
            self._update_chart_widget(self.root.ids.candle_chart.candles)

        start_d = self.prefs.get("start_date", "")
        end_d = self.prefs.get("end_date", "")
        st_filter = self.prefs.get("status_filter", "ALL")

        filtered_history = []
        for s in closed_signals:
            sig_date = s.get("date", "")
            sig_status = s.get("status", "").upper()
            if start_d and sig_date < start_d:
                continue
            if end_d and sig_date > end_d:
                continue
            if st_filter != "ALL" and st_filter not in sig_status:
                continue
            filtered_history.append(s)

        date_label = f"{start_d or 'Start'} to {end_d or 'Today'}" if (start_d or end_d) else "All Dates"
        self.root.ids.filter_summary_lbl.text = (
            f"Filter: {st_filter} | {date_label} ({len(filtered_history)} trades) · Saved permanently"
        )

        hist_box = self.root.ids.history_box
        hist_box.clear_widgets()
        if not filtered_history:
            hist_box.add_widget(MDLabel(text="No closed trades match this saved filter.", theme_text_color="Custom", text_color=(0.7, 0.8, 0.9, 1), adaptive_height=True))
        else:
            for s in filtered_history:
                hist_box.add_widget(self._build_signal_card(s))


if __name__ == "__main__":
    DiligentSignalGoldApp().run()
