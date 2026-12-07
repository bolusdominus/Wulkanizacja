import streamlit as st
import streamlit.components.v1 as components
import json
import os
import re
import html as html_lib
import smtplib
import urllib.parse
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, date, timedelta
import pandas as pd
import io

# --- KONFIGURACJA STRONY STREAMLIT ---
st.set_page_config(
    page_title="4KołaMag - Terminarz i Magazyn Opon",
    page_icon="🛞",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Ścieżki do plików
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "database.json")
CONFIG_FILE = os.path.join(BASE_DIR, "calendar_config.json")
PUBLIC_CONFIG_FILE = os.path.join(BASE_DIR, "public", "calendar_config.json")

# --- WSTRZYKIWANIE STYLÓW DARK MODE (MOBILE & PC) ---
st.markdown("""
<style>
    /* Globalne tło aplikacji */
    .stApp {
        background-color: #0b0f19 !important;
        color: #f8fafc !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
    }

    /* Marginesy kontenera głównego */
    .block-container {
        padding-top: 1.0rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: 1.0rem !important;
        padding-right: 1.0rem !important;
        max-width: 1300px !important;
    }

    /* Pasek boczny (Sidebar) */
    [data-testid="stSidebar"] {
        background-color: #101726 !important;
        border-right: 1px solid #1e293b !important;
    }

    /* Etykiety grup w pasku bocznym */
    .nav-group-title {
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        margin-top: 14px;
        margin-bottom: 6px;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    .group-cal {
        color: #38bdf8;
    }
    .group-mag {
        color: #34d399;
    }
    .group-sys {
        color: #94a3b8;
    }

    /* Przyciski nawigacyjne w panelu bocznym (kompaktowe) */
    [data-testid="stSidebar"] button {
        margin-bottom: 3px !important;
        text-align: center !important;
        justify-content: center !important;
        font-size: 12px !important;
        font-weight: 700 !important;
        border-radius: 6px !important;
        min-height: 31px !important;
        padding: 2px 6px !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
        pointer-events: none !important;
    }
    header[data-testid="stHeader"] button,
    header[data-testid="stHeader"] [data-testid="stSidebarCollapsedControl"] {
        pointer-events: auto !important;
    }

    /* Ukrycie paska Streamlit Cloud (Share, gwiazdka, ołówek, GitHub, menu ⋮) przy zachowaniu strzałki sidebara */
    [data-testid="stToolbar"],
    [data-testid="stToolbarActions"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    [data-testid="manage-app-button"],
    .stAppDeployButton,
    #MainMenu,
    footer {
        display: none !important;
        visibility: hidden !important;
    }

    /* Przyciski standardowe (kompaktowe i wyraźnie rozróżnione aktywne vs nieaktywne) */
    .stButton > button,
    .stDownloadButton > button,
    .stFormSubmitButton > button {
        min-height: 29px !important;
        height: auto !important;
        padding: 2px 9px !important;
        font-size: 12px !important;
        border-radius: 6px !important;
        line-height: 1.2 !important;
    }
    .stButton > button p,
    .stDownloadButton > button p,
    .stFormSubmitButton > button p {
        font-size: 12px !important;
        margin: 0 !important;
        line-height: 1.2 !important;
    }

    button[kind="primary"], button[data-testid="baseButton-primary"] {
        background: linear-gradient(135deg, #0284c7, #0d9488) !important;
        color: #ffffff !important;
        font-weight: 800 !important;
        border: 1.5px solid #38bdf8 !important;
        border-radius: 6px !important;
        box-shadow: 0 2px 8px rgba(14, 165, 233, 0.35) !important;
        min-height: 29px !important;
        padding: 2px 9px !important;
        transition: all 0.15s ease;
    }
    button[kind="primary"]:hover {
        background: linear-gradient(135deg, #0369a1, #0f766e) !important;
    }
    
    button[kind="secondary"], button[data-testid="baseButton-secondary"] {
        background: #0f172a !important;
        color: #94a3b8 !important;
        border: 1px solid #1e293b !important;
        border-radius: 6px !important;
        min-height: 29px !important;
        padding: 2px 9px !important;
    }
    button[kind="secondary"]:hover {
        background: #1e293b !important;
        color: #f8fafc !important;
        border-color: #38bdf8 !important;
    }

    /* Wymuszenie JEDNEJ LINII na telefonie i PC dla oznaczonych pasków przycisków */
    div[data-testid="stHorizontalBlock"]:has(.keep-inline) {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        gap: 6px !important;
        align-items: center !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.keep-inline) > div[data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:has(.keep-inline) > div[data-testid="column"] {
        width: auto !important;
        min-width: 0 !important;
        flex: 1 1 0px !important;
    }
    div[data-testid="stElementContainer"]:has(.keep-inline),
    div.element-container:has(.keep-inline) {
        display: none !important;
        margin: 0 !important;
        padding: 0 !important;
        height: 0 !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.keep-inline) button {
        min-height: 28px !important;
        padding: 2px 6px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.keep-inline) button p {
        font-size: 11.5px !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
    }

    /* Wąskie, małe przyciski pigułkowe w jednej linii (bez rozciągania na 100% szerokości) */
    div[data-testid="stHorizontalBlock"]:has(.keep-inline-compact) {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: wrap !important;
        gap: 5px !important;
        align-items: center !important;
        justify-content: flex-start !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.keep-inline-compact) > div[data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:has(.keep-inline-compact) > div[data-testid="column"] {
        width: auto !important;
        min-width: 0 !important;
        flex: 0 0 auto !important;
    }
    div[data-testid="stElementContainer"]:has(.keep-inline-compact),
    div.element-container:has(.keep-inline-compact) {
        display: none !important;
        margin: 0 !important;
        padding: 0 !important;
        height: 0 !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.keep-inline-compact) button {
        min-height: 24px !important;
        padding: 1px 9px !important;
        width: auto !important;
        border-radius: 5px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.keep-inline-compact) button p {
        font-size: 11px !important;
        white-space: nowrap !important;
    }

    /* Kompaktowe zakładki st.tabs (zawsze w jednej linii na telefonie) */
    button[data-baseweb="tab"] {
        padding: 6px 10px !important;
        font-size: 12.5px !important;
        font-weight: 700 !important;
    }

    /* Kafelki metryk */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #151d30, #131b2e) !important;
        border: 1px solid #23314d !important;
        border-radius: 12px !important;
        padding: 12px 16px !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.4) !important;
    }
    div[data-testid="stMetric"] label {
        color: #94a3b8 !important;
        font-weight: 600 !important;
        font-size: 13px !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #38bdf8 !important;
        font-weight: 800 !important;
    }

    /* Pasek nagłówkowy aplikacji */
    .top-brand {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .top-brand-icon {
        font-size: 26px;
    }
    .top-brand-title {
        font-size: 18px;
        font-weight: 800;
        color: #ffffff;
        letter-spacing: 0.3px;
        line-height: 1.2;
    }
    .top-brand-sub {
        font-size: 12px;
        color: #94a3b8;
    }

    /* Baner z telefonem */
    .phone-hero-banner {
        background: linear-gradient(135deg, #0369a1, #0284c7);
        border: 1px solid #38bdf8;
        border-radius: 12px;
        padding: 12px 18px;
        margin-bottom: 14px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 12px;
        box-shadow: 0 6px 18px rgba(2, 132, 199, 0.3);
    }
    .phone-banner-text {
        font-size: 15px;
        font-weight: 700;
        color: #ffffff;
    }
    .phone-call-btn {
        background: #ffffff;
        color: #0369a1 !important;
        font-size: 15px;
        font-weight: 800;
        text-decoration: none !important;
        padding: 8px 18px;
        border-radius: 8px;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.25);
    }

    /* Pasek legendy */
    .legend-container {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
        background: #131b2e;
        padding: 8px 14px;
        border-radius: 8px;
        border: 1px solid #23314d;
        margin-bottom: 14px;
        font-size: 12px;
    }
    .legend-title {
        font-weight: 700;
        color: #94a3b8;
        margin-right: 4px;
    }
    .legend-chip {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        color: #e2e8f0;
        font-weight: 600;
        background: rgba(255, 255, 255, 0.04);
        padding: 3px 8px;
        border-radius: 6px;
        border: 1px solid #1e293b;
    }
    .legend-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
    }

    /* Karta stanowiska */
    .station-column-header {
        background: #101726;
        border: 1px solid #1e293b;
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .station-title {
        font-size: 15px;
        font-weight: 800;
        color: #f8fafc;
    }
    .station-badge-count {
        font-size: 12px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 20px;
    }
    .count-busy {
        background: rgba(244, 63, 94, 0.18);
        color: #fb7185;
        border: 1px solid rgba(244, 63, 94, 0.35);
    }
    .count-free {
        background: rgba(16, 185, 129, 0.18);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.35);
    }

    /* Kafelki wizyt w kalendarzu (kompaktowe, aby zmieścić cały dzień) */
    .app-card-box {
        background: #151d30;
        border-radius: 8px;
        padding: 6px 9px;
        margin-bottom: 5px;
        border: 1px solid #23314d;
        box-shadow: 0 2px 6px rgba(0,0,0,0.25);
    }
    .app-card-box.type-stal {
        border-color: #38bdf8;
        background: linear-gradient(135deg, rgba(2, 132, 199, 0.18), rgba(15, 23, 42, 0.95));
    }
    .app-card-box.type-alu {
        border-color: #34d399;
        background: linear-gradient(135deg, rgba(5, 150, 105, 0.18), rgba(15, 23, 42, 0.95));
    }
    .app-card-box.type-alupremium {
        border-color: #c084fc;
        background: linear-gradient(135deg, rgba(124, 58, 237, 0.18), rgba(15, 23, 42, 0.95));
    }
    .app-card-box.type-bus {
        border-color: #fcd34d;
        background: linear-gradient(135deg, rgba(217, 119, 6, 0.18), rgba(15, 23, 42, 0.95));
    }
    .app-card-box.type-szybki {
        border-color: #f472b6;
        background: linear-gradient(135deg, rgba(219, 39, 119, 0.18), rgba(15, 23, 42, 0.95));
    }

    .card-top-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 3px;
    }
    .time-badge {
        font-size: 12px;
        font-weight: 800;
        color: #ffffff;
        background: rgba(0, 0, 0, 0.45);
        padding: 1px 6px;
        border-radius: 4px;
        border: 1px solid rgba(255, 255, 255, 0.12);
    }
    .duration-badge {
        font-size: 10.5px;
        font-weight: 700;
        color: #94a3b8;
    }
    .service-badge {
        font-size: 12px;
        font-weight: 700;
        color: #f8fafc;
        line-height: 1.25;
    }

    /* Pasek szczegółów w karcie wizyty (Admin) */
    .admin-app-details {
        margin-top: 4px;
        padding-top: 3px;
        border-top: 1px dashed rgba(255, 255, 255, 0.1);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 4px;
    }
    .admin-plate-pill {
        background: rgba(255, 255, 255, 0.12);
        color: #ffffff;
        padding: 1px 6px;
        border-radius: 4px;
        font-weight: 800;
        font-size: 11.5px;
        letter-spacing: 0.3px;
    }
    .admin-client-pill {
        background: rgba(56, 189, 248, 0.18);
        color: #38bdf8;
        padding: 1px 6px;
        border-radius: 4px;
        font-weight: 700;
        font-size: 11.5px;
    }
    .admin-price-pill {
        background: rgba(16, 185, 129, 0.18);
        color: #34d399;
        padding: 1px 6px;
        border-radius: 4px;
        font-weight: 800;
        font-size: 11.5px;
    }

    /* Wolne okna czasowe w kalendarzu */
    .free-slot-card {
        background: rgba(16, 185, 129, 0.05);
        border: 1px dashed rgba(16, 185, 129, 0.32);
        border-radius: 6px;
        padding: 4px 8px;
        margin-bottom: 5px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #34d399;
        font-size: 11px;
        font-weight: 600;
        transition: all 0.15s ease;
    }
    .free-slot-card:hover {
        background: rgba(16, 185, 129, 0.12);
        border-color: #34d399;
    }

    /* Kafelki w widoku tygodnia */
    .week-col-box {
        background: #111827;
        border: 1px solid #1e293b;
        border-radius: 8px;
        padding: 8px 6px;
        margin-bottom: 8px;
    }
    .week-col-box.is-today {
        border-color: #38bdf8;
        background: linear-gradient(180deg, rgba(56, 189, 248, 0.1), #111827);
    }
    .week-col-box.is-selected {
        border: 1.5px solid #a855f7;
    }
    .week-header-title {
        font-size: 12.5px;
        font-weight: 800;
        color: #f8fafc;
        text-align: center;
    }
    .week-header-sub {
        font-size: 10px;
        color: #94a3b8;
        text-align: center;
        margin-bottom: 4px;
    }
    .week-badge-free {
        font-size: 9.5px;
        font-weight: 700;
        padding: 1px 5px;
        border-radius: 4px;
        background: rgba(16, 185, 129, 0.15);
        color: #34d399;
        display: block;
        text-align: center;
        margin-bottom: 6px;
    }
    .week-mini-app {
        background: #1e293b;
        border-left: 3px solid #38bdf8;
        border-radius: 4px;
        padding: 3px 5px;
        margin-bottom: 4px;
        font-size: 10px;
        line-height: 1.3;
    }
    .week-mini-app.st2 {
        border-left-color: #c084fc;
    }

    /* Kompaktowe wskaźniki metryk (dashboard i kalendarz) */
    .compact-metric-card {
        background: #111827;
        border: 1px solid #1e293b;
        border-radius: 8px;
        padding: 6px 12px;
        margin-bottom: 8px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.25);
    }
    .metric-card-label {
        font-size: 11px;
        font-weight: 700;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.4px;
        margin-bottom: 2px;
    }
    .metric-card-value {
        font-size: 18px;
        font-weight: 800;
        color: #38bdf8;
        line-height: 1.2;
    }

    /* Pomniejszenie standardowych metryk st.metric */
    [data-testid="stMetric"] {
        background: #111827 !important;
        border: 1px solid #1e293b !important;
        border-radius: 8px !important;
        padding: 6px 12px !important;
        box-shadow: 0 1px 4px rgba(0,0,0,0.2) !important;
    }
    [data-testid="stMetricLabel"] p, [data-testid="stMetricLabel"] label {
        font-size: 11px !important;
        font-weight: 700 !important;
        color: #94a3b8 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.3px !important;
        margin: 0 !important;
    }
    [data-testid="stMetricValue"] div, [data-testid="stMetricValue"] {
        font-size: 18px !important;
        font-weight: 800 !important;
        color: #38bdf8 !important;
        line-height: 1.2 !important;
    }

    /* Karta wyniku wyszukiwania terminu */
    .slot-result-card {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(6, 78, 59, 0.2));
        border: 1.5px solid #10b981;
        border-radius: 12px;
        padding: 16px;
        margin-top: 10px;
        margin-bottom: 14px;
    }
    .slot-result-title {
        color: #34d399;
        font-size: 16px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    /* Karty depozytów w Magazynie (kolory wg typu depozytu) */
    .dep-card {
        background: #131b2e;
        border: 1px solid #23314d;
        border-left: 4px solid #10b981;
        border-radius: 9px;
        padding: 8px 12px;
        margin-bottom: 5px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25);
    }
    .dep-card.dep-type-rims {
        border-left-color: #cbd5e1;
        border-color: rgba(203, 213, 225, 0.35);
        background: linear-gradient(135deg, rgba(148, 163, 184, 0.16), #151d2e);
    }
    .dep-card.dep-type-summer {
        border-left-color: #22c55e;
        border-color: rgba(34, 197, 94, 0.35);
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.14), #111f1d);
    }
    .dep-card.dep-type-winter {
        border-left-color: #38bdf8;
        border-color: rgba(56, 189, 248, 0.35);
        background: linear-gradient(135deg, rgba(56, 189, 248, 0.15), #101b2e);
    }
    .dep-card.dep-type-allseason {
        border-left-color: #f59e0b;
        border-color: rgba(245, 158, 11, 0.35);
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.12), #1d1a14);
    }
    .dep-card.dep-aging {
        box-shadow: 0 0 0 1px rgba(245, 158, 11, 0.55), 0 3px 10px rgba(0, 0, 0, 0.3);
    }

    /* Stała siatka godzinowa kalendarza z białymi kreskami co pełną godzinę */
    .cal-timeline-wrap {
        position: relative;
        width: 100%;
        background: #0d1322;
        border: 1px solid #1e293b;
        border-radius: 8px;
        overflow: hidden;
        margin-bottom: 10px;
    }
    .cal-hour-line {
        position: absolute;
        left: 0;
        right: 0;
        border-top: 1px solid rgba(255, 255, 255, 0.28);
        pointer-events: none;
        z-index: 1;
    }
    .cal-hour-label {
        position: absolute;
        left: 5px;
        top: 1px;
        font-size: 10px;
        font-weight: 700;
        color: rgba(255, 255, 255, 0.55);
        font-variant-numeric: tabular-nums;
        pointer-events: none;
        z-index: 2;
    }
    .cal-event-block {
        position: absolute;
        left: 44px;
        right: 6px;
        border-radius: 6px;
        padding: 3px 7px;
        box-sizing: border-box;
        overflow: hidden;
        z-index: 3;
        border: 1px solid #38bdf8;
        background: linear-gradient(135deg, rgba(2, 132, 199, 0.28), rgba(15, 23, 42, 0.96));
        display: flex;
        flex-direction: column;
        justify-content: center;
        gap: 1px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.35);
    }
    .cal-event-block.type-stal {
        border-color: #38bdf8;
        background: linear-gradient(135deg, rgba(2, 132, 199, 0.3), rgba(15, 23, 42, 0.96));
    }
    .cal-event-block.type-alu {
        border-color: #34d399;
        background: linear-gradient(135deg, rgba(5, 150, 105, 0.3), rgba(15, 23, 42, 0.96));
    }
    .cal-event-block.type-alupremium {
        border-color: #c084fc;
        background: linear-gradient(135deg, rgba(124, 58, 237, 0.32), rgba(15, 23, 42, 0.96));
    }
    .cal-event-block.type-bus {
        border-color: #fcd34d;
        background: linear-gradient(135deg, rgba(217, 119, 6, 0.3), rgba(15, 23, 42, 0.96));
    }
    .cal-event-block.type-szybki {
        border-color: #f472b6;
        background: linear-gradient(135deg, rgba(219, 39, 119, 0.3), rgba(15, 23, 42, 0.96));
    }
    .cal-event-block.cal-free-pub {
        border: 1px dashed rgba(16, 185, 129, 0.55);
        background: rgba(16, 185, 129, 0.14);
        color: #34d399;
    }
    .cal-ev-row1 {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 4px;
        font-size: 11px;
        line-height: 1.15;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .cal-ev-row2 {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 4px;
        font-size: 10.5px;
        line-height: 1.15;
        color: #cbd5e1;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .dep-card-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 6px;
        margin-bottom: 6px;
    }
    .dep-id-badge {
        background: rgba(56, 189, 248, 0.16);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.35);
        padding: 2px 8px;
        border-radius: 5px;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 0.4px;
    }
    .dep-plate-badge {
        background: #f8fafc;
        color: #0f172a;
        padding: 2px 9px;
        border-radius: 5px;
        font-size: 13px;
        font-weight: 900;
        letter-spacing: 0.5px;
        border: 1px solid #94a3b8;
    }
    .dep-loc-badge {
        background: rgba(16, 185, 129, 0.18);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.35);
        padding: 2px 8px;
        border-radius: 14px;
        font-size: 11.5px;
        font-weight: 800;
    }
    .dep-days-badge {
        background: rgba(148, 163, 184, 0.15);
        color: #cbd5e1;
        padding: 2px 8px;
        border-radius: 14px;
        font-size: 11px;
        font-weight: 700;
    }
    .dep-days-badge.warn {
        background: rgba(245, 158, 11, 0.22);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.45);
    }
    .dep-card-body {
        display: flex;
        flex-wrap: wrap;
        gap: 8px 18px;
        font-size: 13px;
        color: #e2e8f0;
        line-height: 1.45;
    }
    .dep-card-body strong {
        color: #ffffff;
    }
    .dep-phone-link {
        color: #38bdf8 !important;
        text-decoration: none !important;
        font-weight: 700;
    }
    .dep-notes-row {
        margin-top: 5px;
        padding-top: 5px;
        border-top: 1px dashed rgba(255,255,255,0.1);
        font-size: 12px;
        color: #94a3b8;
    }
    .module-divider-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #101726;
        border: 1px solid #1e293b;
        border-radius: 8px;
        padding: 6px 12px;
        margin-bottom: 10px;
    }
    .module-divider-title {
        font-size: 14px;
        font-weight: 800;
        color: #f8fafc;
    }
    .module-divider-badge {
        font-size: 11px;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 12px;
    }
    .mod-badge-dep {
        background: rgba(16, 185, 129, 0.18);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.35);
    }
    .mod-badge-cal {
        background: rgba(56, 189, 248, 0.18);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.35);
    }
    .mod-badge-sys {
        background: rgba(148, 163, 184, 0.18);
        color: #cbd5e1;
        border: 1px solid rgba(148, 163, 184, 0.35);
    }

    /* Responsywność dla telefonów (ekrany <= 768px) */
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.45rem !important;
            padding-right: 0.45rem !important;
            padding-top: 0.4rem !important;
        }
        .phone-hero-banner {
            flex-direction: column;
            align-items: stretch;
            text-align: center;
        }
        .phone-call-btn {
            justify-content: center;
            width: 100%;
        }
        .legend-container {
            font-size: 11px;
            gap: 6px;
        }
        .dep-card {
            padding: 9px 10px;
        }
        .dep-card-body {
            font-size: 12.5px;
            gap: 4px 12px;
        }
    }
</style>
""", unsafe_allow_html=True)

# --- OBSŁUGA BAZY DANYCH I KONFIGURACJI ---
def render_html(raw_html):
    """Bezpiecznie renderuje HTML bez pustych linii i wcięć zamienianych przez Markdown w bloki kodu."""
    cleaned = "\n".join(line.strip() for line in str(raw_html).splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)

def normalize_plate(p):
    return re.sub(r'\s+', ' ', str(p or "").strip().upper())

def compact_plate(p):
    return re.sub(r'\s+', '', str(p or "").upper())

def digits_only(s):
    return re.sub(r'\D', '', str(s or ""))

def find_matching_client(clients, acronym_in="", phone_in="", plate_in=""):
    """Szuka klienta po telefonie, akronimie albo numerze rejestracyjnym."""
    acr_q = str(acronym_in or "").strip().lower()
    ph_q = digits_only(phone_in)
    pl_q = compact_plate(plate_in)

    # 1. Dokładne dopasowania (nr rej, telefon, pełny akronim)
    for c in clients:
        c_acr = str(c.get("acronym", "")).strip().lower()
        c_ph = digits_only(c.get("phone", ""))
        c_plates = [compact_plate(x) for x in c.get("plates", []) if x]

        if pl_q and len(pl_q) >= 4 and pl_q in c_plates:
            return c
        if ph_q and len(ph_q) >= 7 and c_ph and (c_ph == ph_q or c_ph[-9:] == ph_q[-9:]):
            return c
        if acr_q and len(acr_q) >= 2 and c_acr == acr_q:
            return c

    # 2. Częściowe jednoznaczne dopasowania (gdy wpisano fragment min. 3-4 znaki)
    for c in clients:
        c_acr = str(c.get("acronym", "")).strip().lower()
        c_ph = digits_only(c.get("phone", ""))
        c_plates = [compact_plate(x) for x in c.get("plates", []) if x]

        if pl_q and len(pl_q) >= 5 and any(pl_q in cp for cp in c_plates):
            return c
        if ph_q and len(ph_q) >= 6 and c_ph and ph_q in c_ph:
            return c
        if acr_q and len(acr_q) >= 3 and acr_q in c_acr:
            return c

    return None

def sync_clients_from_records(data):
    """Uzupełnia wspólną kartotekę klientów z depozytów, archiwum ORAZ kalendarza wizyt."""
    clients = data.setdefault("clients", [])
    by_acronym = {str(c.get("acronym", "")).strip().lower(): c for c in clients if str(c.get("acronym", "")).strip()}

    def _merge_rec(acr_raw, phone_raw="", addr_raw="", email_raw="", plate_raw=""):
        acr = str(acr_raw or "").strip()
        if not acr or acr.upper() in ("KLIENT", "BRAK", "BRAK REJ."):
            return
        k = acr.lower()
        phone = str(phone_raw or "").strip()
        address = str(addr_raw or "").strip()
        email = str(email_raw or "").strip()
        plate = normalize_plate(plate_raw)
        if plate.upper() in ("BRAK", "BRAK REJ."):
            plate = ""

        if k not in by_acronym:
            new_c = {
                "acronym": acr,
                "phone": phone,
                "address": address,
                "email": email,
                "plates": [plate] if plate else []
            }
            clients.append(new_c)
            by_acronym[k] = new_c
        else:
            c = by_acronym[k]
            if phone and not c.get("phone"):
                c["phone"] = phone
            if address and not c.get("address"):
                c["address"] = address
            if email and not c.get("email"):
                c["email"] = email
            c.setdefault("plates", [])
            if plate and compact_plate(plate) not in {compact_plate(x) for x in c["plates"]}:
                c["plates"].append(plate)

    for src_key in ("deposits", "archive"):
        for rec in data.get(src_key, []):
            _merge_rec(
                rec.get("clientName", ""),
                rec.get("clientPhone", ""),
                rec.get("clientAddress", ""),
                rec.get("clientEmail", ""),
                rec.get("carLicensePlate", "")
            )

    for app in data.get("appointments", []):
        _merge_rec(
            app.get("clientAcronym", ""),
            app.get("clientPhone", ""),
            "",
            "",
            app.get("carLicensePlate", "")
        )

    return data

def upsert_client(data, acronym, phone="", address="", email="", plate="", add_plate=True):
    """Zapisuje lub aktualizuje klienta we wspólnej kartotece (Depozyty + Kalendarz Wizyt)."""
    acr = str(acronym or "").strip()
    if not acr or acr.upper() in ("KLIENT", "BRAK"):
        return
    clients = data.setdefault("clients", [])
    phone_c = str(phone or "").strip()
    addr_c = str(address or "").strip()
    email_c = str(email or "").strip()
    plate_c = normalize_plate(plate)
    if plate_c.upper() in ("BRAK", "BRAK REJ."):
        plate_c = ""

    existing = next((c for c in clients if str(c.get("acronym", "")).strip().lower() == acr.lower()), None)
    if existing:
        existing["acronym"] = acr
        if phone_c:
            existing["phone"] = phone_c
        if addr_c:
            existing["address"] = addr_c
        if email_c:
            existing["email"] = email_c
        existing.setdefault("plates", [])
        if add_plate and plate_c:
            known_compact = {compact_plate(x) for x in existing["plates"]}
            if compact_plate(plate_c) not in known_compact:
                existing["plates"].append(plate_c)
    else:
        clients.append({
            "acronym": acr,
            "phone": phone_c,
            "address": addr_c,
            "email": email_c,
            "plates": [plate_c] if (add_plate and plate_c) else []
        })

def render_clients_directory(data, key_prefix="dep"):
    """Wspólny widok i edycja bazy klientów (dla Depozytów oraz Kalendarza Wizyt)."""
    clients = data.get("clients", [])
    deposits = data.get("deposits", [])
    appointments = data.get("appointments", [])

    cli_q = st.text_input(
        "🔍 Szukaj klienta (Akronim, Telefon, Adres, Nr Rej.):",
        "",
        key=f"{key_prefix}_cli_search_q"
    ).lower().strip()

    cli_filtered = [
        c for c in sorted(clients, key=lambda x: str(x.get("acronym", "")).lower())
        if cli_q in f"{c.get('acronym','')} {c.get('phone','')} {c.get('address','')} {c.get('email','')} {' '.join(c.get('plates',[]))}".lower()
    ]

    if cli_filtered:
        for idx_c, c in enumerate(cli_filtered):
            acr = str(c.get("acronym", ""))
            ph = str(c.get("phone", "") or "")
            addr = str(c.get("address", "") or "")
            em = str(c.get("email", "") or "")
            pls = c.get("plates", [])
            active_dep_cnt = sum(1 for d in deposits if str(d.get("clientName", "")).strip().lower() == acr.lower())
            app_cnt = sum(1 for a in appointments if str(a.get("clientAcronym", "")).strip().lower() == acr.lower())

            plates_pills = " ".join([f'<span class="dep-plate-badge" style="font-size:11px; padding:1px 6px;">{html_lib.escape(p)}</span>' for p in pls]) or '<span style="color:#64748b;">Brak aut</span>'
            ph_html = f'<a href="tel:{html_lib.escape(ph)}" class="dep-phone-link">📞 {html_lib.escape(ph)}</a>' if ph else '<span style="color:#64748b;">Brak tel.</span>'
            addr_html = f'<span>🏠 {html_lib.escape(addr)}</span>' if addr else ""
            em_html = f'<span>✉️ {html_lib.escape(em)}</span>' if em else ""

            render_html(f"""
            <div class="dep-card" style="border-left-color:#38bdf8;">
                <div class="dep-card-header">
                    <strong style="font-size:14px; color:#ffffff;">👤 {html_lib.escape(acr)}</strong>
                    <div style="display:flex; gap:5px; flex-wrap:wrap;">
                        <span class="dep-loc-badge">📦 Depozyty: {active_dep_cnt}</span>
                        <span class="dep-id-badge">📅 Wizyty: {app_cnt}</span>
                    </div>
                </div>
                <div class="dep-card-body" style="margin-bottom:4px;">
                    <span>{ph_html}</span>
                    {addr_html}
                    {em_html}
                </div>
                <div style="display:flex; gap:5px; flex-wrap:wrap; align-items:center;">
                    <span style="font-size:11px; color:#94a3b8; font-weight:700;">Auta:</span>
                    {plates_pills}
                </div>
            </div>
            """)

            with st.expander(f"✏️ Edytuj klienta ({acr})"):
                ec_ph = st.text_input("Telefon:", value=ph, key=f"{key_prefix}_ed_c_ph_{idx_c}")
                ec_ad = st.text_input("Adres:", value=addr, key=f"{key_prefix}_ed_c_ad_{idx_c}")
                ec_em = st.text_input("E-mail:", value=em, key=f"{key_prefix}_ed_c_em_{idx_c}")
                ec_pl = st.text_input("Numery rejestracyjne (oddzielone przecinkiem):", value=", ".join(pls), key=f"{key_prefix}_ed_c_pl_{idx_c}")
                if st.button("💾 Zapisz", key=f"{key_prefix}_btn_save_cli_{idx_c}", type="primary"):
                    c["phone"] = ec_ph.strip()
                    c["address"] = ec_ad.strip()
                    c["email"] = ec_em.strip()
                    parsed_pls = []
                    for raw_p in ec_pl.split(","):
                        np = normalize_plate(raw_p)
                        if np and np not in parsed_pls:
                            parsed_pls.append(np)
                    c["plates"] = parsed_pls
                    save_db(data)
                    st.success(f"Zapisano zmiany dla {acr}!")
                    st.rerun()
    else:
        st.info("Brak klientów spełniających kryteria.")

def get_deposit_code(dep):
    """Zwraca krótki, czytelny identyfikator depozytu do wydruku i wyszukiwania."""
    if dep.get("receiptNo"):
        return str(dep["receiptNo"]).strip()
    raw_id = str(dep.get("id", "")).strip()
    if not raw_id:
        return "D-26-1000"
    if len(raw_id) <= 12:
        return raw_id.upper()
    return f"DEP-{raw_id[:6].upper()}"

def generate_deposit_code(data):
    """Generuje kolejny identyfikator pokwitowania od 1000 w górę co 1: D-26-1000, D-26-1001..."""
    yr = date.today().strftime("%y")
    prefix = f"D-{yr}-"
    all_recs = data.get("deposits", []) + data.get("archive", [])
    existing_codes = {get_deposit_code(r).upper() for r in all_recs}
    max_num = 999
    for code in existing_codes:
        if code.startswith(prefix.upper()):
            m = re.search(r'(\d+)$', code)
            if m:
                try:
                    val = int(m.group(1))
                    if 1000 <= val < 999999:
                        max_num = max(max_num, val)
                except Exception:
                    pass
    next_num = max_num + 1
    while True:
        cand = f"D-{yr}-{next_num}"
        if cand.upper() not in existing_codes:
            return cand
        next_num += 1

def _read_dotenv_dict():
    env_map = {}
    env_path = os.path.join(BASE_DIR, ".env")
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    ln = line.strip()
                    if ln and not ln.startswith("#") and "=" in ln:
                        k, v = ln.split("=", 1)
                        env_map[k.strip()] = v.strip().strip('"').strip("'")
        except Exception:
            pass
    return env_map

def get_smtp_settings(cfg=None):
    cfg = cfg or {}
    smtp_cfg = cfg.get("smtp", {})
    dotenv_vals = _read_dotenv_dict()

    def _pick(cfg_k, env_k, default_v=""):
        if smtp_cfg.get(cfg_k):
            return str(smtp_cfg[cfg_k]).strip()
        try:
            if env_k in st.secrets:
                return str(st.secrets[env_k]).strip()
        except Exception:
            pass
        if os.environ.get(env_k):
            return str(os.environ[env_k]).strip()
        if dotenv_vals.get(env_k):
            return str(dotenv_vals[env_k]).strip()
        return default_v

    host = _pick("host", "SMTP_HOST", "smtp.gmail.com")
    port_raw = _pick("port", "SMTP_PORT", "587")
    user = _pick("user", "SMTP_USER", "")
    pwd = _pick("pass", "SMTP_PASS", "")
    sender = _pick("from", "EMAIL_FROM", f"4KołaMag Przechowalnia Opon <{user}>" if user else "")
    try:
        port = int(port_raw)
    except Exception:
        port = 587
    return {"host": host, "port": port, "user": user, "pass": pwd, "from": sender}

def send_receipt_email_smtp(dep, recipient_email, cfg=None, workshop_header="Wulkanizacja Michał • Tel. 600 223 669"):
    to_addr = str(recipient_email or "").strip()
    if not to_addr or "@" not in to_addr:
        return False, "Podaj poprawny adres e-mail odbiorcy."

    smtp_s = get_smtp_settings(cfg)
    if not smtp_s["user"] or not smtp_s["pass"]:
        return False, "Brak skonfigurowanego konta SMTP (ustaw w zakładce Konfiguracja & Słowniki lub użyj przycisku 'Otwórz w poczcie' obok Drukuj)."

    code = get_deposit_code(dep)
    client = str(dep.get("clientName", "") or "—")
    plate = str(dep.get("carLicensePlate", "") or "—")
    phone = str(dep.get("clientPhone", "") or "—")
    address = str(dep.get("clientAddress", "") or "—")
    dep_date = str(dep.get("depositDate", date.today().strftime("%Y-%m-%d")))
    qty = dep.get("quantity", 4)
    t_size = str(dep.get("tireSize", "") or "Nie podano")
    t_brand = str(dep.get("tireBrand", "") or "Nie podano")
    t_season = str(dep.get("tireSeason", "") or "—")
    t_rim = str(dep.get("tireRimType", "") or "Brak (same opony)")
    notes = str(dep.get("notes", "") or "Brak uwag")

    subject = f"Pokwitowanie przyjęcia opon do depozytu #{code} ({plate})"
    plain_body = (
        f"4KołaMag — Przechowalnia Opon ({workshop_header})\n"
        f"POKWITOWANIE PRZYJĘCIA OPON DO DEPOZYTU\n\n"
        f"IDENTYFIKATOR DEPOZYTU: {code}\n"
        f"----------------------------------------\n"
        f"Klient / Akronim: {client}\n"
        f"Nr rejestracyjny: {plate}\n"
        f"Telefon: {phone}\n"
        f"Adres: {address}\n"
        f"Data przyjęcia: {dep_date}\n"
        f"Przedmiot depozytu: {qty} szt. | Sezon: {t_season} | Rozmiar: {t_size} | Marka: {t_brand} | Felgi: {t_rim}\n"
        f"Uwagi: {notes}\n\n"
        f"Prosimy zachować tę wiadomość. Identyfikator {code} służy do sprawnego wydania opon."
    )

    html_body = f"""
    <div style="font-family:Segoe UI,Arial,sans-serif; max-width:600px; margin:0 auto; border:2px solid #0f172a; border-radius:6px; padding:18px; background:#ffffff; color:#0f172a;">
      <div style="display:flex; justify-content:space-between; align-items:flex-start; border-bottom:2px solid #0f172a; padding-bottom:10px; margin-bottom:14px;">
        <div>
          <div style="font-size:18px; font-weight:900;">🛞 4KołaMag — Przechowalnia Opon</div>
          <div style="font-size:12px; color:#334155;">{html_lib.escape(workshop_header)}</div>
          <div style="font-size:13px; font-weight:800; margin-top:6px;">POKWITOWANIE PRZYJĘCIA OPON / KÓŁ DO DEPOZYTU</div>
        </div>
        <div style="border:2px solid #0f172a; padding:6px 12px; text-align:center; background:#f8fafc;">
          <div style="font-size:10px; font-weight:800; color:#334155;">IDENTYFIKATOR</div>
          <div style="font-size:20px; font-weight:900; color:#000000;">{html_lib.escape(code)}</div>
        </div>
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:13px;">
        <tr><td style="padding:6px 8px; border:1px solid #cbd5e1; color:#475569; width:38%;">Klient / Akronim:</td><td style="padding:6px 8px; border:1px solid #cbd5e1; font-weight:700;">{html_lib.escape(client)}</td></tr>
        <tr><td style="padding:6px 8px; border:1px solid #cbd5e1; color:#475569;">Nr rejestracyjny:</td><td style="padding:6px 8px; border:1px solid #cbd5e1; font-weight:700;">{html_lib.escape(plate)}</td></tr>
        <tr><td style="padding:6px 8px; border:1px solid #cbd5e1; color:#475569;">Telefon / Adres:</td><td style="padding:6px 8px; border:1px solid #cbd5e1;">{html_lib.escape(phone)} • {html_lib.escape(address)}</td></tr>
        <tr><td style="padding:6px 8px; border:1px solid #cbd5e1; color:#475569;">Data przyjęcia:</td><td style="padding:6px 8px; border:1px solid #cbd5e1; font-weight:700;">{html_lib.escape(dep_date)}</td></tr>
        <tr><td style="padding:6px 8px; border:1px solid #cbd5e1; color:#475569;">Opony / Koła:</td><td style="padding:6px 8px; border:1px solid #cbd5e1; font-weight:700;">{qty} szt. • {html_lib.escape(t_season)} • {html_lib.escape(t_size)} • {html_lib.escape(t_brand)}</td></tr>
        <tr><td style="padding:6px 8px; border:1px solid #cbd5e1; color:#475569;">Felgi:</td><td style="padding:6px 8px; border:1px solid #cbd5e1;">{html_lib.escape(t_rim)}</td></tr>
        <tr><td style="padding:6px 8px; border:1px solid #cbd5e1; color:#475569;">Uwagi:</td><td style="padding:6px 8px; border:1px solid #cbd5e1;">{html_lib.escape(notes)}</td></tr>
      </table>
      <div style="margin-top:14px; font-size:11.5px; color:#475569; text-align:center; border-top:1px solid #e2e8f0; padding-top:8px;">
        Prosimy zachować wiadomość. Identyfikator <strong>{html_lib.escape(code)}</strong> służy do szybkiego wyszukania i wydania opon.
      </div>
    </div>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = smtp_s["from"] or smtp_s["user"]
    msg["To"] = to_addr
    msg.attach(MIMEText(plain_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        if smtp_s["port"] == 465:
            with smtplib.SMTP_SSL(smtp_s["host"], smtp_s["port"], timeout=12) as srv:
                srv.login(smtp_s["user"], smtp_s["pass"])
                srv.sendmail(smtp_s["user"], [to_addr], msg.as_string())
        else:
            with smtplib.SMTP(smtp_s["host"], smtp_s["port"], timeout=12) as srv:
                srv.ehlo()
                srv.starttls()
                srv.ehlo()
                srv.login(smtp_s["user"], smtp_s["pass"])
                srv.sendmail(smtp_s["user"], [to_addr], msg.as_string())
        return True, f"✅ Wysłano pokwitowanie #{code} na adres {to_addr}!"
    except Exception as exc:
        return False, f"Błąd wysyłki SMTP: {exc}"

def build_receipt_html(dep, workshop_header="Wulkanizacja Michał • Tel. 600 223 669"):
    """Buduje dokument HTML pokwitowania przyjęcia depozytu na pół kartki A4 (bez wartości/ceny)."""
    code_raw = get_deposit_code(dep)
    code = html_lib.escape(code_raw)
    client_raw = str(dep.get("clientName", "") or "—")
    client = html_lib.escape(client_raw)
    phone_raw = str(dep.get("clientPhone", "") or "—")
    phone = html_lib.escape(phone_raw)
    address_raw = str(dep.get("clientAddress", "") or "—")
    address = html_lib.escape(address_raw)
    plate_raw = str(dep.get("carLicensePlate", "") or "—")
    plate = html_lib.escape(plate_raw)
    dep_date_raw = str(dep.get("depositDate", date.today().strftime("%Y-%m-%d")))
    dep_date = html_lib.escape(dep_date_raw)
    t_size_raw = str(dep.get("tireSize", "") or "Nie podano")
    t_size = html_lib.escape(t_size_raw)
    t_brand_raw = str(dep.get("tireBrand", "") or "Nie podano")
    t_brand = html_lib.escape(t_brand_raw)
    t_season_raw = str(dep.get("tireSeason", "") or "—")
    t_season = html_lib.escape(t_season_raw)
    t_rim_raw = str(dep.get("tireRimType", "") or "Brak (same opony)")
    t_rim = html_lib.escape(t_rim_raw)
    qty = dep.get("quantity", 4)
    try:
        qty_str = f"{int(qty)} szt."
    except Exception:
        qty_str = "4 szt."
    notes_raw = str(dep.get("notes", "") or "Brak uwag")
    notes = html_lib.escape(notes_raw)
    ws_hdr = html_lib.escape(str(workshop_header))

    email_to = str(dep.get("clientEmail", "") or "").strip()
    mail_subj = urllib.parse.quote(f"Pokwitowanie depozytu opon #{code_raw} ({plate_raw})")
    mail_body = urllib.parse.quote(
        f"4KołaMag — Pokwitowanie przyjęcia opon do depozytu\n"
        f"IDENTYFIKATOR: {code_raw}\n\n"
        f"Klient: {client_raw}\n"
        f"Nr rejestracyjny: {plate_raw}\n"
        f"Data przyjęcia: {dep_date_raw}\n"
        f"Opony: {qty_str}, {t_season_raw}, {t_size_raw}, {t_brand_raw}, Felgi: {t_rim_raw}\n"
        f"Uwagi: {notes_raw}\n\n"
        f"Identyfikator {code_raw} służy do szybkiego wydania opon."
    )
    mailto_href = f"mailto:{html_lib.escape(email_to)}?subject={mail_subj}&body={mail_body}"

    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<title>Pokwitowanie Depozytu {code}</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 7mm 10mm;
  }}
  * {{
    box-sizing: border-box;
    font-family: 'Segoe UI', Arial, Helvetica, sans-serif;
  }}
  body {{
    margin: 0;
    padding: 8px;
    background: #f1f5f9;
    color: #0f172a;
  }}
  .print-toolbar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 10px;
    padding: 8px 12px;
    background: #0f172a;
    color: #ffffff;
    border-radius: 8px;
  }}
  .toolbar-actions {{
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
  }}
  .print-btn {{
    background: #0284c7;
    color: #ffffff;
    border: none;
    padding: 8px 14px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    text-decoration: none;
    display: inline-block;
  }}
  .print-btn:hover {{
    background: #0369a1;
  }}
  .email-btn {{
    background: #059669;
    color: #ffffff !important;
    border: none;
    padding: 8px 14px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    text-decoration: none;
    display: inline-block;
  }}
  .email-btn:hover {{
    background: #047857;
  }}
  .receipt-sheet {{
    width: 100%;
    max-width: 190mm;
    min-height: 126mm;
    max-height: 136mm;
    margin: 0 auto;
    background: #ffffff;
    border: 2px solid #0f172a;
    border-radius: 4px;
    padding: 12px 16px 10px 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .top-row {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    border-bottom: 2px solid #0f172a;
    padding-bottom: 8px;
    margin-bottom: 10px;
    gap: 12px;
  }}
  .ws-name {{
    font-size: 17px;
    font-weight: 900;
    letter-spacing: 0.3px;
    color: #0f172a;
  }}
  .ws-sub {{
    font-size: 11px;
    color: #334155;
    margin-top: 2px;
  }}
  .doc-title {{
    font-size: 12.5px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 5px;
  }}
  .id-box {{
    border: 2.5px solid #0f172a;
    padding: 5px 12px;
    text-align: center;
    background: #f8fafc;
    min-width: 155px;
  }}
  .id-label {{
    font-size: 9px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    color: #334155;
  }}
  .id-val {{
    font-size: 20px;
    font-weight: 900;
    letter-spacing: 1px;
    color: #000000;
    margin-top: 1px;
  }}
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 9px;
  }}
  .section-box {{
    border: 1px solid #94a3b8;
    border-radius: 3px;
    padding: 7px 10px;
  }}
  .sec-title {{
    font-size: 10px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: #334155;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 3px;
    margin-bottom: 5px;
  }}
  .row-item {{
    font-size: 12px;
    line-height: 1.45;
    margin-bottom: 2px;
  }}
  .row-item span.lbl {{
    color: #475569;
    font-weight: 600;
  }}
  .row-item strong {{
    color: #000000;
  }}
  .notes-box {{
    border: 1px solid #94a3b8;
    border-radius: 3px;
    padding: 5px 10px;
    font-size: 11.5px;
    margin-bottom: 10px;
    min-height: 28px;
  }}
  .sign-row {{
    display: flex;
    justify-content: space-between;
    gap: 24px;
    margin-top: 14px;
  }}
  .sign-col {{
    flex: 1;
    text-align: center;
  }}
  .sign-line {{
    border-top: 1px dotted #0f172a;
    margin-top: 22px;
    padding-top: 3px;
    font-size: 10px;
    color: #334155;
  }}
  .foot-note {{
    margin-top: 8px;
    font-size: 9.5px;
    color: #475569;
    text-align: center;
    border-top: 1px solid #e2e8f0;
    padding-top: 4px;
  }}
  .cut-line {{
    max-width: 190mm;
    margin: 8px auto 0 auto;
    border-top: 1.5px dashed #64748b;
    text-align: center;
    font-size: 9px;
    color: #64748b;
    padding-top: 2px;
  }}
  @media print {{
    body {{
      background: #ffffff;
      padding: 0;
    }}
    .print-toolbar {{
      display: none !important;
    }}
    .receipt-sheet {{
      box-shadow: none;
      margin: 0;
      width: 100%;
      max-width: 100%;
    }}
    .cut-line {{
      max-width: 100%;
    }}
  }}
</style>
</head>
<body>
  <div class="print-toolbar">
    <span style="font-size: 13px; font-weight: 700;">📄 Podgląd pokwitowania (1/2 A4 • bez wartości)</span>
    <div class="toolbar-actions">
      <a class="email-btn" href="{mailto_href}" target="_top">✉️ E-mail (Poczta)</a>
      <button class="print-btn" onclick="window.print()">🖨️ Drukuj (1/2 A4)</button>
    </div>
  </div>

  <div class="receipt-sheet">
    <div>
      <div class="top-row">
        <div>
          <div class="ws-name">🛞 4KołaMag — Przechowalnia Opon</div>
          <div class="ws-sub">{ws_hdr}</div>
          <div class="doc-title">Pokwitowanie przyjęcia opon / kół do depozytu</div>
        </div>
        <div class="id-box">
          <div class="id-label">Identyfikator Depozytu</div>
          <div class="id-val">{code}</div>
        </div>
      </div>

      <div class="grid-2">
        <div class="section-box">
          <div class="sec-title">KTO (Klient i Pojazd)</div>
          <div class="row-item"><span class="lbl">Klient / Akronim:</span> <strong>{client}</strong></div>
          <div class="row-item"><span class="lbl">Nr rejestracyjny:</span> <strong>{plate}</strong></div>
          <div class="row-item"><span class="lbl">Telefon:</span> <strong>{phone}</strong></div>
          <div class="row-item"><span class="lbl">Adres:</span> <strong>{address}</strong></div>
        </div>
        <div class="section-box">
          <div class="sec-title">KIEDY i CO (Przedmiot Depozytu)</div>
          <div class="row-item"><span class="lbl">Data przyjęcia:</span> <strong>{dep_date}</strong></div>
          <div class="row-item"><span class="lbl">Ilość / Sezon:</span> <strong>{qty_str} • {t_season}</strong></div>
          <div class="row-item"><span class="lbl">Rozmiar / Marka:</span> <strong>{t_size} • {t_brand}</strong></div>
          <div class="row-item"><span class="lbl">Felgi:</span> <strong>{t_rim}</strong></div>
        </div>
      </div>

      <div class="notes-box">
        <strong>Uwagi / stan opon i felg:</strong> {notes}
      </div>
    </div>

    <div>
      <div class="sign-row">
        <div class="sign-col">
          <div class="sign-line">Data i podpis przyjmującego (Warsztat)</div>
        </div>
        <div class="sign-col">
          <div class="sign-line">Podpis klienta (potwierdzenie zdania)</div>
        </div>
      </div>
      <div class="foot-note">
        Prosimy zachować pokwitowanie. Identyfikator <strong>{code}</strong> służy do szybkiego wyszukania i wydania depozytu.
      </div>
    </div>
  </div>
  <div class="cut-line">✂ - - - - - - - - - - - - - - - - linia cięcia (pół kartki A4) - - - - - - - - - - - - - - - - ✂</div>
</body>
</html>"""

def render_deposit_receipt(dep, workshop_header="Wulkanizacja Michał • Tel. 600 223 669", key_suffix="main"):
    """Wyświetla podgląd pokwitowania z drukowaniem (1/2 A4), wysyłką e-mail i pobraniem HTML."""
    code = get_deposit_code(dep)

    # Pasek bezpośredniej wysyłki pokwitowania na e-mail obok drukowania
    em_c1, em_c2, em_c3 = st.columns([2.2, 1.3, 1.3])
    with em_c1:
        email_val = st.text_input(
            "Adres e-mail klienta:",
            value=str(dep.get("clientEmail", "") or ""),
            placeholder="Wpisz e-mail klienta do wysyłki pokwitowania...",
            key=f"rec_email_in_{code}_{key_suffix}",
            label_visibility="collapsed"
        ).strip()
    with em_c2:
        send_em_clicked = st.button(
            "✉️ Wyślij na E-mail",
            type="primary",
            use_container_width=True,
            key=f"btn_send_rec_em_{code}_{key_suffix}"
        )
    with em_c3:
        rec_html = build_receipt_html({**dep, "clientEmail": email_val}, workshop_header)
        st.download_button(
            label="⬇️ Pobierz (.html)",
            data=rec_html.encode("utf-8"),
            file_name=f"pokwitowanie_{code}.html",
            mime="text/html",
            use_container_width=True,
            key=f"dl_receipt_{code}_{key_suffix}"
        )

    if send_em_clicked:
        if email_val and "@" in email_val:
            dep["clientEmail"] = email_val
            if "db_data" in globals():
                upsert_client(
                    globals()["db_data"],
                    acronym=dep.get("clientName", ""),
                    email=email_val,
                    add_plate=False
                )
                save_db(globals()["db_data"])
        ok, msg_txt = send_receipt_email_smtp(
            dep,
            email_val,
            cfg=globals().get("app_config", {}),
            workshop_header=workshop_header
        )
        if ok:
            st.success(msg_txt)
        else:
            st.warning(msg_txt)

    components.html(rec_html, height=540, scrolling=True)

def load_db():
    default_db = {"deposits": [], "archive": [], "appointments": [], "clients": []}
    if not os.path.exists(DB_FILE):
        return default_db
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            data.setdefault("deposits", [])
            data.setdefault("archive", [])
            data.setdefault("appointments", [])
            data.setdefault("clients", [])
            sync_clients_from_records(data)
            return data
    except Exception:
        return {"deposits": [], "archive": [], "appointments": [], "clients": []}

def save_db(data):
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False

def load_config():
    target = CONFIG_FILE if os.path.exists(CONFIG_FILE) else PUBLIC_CONFIG_FILE
    default_services = [
        {"id": "steel_4", "shortLabel": "Stal", "name": "Stal - 4 koła stalowe (osobowe)", "durationMinutes": 45, "price": 120},
        {"id": "alu_small", "shortLabel": "Alu", "name": "Alu - koła aluminiowe <= 17 cali", "durationMinutes": 45, "price": 140},
        {"id": "alu_premium", "shortLabel": "AluPremium", "name": "AluPremium - koła aluminiowe > 17 cali", "durationMinutes": 60, "price": 180},
        {"id": "bus", "shortLabel": "Bus", "name": "Bus - samochód dostawczy", "durationMinutes": 60, "price": 200},
        {"id": "quick", "shortLabel": "Szybki", "name": "Szybki serwis / wyważenie / 2 koła", "durationMinutes": 30, "price": 60}
    ]
    if not os.path.exists(target):
        return {
            "adminPassword": "admin",
            "allowedEmails": ["michal@twoje4kola.pl", "alert@itover.pl"],
            "publicHeader": "Wulkanizacja Michał - rezerwacja terminu 600223669",
            "stationsCount": 2,
            "services": default_services
        }
    try:
        with open(target, "r", encoding="utf-8") as f:
            cfg = json.load(f)
            if not cfg.get("services"):
                cfg["services"] = default_services
            return cfg
    except Exception:
        return {"services": default_services}

def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        if os.path.exists(os.path.join(BASE_DIR, "public")):
            pub_copy = {k: v for k, v in cfg.items() if k not in ("smtp", "adminPassword", "allowedEmails")}
            with open(PUBLIC_CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(pub_copy, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False

def calculate_days(deposit_date_str):
    try:
        dep_date = datetime.strptime(deposit_date_str, "%Y-%m-%d").date()
        return (date.today() - dep_date).days
    except Exception:
        return 0

# --- ALGORYTM WYSZUKIWANIA NAJBLIŻSZEGO WOLNEGO TERMINU Z OGRANICZENIAMI CZASOWYMI ---
def is_polish_holiday(d):
    fixed = [
        (1, 1), (1, 6), (5, 1), (5, 3), (8, 15),
        (11, 1), (11, 11), (12, 25), (12, 26)
    ]
    return (d.month, d.day) in fixed

def get_working_hours(d, cfg):
    if d.weekday() == 6:  # Niedziela
        return None
    if is_polish_holiday(d):
        return None
    month_key = str(d.month)
    monthly = cfg.get("monthlyWorkingHours", {})
    m_cfg = monthly.get(month_key, {
        "start": "08:00", "end": "18:00",
        "saturdayStart": "08:00", "saturdayEnd": "14:00", "workSaturday": True
    })

    if d.weekday() == 5:  # Sobota
        if not m_cfg.get("workSaturday", True):
            return None
        return {
            "start": m_cfg.get("saturdayStart", "08:00"),
            "end": m_cfg.get("saturdayEnd", "14:00")
        }
    return {
        "start": m_cfg.get("start", "08:00"),
        "end": m_cfg.get("end", "18:00")
    }

def find_first_free_slot(appointments, cfg, duration=45, start_from=None, station_pref=0, min_time_m=None, max_time_m=None, exact_time_m=None, exact_day_only=False):
    if not start_from:
        start_from = date.today()
    cur_d = start_from
    max_days = 1 if exact_day_only else 30

    for _ in range(max_days):
        wh = get_working_hours(cur_d, cfg)
        if wh:
            d_str = cur_d.strftime("%Y-%m-%d")
            sh, sm = map(int, wh["start"].split(":"))
            eh, em = map(int, wh["end"].split(":"))
            day_start_m = sh * 60 + sm
            day_end_m = eh * 60 + em

            # Jeśli szukamy w dzisiejszym dniu, nie proponuj przeszłych godzin
            if cur_d == date.today():
                now_m = datetime.now().hour * 60 + datetime.now().minute
                if now_m > day_start_m:
                    day_start_m = ((now_m + 15) // 15) * 15

            # Ograniczenie min_time_m (np. "po 12-tej", "po południu")
            if min_time_m is not None and min_time_m > day_start_m:
                day_start_m = min_time_m

            # Ograniczenie max_time_m (np. "rano", "przed 12:00")
            search_end_m = day_end_m
            if max_time_m is not None and max_time_m < search_end_m:
                search_end_m = max_time_m

            day_apps = [a for a in appointments if a.get("date") == d_str]
            stations = [station_pref] if station_pref in [1, 2] else [1, 2]

            # Jeśli podano konkretną godzinę (np. "na 14:00")
            if exact_time_m is not None:
                s = exact_time_m
                e = s + duration
                if s >= day_start_m and e <= day_end_m:
                    for st in stations:
                        collision = False
                        for a in day_apps:
                            if int(a.get("station", 1)) == st:
                                ash, asm = map(int, a.get("startTime", "00:00").split(":"))
                                aeh, aem = map(int, a.get("endTime", "00:00").split(":"))
                                if (ash * 60 + asm) < e and (aeh * 60 + aem) > s:
                                    collision = True
                                    break
                        if not collision:
                            return {
                                "date": d_str,
                                "startTime": f"{s // 60:02d}:{s % 60:02d}",
                                "endTime": f"{e // 60:02d}:{e % 60:02d}",
                                "durationMinutes": duration,
                                "station": st
                            }

            # Wyszukiwanie pierwszego pasującego slotu co 15 minut
            for s in range(day_start_m, search_end_m - duration + 1, 15):
                e = s + duration
                for st in stations:
                    collision = False
                    for a in day_apps:
                        if int(a.get("station", 1)) == st:
                            ash, asm = map(int, a.get("startTime", "00:00").split(":"))
                            aeh, aem = map(int, a.get("endTime", "00:00").split(":"))
                            astart = ash * 60 + asm
                            aend = aeh * 60 + aem
                            if astart < e and aend > s:
                                collision = True
                                break
                    if not collision:
                        return {
                            "date": d_str,
                            "startTime": f"{s // 60:02d}:{s % 60:02d}",
                            "endTime": f"{e // 60:02d}:{e % 60:02d}",
                            "durationMinutes": duration,
                            "station": st
                        }
        cur_d += timedelta(days=1)
    return None

# --- PARSER INTELIGENTNEGO ASYSTENTA AI Z OBSŁUGĄ PÓR DNIA I GODZIN ---
def parse_ai_prompt(prompt_text, appointments, cfg):
    p = prompt_text.lower().strip()
    services = cfg.get("services", [])
    
    # 1. Wykrycie usługi
    target_srv = None
    if "premium" in p:
        target_srv = next((s for s in services if "premium" in s.get("id", "").lower()), None)
    elif "alu" in p:
        target_srv = next((s for s in services if "alu" in s.get("id", "").lower() and "premium" not in s.get("id", "").lower()), None)
    elif "bus" in p or "dostawcz" in p:
        target_srv = next((s for s in services if "bus" in s.get("id", "").lower()), None)
    elif "szybki" in p or "wyważ" in p:
        target_srv = next((s for s in services if "quick" in s.get("id", "").lower() or "szybki" in s.get("name", "").lower()), None)
    elif "stal" in p:
        target_srv = next((s for s in services if "steel" in s.get("id", "").lower() or "stal" in s.get("name", "").lower()), None)
    
    if not target_srv and services:
        target_srv = services[0]

    dur = target_srv.get("durationMinutes", 45) if target_srv else 45
    price = target_srv.get("price", 140) if target_srv else 140

    # 2. Stanowisko
    station = 0
    if "stanowisko 2" in p or "podnośnik b" in p or "st 2" in p or "st. 2" in p:
        station = 2
    elif "stanowisko 1" in p or "podnośnik a" in p or "st 1" in p or "st. 1" in p:
        station = 1

    # 3. Preferencje godzinowe (po 12-tej, po południu, rano, o 14:00)
    min_time_m = None
    max_time_m = None
    exact_time_m = None

    # Po godzinie X / po X
    m_po = re.search(r'po\s+(?:godz(?:inie|\.)?\s*)?(\d{1,2})(?::(\d{2}))?', p)
    if m_po:
        h = int(m_po.group(1))
        m = int(m_po.group(2)) if m_po.group(2) else 0
        min_time_m = h * 60 + m
    elif "po południu" in p or "popołudniu" in p or "po poludniu" in p:
        min_time_m = 12 * 60  # Po 12:00

    # Przed godziną X / rano
    m_przed = re.search(r'przed\s+(?:godz(?:iną|\.)?\s*)?(\d{1,2})(?::(\d{2}))?', p)
    if m_przed:
        h = int(m_przed.group(1))
        m = int(m_przed.group(2)) if m_przed.group(2) else 0
        max_time_m = h * 60 + m
    elif "rano" in p or "z rana" in p or "przed południem" in p or "przed poludniem" in p:
        max_time_m = 12 * 60  # Przed 12:00

    # Dokładna godzina (np. na 14:00, o 10:30)
    m_exact = re.search(r'(?:na|o|godz(?:ina|\.)?)\s+(\d{1,2}):(\d{2})', p)
    if not m_exact:
        m_exact = re.search(r'(?:o|na)\s+(\d{1,2})\s*(?:-ej|-tej|\.|\b)', p)
    if m_exact:
        eh = int(m_exact.group(1))
        em = int(m_exact.group(2)) if m_exact.lastindex >= 2 and m_exact.group(2) else 0
        if 7 <= eh <= 20:
            exact_time_m = eh * 60 + em

    # 4. Wykrycie daty i dnia tygodnia
    target_d = date.today()
    exact_day_only = False

    if "jutro" in p:
        target_d = date.today() + timedelta(days=1)
        exact_day_only = True
    elif "pojutrze" in p:
        target_d = date.today() + timedelta(days=2)
        exact_day_only = True
    else:
        weekdays_map = {
            "poniedział": 0, "wtorek": 1, "wtork": 1, "środ": 2, "srod": 2,
            "czwartek": 3, "czwartk": 3, "piątek": 4, "piatk": 4, "sobot": 5
        }
        for k, v in weekdays_map.items():
            if k in p:
                diff = (v - date.today().weekday()) % 7
                if diff == 0 and ("dziś" not in p and "dzisiaj" not in p):
                    diff = 7
                target_d = date.today() + timedelta(days=diff)
                exact_day_only = True
                break
        
        # Konkretna data z nazwą miesiąca (np. "15 listopada") - nie mylić z godziną "12-tej"!
        m_date_cal = re.search(r'(?:dnia\s+)?(\d{1,2})(?:-go|-ego)?\s+(stycz|lut|mar|kwie|maj|czerw|lip|sierp|wrze|pa[źz]dz|listopad|grud)', p)
        if m_date_cal and m_date_cal.group(1):
            try:
                target_d = target_d.replace(day=int(m_date_cal.group(1)))
                exact_day_only = True
            except Exception:
                pass

    # 5. Numer rejestracyjny (odrzucamy słowa bez cyfr typu 'NA JUTRO')
    plate = ""
    # Szukamy wyraźnego znacznika "nr rej. PRA1234", "rej: PRA 1234", "rejestracja WI12345"
    m_rej_direct = re.search(r'(?:nr\s*rej(?:\.|\:)?|rejestracja|nr|rej(?:\.|\:)?)\s*[:=]?\s*([A-Za-z]{1,3}\s*[0-9A-Za-z]{4,5})\b', prompt_text, re.IGNORECASE)
    if m_rej_direct:
        cand = m_rej_direct.group(1).strip().upper().replace(" ", "")
        if any(c.isdigit() for c in cand) and any(c.isalpha() for c in cand):
            if not any(w in cand for w in ["ALU", "BUS", "STAL", "PREMIUM", "KLIENT"]):
                plate = cand

    if not plate:
        plate_candidates = re.findall(r'\b([A-Z]{2,3})\s*([0-9][0-9A-Z]{3,4}|[0-9A-Z]{1,2}[0-9][0-9A-Z]{1,2})\b', prompt_text.upper())
        for p_pre, p_suf in plate_candidates:
            cand = f"{p_pre}{p_suf}".replace(" ", "")
            if cand not in ["ALU17", "ALU18", "BUS1", "STAL1"]:
                plate = cand
                break

    # 6. Akronim / Klient
    client_name = "KLIENT"
    # Sprawdzamy "Klient Olek", "Akronim: Olek", "dla Olka"
    m_client_direct = re.search(r'(?:klient|akronim|dla)\s*[:=-]?\s*([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9]+)', prompt_text, re.IGNORECASE)
    if m_client_direct:
        cand = m_client_direct.group(1).strip().capitalize()
        if cand.upper() not in ["KLIENT", "AKRONIM"]:
            client_name = cand
    else:
        # Sprawdzamy "wpisz Bolka..."
        m_wpisz = re.search(r'wpisz\s+([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]+)', prompt_text, re.IGNORECASE)
        if m_wpisz:
            cand = m_wpisz.group(1).strip().capitalize()
            stopwords = ["Na", "W", "Do", "Jutro", "Pojutrze", "Pierwszy", "Wolny", "Termin", "Piątek", "Sobota", "Poniedziałek", "Wtorek", "Środa", "Czwartek", "Alu", "Stal", "Premium", "Bus", "Szybki", "Stanowisko", "Podnośnik"]
            if cand not in stopwords:
                client_name = cand

    # 7. Wyszukanie slotu z uwzględnieniem pory dnia i stanowiska
    slot = find_first_free_slot(
        appointments, cfg, dur,
        start_from=target_d,
        station_pref=station,
        min_time_m=min_time_m,
        max_time_m=max_time_m,
        exact_time_m=exact_time_m,
        exact_day_only=exact_day_only
    )

    # Jeśli wybrane stanowisko było zajęte, a użytkownik nie wymusił go twardo, sprawdź drugie stanowisko
    if not slot and station != 0 and not exact_day_only:
        slot = find_first_free_slot(
            appointments, cfg, dur,
            start_from=target_d,
            station_pref=0,
            min_time_m=min_time_m,
            max_time_m=max_time_m,
            exact_time_m=exact_time_m,
            exact_day_only=exact_day_only
        )

    return {
        "service": target_srv,
        "slot": slot,
        "plate": plate,
        "client": client_name,
        "price": price,
        "duration": dur,
        "requested_date": target_d
    }

def get_service_info(service_name):
    s = str(service_name).lower()
    if "premium" in s:
        return "type-alupremium", "💎 AluPremium > 17 cali"
    elif "alu" in s:
        return "type-alu", "✨ Koła aluminiowe ≤ 17″"
    elif "bus" in s:
        return "type-bus", "🚐 Auto dostawcze (Bus)"
    elif "szybki" in s or "wyważ" in s:
        return "type-szybki", "⚡ Szybki serwis / wyważenie"
    return "type-stal", "🛞 Koła stalowe (osobowe)"

# Wczytujemy dane
db_data = load_db()
app_config = load_config()

# --- STAN SESJI ---
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "logged_user" not in st.session_state:
    st.session_state["logged_user"] = ""
if "show_login_modal" not in st.session_state:
    st.session_state["show_login_modal"] = False
if "cal_date" not in st.session_state:
    st.session_state["cal_date"] = date.today()
if "ai_proposed_visit" not in st.session_state:
    st.session_state["ai_proposed_visit"] = None
if "current_nav_page" not in st.session_state:
    st.session_state["current_nav_page"] = "deposits" if st.session_state.get("authenticated") else "public_cal"
if "dep_loc_filter" not in st.session_state:
    st.session_state["dep_loc_filter"] = "Wszystkie"
if "dep_receipt_id" not in st.session_state:
    st.session_state["dep_receipt_id"] = None
if "dep_confirm_release_id" not in st.session_state:
    st.session_state["dep_confirm_release_id"] = None
if "last_created_deposit" not in st.session_state:
    st.session_state["last_created_deposit"] = None

# Zgodność ze starszymi nazwami podstron depozytów
if st.session_state["authenticated"] and st.session_state.get("current_nav_page") in ("dashboard", "intake", "archive", "clients"):
    st.session_state["current_nav_page"] = "deposits"

# --- GÓRNY PASEK DLA NIEZALOGOWANYCH (W JEDNEJ LINII) ---
if not st.session_state["authenticated"]:
    header_col1, header_col2 = st.columns([3.5, 1.2])
    with header_col1:
        st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
        render_html("""
        <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span style="font-size:15px; font-weight:800; color:#f8fafc;">🛞 Twoje4Kola Jutrosin</span>
            <a href="tel:600223669" style="color:#38bdf8; font-weight:800; font-size:13.5px; text-decoration:none;">📞 600 223 669</a>
        </div>
        """)
    with header_col2:
        if not st.session_state["show_login_modal"]:
            if st.button("🔐 Zaloguj", use_container_width=True):
                st.session_state["show_login_modal"] = True
                st.rerun()
        else:
            if st.button("✕ Zamknij", use_container_width=True):
                st.session_state["show_login_modal"] = False
                st.rerun()

# --- OKIENKO LOGOWANIA (WYŁĄCZNIE GDY NIEZALOGOWANY I KLIKNIĘTO ZALOGUJ) ---
if not st.session_state["authenticated"] and st.session_state["show_login_modal"]:
    st.markdown("---")
    login_c1, login_c2, login_c3 = st.columns([1, 2, 1])
    with login_c2:
        st.markdown("#### 🔐 Logowanie do Panelu Warsztatu")
        login_email = st.text_input("Adres e-mail:", placeholder="Wpisz adres e-mail", key="input_login_email").strip().lower()
        login_password = st.text_input("Hasło dostępowe:", type="password", key="input_login_pass")
        
        b_log, b_close = st.columns(2)
        with b_log:
            st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
            log_sub = st.button("Zaloguj się →", type="primary", use_container_width=True)
        with b_close:
            log_cancel = st.button("Anuluj", use_container_width=True)

        if log_sub:
            allowed_list = app_config.get("allowedEmails", ["michal@twoje4kola.pl", "alert@itover.pl"])
            if isinstance(allowed_list, str):
                allowed_list = [x.strip().lower() for x in allowed_list.split(",") if x.strip()]
            else:
                allowed_list = [str(x).strip().lower() for x in allowed_list]

            is_email_valid = (
                bool(login_email) and
                login_email != "admin" and
                ("@" in login_email) and
                ("*" in allowed_list or login_email in allowed_list)
            )
            correct_password = str(app_config.get("adminPassword", "")).strip()

            if login_email == "admin" and login_password == "admin":
                st.error("Logowanie na domyślne konto admin/admin jest wyłączone.")
            elif not is_email_valid:
                st.error("Brak uprawnień dla podanego adresu e-mail.")
            elif not correct_password or login_password != correct_password:
                st.error("Nieprawidłowe hasło.")
            else:
                st.session_state["authenticated"] = True
                st.session_state["logged_user"] = login_email
                st.session_state["show_login_modal"] = False
                st.session_state["current_nav_page"] = "deposits"
                st.rerun()

        if log_cancel:
            st.session_state["show_login_modal"] = False
            st.rerun()
    st.markdown("---")

# --- NAWIGACJA PO ZALOGOWANIU: 1 LINIA (TERMINARZ | DEPOZYTY | ⚙️ | 🚪) ---
if st.session_state["authenticated"]:
    curr_pg = st.session_state.get("current_nav_page", "deposits")
    is_cal_active = (curr_pg == "admin_cal")
    is_dep_active = (curr_pg == "deposits")
    is_cfg_active = (curr_pg == "config")

    top_c1, top_c2, top_c3, top_c4 = st.columns([2.2, 2.2, 0.7, 0.7])
    with top_c1:
        st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
        cal_lbl = "● 📅 Terminarz" if is_cal_active else "📅 Terminarz"
        if st.button(cal_lbl, key="top_switch_cal", use_container_width=True, type="primary" if is_cal_active else "secondary"):
            st.session_state["current_nav_page"] = "admin_cal"
            st.rerun()
    with top_c2:
        dep_lbl = "● 📦 Depozyty" if is_dep_active else "📦 Depozyty"
        if st.button(dep_lbl, key="top_switch_dep", use_container_width=True, type="primary" if is_dep_active else "secondary"):
            st.session_state["current_nav_page"] = "deposits"
            st.rerun()
    with top_c3:
        if st.button("⚙️", key="top_switch_cfg", help="Konfiguracja, Słowniki i SMTP", use_container_width=True, type="primary" if is_cfg_active else "secondary"):
            st.session_state["current_nav_page"] = "config"
            st.rerun()
    with top_c4:
        if st.button("🚪", key="top_btn_logout", help="Wyloguj się", use_container_width=True):
            st.session_state["authenticated"] = False
            st.session_state["logged_user"] = ""
            st.session_state["show_login_modal"] = False
            st.session_state["current_nav_page"] = "public_cal"
            st.rerun()

    # Schowany pasek boczny (tylko opcje administracyjne i wylogowanie)
    st.sidebar.markdown("### 🛞 4KołaMag")
    if st.sidebar.button("📅 Terminarz wizyt", key="sb_cal", use_container_width=True, type="primary" if is_cal_active else "secondary"):
        st.session_state["current_nav_page"] = "admin_cal"
        st.rerun()
    if st.sidebar.button("📦 Depozyty opon", key="sb_dep", use_container_width=True, type="primary" if is_dep_active else "secondary"):
        st.session_state["current_nav_page"] = "deposits"
        st.rerun()
    if st.sidebar.button("👁️ Podgląd publiczny", key="sb_pub", use_container_width=True, type="primary" if curr_pg == "public_cal" else "secondary"):
        st.session_state["current_nav_page"] = "public_cal"
        st.rerun()
    if st.sidebar.button("⚙️ Konfiguracja & Słowniki", key="sb_cfg", use_container_width=True, type="primary" if curr_pg == "config" else "secondary"):
        st.session_state["current_nav_page"] = "config"
        st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.caption(f"👤 `{st.session_state['logged_user']}`")
    if st.sidebar.button("🚪 Wyloguj się", key="btn_side_logout", use_container_width=True):
        st.session_state["authenticated"] = False
        st.session_state["logged_user"] = ""
        st.session_state["show_login_modal"] = False
        st.session_state["current_nav_page"] = "public_cal"
        st.rerun()

active_page = st.session_state.get("current_nav_page", "public_cal") if st.session_state["authenticated"] else "public_cal"


# ==========================================================
# KOMPONENTY I WIDOKI KALENDARZA (KOMPAKTOWE KARTY + TYDZIEŃ)
# ==========================================================
def render_admin_app_card(app):
    css_cls, pretty_name = get_service_info(app.get("serviceName", ""))
    start_t = app.get("startTime", "00:00")
    end_t = app.get("endTime", "00:00")
    dur = app.get("durationMinutes", 45)
    plate = app.get("carLicensePlate", "Brak rej.")
    client = app.get("clientAcronym", "KLIENT")
    phone = app.get("clientPhone", "")
    price = app.get("price", 0)
    
    phone_txt = f"| 📞 {phone}" if phone else ""
    st.markdown(f"""
    <div class="app-card-box {css_cls}">
        <div class="card-top-row">
            <span class="time-badge">⏰ {start_t} – {end_t}</span>
            <span class="duration-badge">{dur} min</span>
        </div>
        <div class="service-badge">{pretty_name}</div>
        <div class="admin-app-details">
            <div>
                <span class="admin-plate-pill">🚗 {plate}</span>
                <span class="admin-client-pill">👤 {client}</span>
                <span style="font-size: 11px; color: #94a3b8;">{phone_txt}</span>
            </div>
            <span class="admin-price-pill">💰 {price:.0f} zł</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

def compute_free_intervals(st_apps, day_s, day_e, min_gap=15):
    """Zwraca listę wolnych przedziałów [(start_min, end_min)] na stanowisku."""
    intervals = []
    for app in sorted(st_apps, key=lambda x: x.get("startTime", "00:00")):
        try:
            ash, asm = map(int, app.get("startTime", "08:00").split(":"))
            aeh, aem = map(int, app.get("endTime", "09:00").split(":"))
            app_s = max(day_s, ash * 60 + asm)
            app_e = min(day_e, aeh * 60 + aem)
            if app_e > app_s:
                intervals.append((app_s, app_e))
        except Exception:
            pass

    intervals.sort(key=lambda x: x[0])
    merged = []
    for s, e in intervals:
        if not merged or s > merged[-1][1]:
            merged.append([s, e])
        else:
            merged[-1][1] = max(merged[-1][1], e)

    free_list = []
    cur = day_s
    for s, e in merged:
        if s - cur >= min_gap:
            free_list.append((cur, s))
        cur = max(cur, e)
    if day_e - cur >= min_gap:
        free_list.append((cur, day_e))
    return free_list

def render_station_timeline(st_apps, station_num, station_label, wh, is_admin=True):
    if not wh:
        render_html(f"""
        <div class="station-column-header">
            <div class="station-title">{station_label}</div>
            <div class="station-badge-count count-busy">Nieczynne</div>
        </div>
        """)
        st.caption("Warsztat nieczynny w wybranym dniu.")
        return

    sh, sm = map(int, wh.get("start", "08:00").split(":"))
    eh, em = map(int, wh.get("end", "18:00").split(":"))
    day_s = sh * 60 + sm
    day_e = eh * 60 + em
    total_m = max(60, day_e - day_s)

    free_slots = compute_free_intervals(st_apps, day_s, day_e, min_gap=15)
    free_m = sum(e - s for s, e in free_slots)
    busy_m = max(0, total_m - free_m)
    pct_free = int((free_m / total_m) * 100)
    pct_busy = 100 - pct_free

    # Nagłówek stanowiska
    if not is_admin:
        badge_txt = f"🟢 Wolne ({free_m // 60}h {free_m % 60:02d}m)" if free_slots else "Brak wolnych"
        render_html(f"""
        <div class="station-column-header" style="margin-bottom:5px; padding:6px 10px;">
            <div class="station-title" style="font-size:13px;">{station_label}</div>
            <div class="station-badge-count {'count-free' if free_slots else 'count-busy'}">{badge_txt}</div>
        </div>
        """)
    else:
        badge_txt = f"🟢 Wolne: {free_m // 60}h {free_m % 60:02d}m ({pct_free}%)"
        bar_grad = "linear-gradient(90deg, #38bdf8, #818cf8)" if station_num == 1 else "linear-gradient(90deg, #c084fc, #f472b6)"
        render_html(f"""
        <div class="station-column-header" style="margin-bottom:4px; padding:6px 10px;">
            <div class="station-title" style="font-size:13.5px;">{station_label}</div>
            <div class="station-badge-count {'count-busy' if busy_m > 0 else 'count-free'}">{badge_txt}</div>
        </div>
        <div style="width: 100%; height: 4px; background: rgba(255,255,255,0.08); border-radius: 3px; margin: 0 0 6px 0; overflow: hidden;">
            <div style="width: {pct_busy}%; height: 100%; background: {bar_grad}; border-radius: 3px;"></div>
        </div>
        """)

    # Stała rozwinięta siatka godzinowa (min..max godzin pracy) z białymi kreskami co pełną godzinę
    px_per_min = 0.85
    total_h_px = int(total_m * px_per_min) + 18

    grid_parts = []
    first_full_h = (day_s + 59) // 60
    last_full_h = day_e // 60
    for h in range(first_full_h, last_full_h + 1):
        top_px = int((h * 60 - day_s) * px_per_min)
        grid_parts.append(
            f'<div class="cal-hour-line" style="top:{top_px}px;"></div>'
            f'<div class="cal-hour-label" style="top:{top_px + 1}px;">{h:02d}:00</div>'
        )

    event_parts = []
    if not is_admin:
        # Podgląd publiczny: wyłącznie zielone wolne sloty na stałej siatce godzinowej
        for fs_s, fs_e in free_slots:
            top_px = int((fs_s - day_s) * px_per_min) + 1
            h_px = max(20, int((fs_e - fs_s) * px_per_min) - 2)
            gap = fs_e - fs_s
            gap_txt = f"{gap // 60}h {gap % 60:02d}m" if gap >= 60 else f"{gap}m"
            event_parts.append(
                f'<div class="cal-event-block cal-free-pub" style="top:{top_px}px; height:{h_px}px;">'
                f'<div class="cal-ev-row1"><span>🟢 <strong>{fs_s//60:02d}:{fs_s%60:02d}–{fs_e//60:02d}:{fs_e%60:02d}</strong></span><span>Wolny ({gap_txt})</span></div>'
                f'</div>'
            )
    else:
        # Widok Admina: kompaktowe kafelki wizyt dokładnie na swoich godzinach
        for app in sorted(st_apps, key=lambda x: x.get("startTime", "00:00")):
            try:
                ash, asm = map(int, app.get("startTime", "08:00").split(":"))
                aeh, aem = map(int, app.get("endTime", "09:00").split(":"))
                app_s = ash * 60 + asm
                app_e = aeh * 60 + aem
            except Exception:
                continue
            clamped_s = max(day_s, min(day_e, app_s))
            clamped_e = max(clamped_s + 15, min(day_e, app_e))
            top_px = int((clamped_s - day_s) * px_per_min) + 1
            h_px = max(24, int((clamped_e - clamped_s) * px_per_min) - 2)

            css_cls, pretty_name = get_service_info(app.get("serviceName", ""))
            plate = html_lib.escape(str(app.get("carLicensePlate", "") or "Brak"))
            client = html_lib.escape(str(app.get("clientAcronym", "") or "KLIENT"))
            phone = html_lib.escape(str(app.get("clientPhone", "") or ""))
            price = float(app.get("price", 0) or 0)
            ph_part = f" • 📞{phone}" if phone else ""
            time_str = f"{app.get('startTime','')}–{app.get('endTime','')}"

            if h_px < 34:
                # Bardzo kompaktowy 1-liniowy kafelek (np. 30 min)
                event_parts.append(
                    f'<div class="cal-event-block {css_cls}" style="top:{top_px}px; height:{h_px}px;">'
                    f'<div class="cal-ev-row1"><span><strong>{time_str}</strong> 🚗{plate} ({client})</span><span style="color:#34d399; font-weight:800;">{price:.0f}zł</span></div>'
                    f'</div>'
                )
            else:
                event_parts.append(
                    f'<div class="cal-event-block {css_cls}" style="top:{top_px}px; height:{h_px}px;">'
                    f'<div class="cal-ev-row1"><span><strong>{time_str}</strong> • {html_lib.escape(pretty_name)}</span><span style="color:#34d399; font-weight:800;">{price:.0f} zł</span></div>'
                    f'<div class="cal-ev-row2"><span>🚗 <strong>{plate}</strong> • 👤 {client}{ph_part}</span></div>'
                    f'</div>'
                )

    timeline_html = (
        f'<div class="cal-timeline-wrap" style="height:{total_h_px}px;">'
        + "".join(grid_parts)
        + "".join(event_parts)
        + '</div>'
    )
    render_html(timeline_html)

def render_week_view(current_date, appointments, cfg, is_admin=True):
    start_of_week = current_date - timedelta(days=current_date.weekday())
    end_of_week = start_of_week + timedelta(days=5)

    # Przyciski tygodnia w jednej linii nawet na telefonie
    wn1, wn2, wn3 = st.columns(3)
    with wn1:
        st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
        if st.button("◀ Poprz.", key=f"wk_prev_{'adm' if is_admin else 'pub'}", use_container_width=True):
            st.session_state["cal_date"] -= timedelta(days=7)
            st.rerun()
    with wn2:
        if st.button("Ten tydz.", key=f"wk_curr_{'adm' if is_admin else 'pub'}", use_container_width=True):
            st.session_state["cal_date"] = date.today()
            st.rerun()
    with wn3:
        if st.button("Nast. ▶", key=f"wk_next_{'adm' if is_admin else 'pub'}", use_container_width=True):
            st.session_state["cal_date"] += timedelta(days=7)
            st.rerun()

    week_num = start_of_week.isocalendar()[1]
    render_html(f"""
    <div style="margin: 4px 0 8px 0; font-size: 13.5px; font-weight: 800; color: #38bdf8;">
        🗓️ Tydzień {week_num}: {start_of_week.strftime('%d.%m')} – {end_of_week.strftime('%d.%m.%Y')}
    </div>
    """)

    week_apps = []
    for day_offset in range(6):
        d_check = (start_of_week + timedelta(days=day_offset)).strftime("%Y-%m-%d")
        week_apps.extend([a for a in appointments if a.get("date") == d_check])

    tot_week_rev = sum(float(a.get("price", 0)) for a in week_apps)
    
    if is_admin:
        wm1, wm2, wm3 = st.columns(3)
        with wm1:
            st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
            render_html(f"""
            <div class="compact-metric-card">
                <div class="metric-card-label">Wizyty tydz.</div>
                <div class="metric-card-value">{len(week_apps)} aut</div>
            </div>
            """)
        with wm2:
            render_html(f"""
            <div class="compact-metric-card">
                <div class="metric-card-label">Wartość tydz.</div>
                <div class="metric-card-value" style="color: #34d399;">{tot_week_rev:.0f} zł</div>
            </div>
            """)
        with wm3:
            render_html(f"""
            <div class="compact-metric-card">
                <div class="metric-card-label">Śr. / dzień</div>
                <div class="metric-card-value">{len(week_apps)/6:.1f}</div>
            </div>
            """)

    w_cols = st.columns(6)
    short_days = ["Poniedziałek", "Wtorek", "Środa", "Czwartek", "Piątek", "Sobota"]

    for idx in range(6):
        d = start_of_week + timedelta(days=idx)
        d_str = d.strftime("%Y-%m-%d")
        d_apps = [a for a in appointments if a.get("date") == d_str]
        wh = get_working_hours(d, cfg)

        is_today = (d == date.today())
        is_selected = (d == current_date)
        col_cls = "week-col-box"
        if is_today:
            col_cls += " is-today"
        if is_selected:
            col_cls += " is-selected"

        with w_cols[idx]:
            if not wh:
                render_html(f"""
                <div class="{col_cls}">
                    <div class="week-header-title">{short_days[idx]}</div>
                    <div class="week-header-sub">{d.strftime('%d.%m')} | Nieczynne</div>
                </div>
                """)
                continue

            sh, sm = map(int, wh.get("start", "08:00").split(":"))
            eh, em = map(int, wh.get("end", "18:00").split(":"))
            day_s = sh * 60 + sm
            day_e = eh * 60 + em

            st1_d = [a for a in d_apps if int(a.get("station", 1)) == 1]
            st2_d = [a for a in d_apps if int(a.get("station", 1)) == 2]
            free_1 = compute_free_intervals(st1_d, day_s, day_e, min_gap=15)
            free_2 = compute_free_intervals(st2_d, day_s, day_e, min_gap=15)
            free_m = sum(e - s for s, e in free_1) + sum(e - s for s, e in free_2)
            free_txt = f"🟢 Wolne: {free_m // 60}h {free_m % 60:02d}m"
            hours_txt = f"{wh.get('start')}–{wh.get('end')}"
            today_badge = " <span style='color:#38bdf8;'>(DZIŚ)</span>" if is_today else ""

            if is_admin:
                render_html(f"""
                <div class="{col_cls}">
                    <div class="week-header-title">{short_days[idx]}{today_badge}</div>
                    <div class="week-header-sub">{d.strftime('%d.%m')} | {hours_txt}</div>
                    <div class="week-badge-free">{free_txt} | 🚗 {len(d_apps)}</div>
                </div>
                """)
                for app in sorted(d_apps, key=lambda x: x.get("startTime", "")):
                    st_num = int(app.get("station", 1))
                    cls_s = "st2" if st_num == 2 else "st1"
                    render_html(f"""
                    <div class="week-mini-app {cls_s}">
                        <strong>⏰ {app.get('startTime')}</strong> [St.{st_num}]<br>
                        🚗 {html_lib.escape(str(app.get('carLicensePlate', 'Brak')))} ({html_lib.escape(str(app.get('clientAcronym', 'Klient')))})
                    </div>
                    """)
            else:
                # Widok publiczny tygodnia: TYLKO wolne sloty, bez zajętych wizyt!
                render_html(f"""
                <div class="{col_cls}">
                    <div class="week-header-title">{short_days[idx]}{today_badge}</div>
                    <div class="week-header-sub">{d.strftime('%d.%m.%Y')}</div>
                    <div class="week-badge-free">{free_txt}</div>
                </div>
                """)
                for s_i, e_i in free_1:
                    render_html(f"""<div class="free-slot-card" style="padding:2px 6px; font-size:10px;"><span>St.1: <strong>{s_i//60:02d}:{s_i%60:02d}–{e_i//60:02d}:{e_i%60:02d}</strong></span></div>""")
                for s_i, e_i in free_2:
                    render_html(f"""<div class="free-slot-card" style="padding:2px 6px; font-size:10px;"><span>St.2: <strong>{s_i//60:02d}:{s_i%60:02d}–{e_i//60:02d}:{e_i%60:02d}</strong></span></div>""")

            if st.button("Dzień 🔍", key=f"wk_jump_{'adm' if is_admin else 'pub'}_{d_str}", use_container_width=True):
                st.session_state["cal_date"] = d
                if is_admin:
                    st.session_state["adm_date_picker"] = d
                    st.session_state["adm_view_mode_toggle"] = "📆 Dzień"
                else:
                    st.session_state["pub_view_mode_toggle"] = "📆 Dzień"
                st.rerun()


# ==========================================================
# 1. PODGLĄD PUBLICZNY (SAM KALENDARZ WOLNYCH SLOTÓW, BEZ LEGENDY I SZCZEGÓŁÓW)
# ==========================================================
if active_page == "public_cal":
    # Kompaktowy przełącznik Dzień / Tydzień w jednej linii z datą
    pv1, pv2 = st.columns([1.6, 1.4])
    with pv1:
        st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
        pub_view_mode = st.radio("Widok:", ["📆 Dzień", "🗓️ Tydzień"], horizontal=True, key="pub_view_mode_toggle", label_visibility="collapsed")
    with pv2:
        chosen_d = st.date_input("Wybierz dzień:", value=st.session_state["cal_date"], label_visibility="collapsed")
        if chosen_d != st.session_state["cal_date"]:
            st.session_state["cal_date"] = chosen_d
            st.rerun()

    if pub_view_mode == "🗓️ Tydzień":
        render_week_view(st.session_state["cal_date"], db_data.get("appointments", []), app_config, is_admin=False)
    else:
        # Przyciski Wczoraj, Dziś, Jutro — małe i ZAWSZE w jednej linii!
        nav_c1, nav_c2, nav_c3 = st.columns(3)
        with nav_c1:
            st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
            if st.button("◀ Wczoraj", key="pub_prev_d", use_container_width=True):
                st.session_state["cal_date"] -= timedelta(days=1)
                st.rerun()
        with nav_c2:
            if st.button("Dziś", key="pub_today_d", use_container_width=True):
                st.session_state["cal_date"] = date.today()
                st.rerun()
        with nav_c3:
            if st.button("Jutro ▶", key="pub_next_d", use_container_width=True):
                st.session_state["cal_date"] += timedelta(days=1)
                st.rerun()

        date_str = st.session_state["cal_date"].strftime("%Y-%m-%d")
        polish_weekdays = ["Poniedziałek", "Wtorek", "Środa", "Czwartek", "Piątek", "Sobota", "Niedziela"]
        polish_months = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września", "października", "listopada", "grudnia"]
        day_name = polish_weekdays[st.session_state["cal_date"].weekday()]
        month_name = polish_months[st.session_state["cal_date"].month - 1]
        formatted_date_title = f"{day_name}, {st.session_state['cal_date'].day} {month_name} {st.session_state['cal_date'].year}"

        render_html(f"""<div style="font-size:15.5px; font-weight:800; color:#f8fafc; margin:6px 0 8px 0;">📅 Wolne terminy — {formatted_date_title}</div>""")

        appointments = db_data.get("appointments", [])
        day_apps = [a for a in appointments if a.get("date") == date_str]
        st1_apps = [a for a in day_apps if int(a.get("station", 1)) == 1]
        st2_apps = [a for a in day_apps if int(a.get("station", 1)) == 2]
        wh = get_working_hours(st.session_state["cal_date"], app_config)

        col_st1, col_st2 = st.columns(2)
        with col_st1:
            render_station_timeline(st1_apps, 1, "🚗 Stanowisko 1", wh, is_admin=False)
        with col_st2:
            render_station_timeline(st2_apps, 2, "🚙 Stanowisko 2", wh, is_admin=False)


# ==========================================================
# 2. KALENDARZ WIZYT (ADMIN DLA ZALOGOWANYCH)
# ==========================================================
elif active_page == "admin_cal" and st.session_state["authenticated"]:
    apps = db_data.get("appointments", [])
    d_str = st.session_state["cal_date"].strftime("%Y-%m-%d")
    matching = [a for a in apps if a.get("date") == d_str]
    total_rev = sum(float(a.get("price", 0)) for a in matching)
    st1_apps = [a for a in matching if int(a.get("station", 1)) == 1]
    st2_apps = [a for a in matching if int(a.get("station", 1)) == 2]

    def _shift_adm_date(delta_days):
        new_d = st.session_state["cal_date"] + timedelta(days=delta_days)
        st.session_state["cal_date"] = new_d
        st.session_state["adm_date_picker"] = new_d

    def _set_adm_today():
        today_d = date.today()
        st.session_state["cal_date"] = today_d
        st.session_state["adm_date_picker"] = today_d

    def _on_adm_picker_change():
        st.session_state["cal_date"] = st.session_state["adm_date_picker"]

    if "adm_date_picker" not in st.session_state:
        st.session_state["adm_date_picker"] = st.session_state["cal_date"]

    adm_v_col1, adm_v_col2 = st.columns([1.6, 1.4])
    with adm_v_col1:
        st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
        admin_view_mode = st.radio("Widok kalendarza:", ["📆 Dzień", "🗓️ Tydzień"], horizontal=True, key="adm_view_mode_toggle", label_visibility="collapsed")
    with adm_v_col2:
        st.date_input("Dzień kalendarza:", key="adm_date_picker", on_change=_on_adm_picker_change, label_visibility="collapsed")

    if admin_view_mode == "🗓️ Tydzień":
        render_week_view(st.session_state["cal_date"], apps, app_config, is_admin=True)
    else:
        # Nawigacja dniami kalendarza dla Admina — małe przyciski W JEDNEJ LINII
        nav_adm1, nav_adm2, nav_adm3 = st.columns(3)
        with nav_adm1:
            st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
            st.button("◀ Wczoraj", key="adm_prev_d", on_click=_shift_adm_date, args=(-1,), use_container_width=True)
        with nav_adm2:
            st.button("Dziś", key="adm_today_d", on_click=_set_adm_today, use_container_width=True)
        with nav_adm3:
            st.button("Jutro ▶", key="adm_next_d", on_click=_shift_adm_date, args=(1,), use_container_width=True)

        polish_weekdays = ["Poniedziałek", "Wtorek", "Środa", "Czwartek", "Piątek", "Sobota", "Niedziela"]
        polish_months = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września", "października", "listopada", "grudnia"]
        
        day_name = polish_weekdays[st.session_state["cal_date"].weekday()]
        month_name = polish_months[st.session_state["cal_date"].month - 1]
        formatted_adm_title = f"{day_name}, {st.session_state['cal_date'].day} {month_name} {st.session_state['cal_date'].year}"

        wh = get_working_hours(st.session_state["cal_date"], app_config)

        # Metryki dnia (kompaktowe)
        m_col1, m_col2, m_col3 = st.columns(3)
        m_col1.markdown(f"""
        <div class="compact-metric-card">
            <div class="metric-card-label">📅 {day_name}, {st.session_state['cal_date'].strftime('%d.%m.%Y')}</div>
            <div class="metric-card-value">{len(matching)} aut</div>
        </div>
        """, unsafe_allow_html=True)
        m_col2.markdown(f"""
        <div class="compact-metric-card">
            <div class="metric-card-label">Suma wartości usług</div>
            <div class="metric-card-value" style="color: #34d399;">{total_rev:.0f} zł</div>
        </div>
        """, unsafe_allow_html=True)
        m_col3.markdown(f"""
        <div class="compact-metric-card">
            <div class="metric-card-label">Obłożenie stanowisk</div>
            <div class="metric-card-value" style="font-size: 15px;">St.1: {len(st1_apps)} | St.2: {len(st2_apps)}</div>
        </div>
        """, unsafe_allow_html=True)

        # --- WIZUALNY PODGLĄD 2 STANOWISK BEZPOŚREDNIO W PANELU ADMINA ---
        st.markdown("#### 🚗 Wizualny Podgląd Obłożenia Stanowisk w tym dniu")

        col_adm_st1, col_adm_st2 = st.columns(2)
        with col_adm_st1:
            render_station_timeline(st1_apps, 1, "🚗 Stanowisko 1 (Podnośnik A)", wh, is_admin=True)

        with col_adm_st2:
            render_station_timeline(st2_apps, 2, "🚙 Stanowisko 2 (Podnośnik B)", wh, is_admin=True)

    st.markdown("---")

    # --- ZAKŁADKI OPERACYJNE: REJESTRACJA, POPRAWA, AI, WOLNY TERMIN, WSPÓLNI KLIENCI ---
    all_clients_shared = db_data.get("clients", [])
    tab_new, tab_edit, tab_ai, tab_quick, tab_cal_cli, tab_table = st.tabs([
        "➕ Nowa Wizyta",
        f"✏️ Popraw / Usuń ({len(matching)})",
        "🤖 Asystent AI",
        "⚡ Wolny Termin",
        f"👥 Klienci ({len(all_clients_shared)})",
        "📋 Tabela Dnia"
    ])

    # ZAKŁADKA A: REJESTRACJA NOWEJ WIZYTY RĘCZNIE (ZE WSPÓLNĄ BAZĄ KLIENTÓW)
    with tab_new:
        prefill = st.session_state.get("form_prefill", {})
        if prefill:
            pref_d = prefill.get("date")
            pref_d_txt = pref_d.strftime("%Y-%m-%d") if isinstance(pref_d, (date, datetime)) else str(pref_d or "")
            st.info(f"📋 **Wypełniono danymi terminu:** Data: **{pref_d_txt}**, Godz: **{prefill.get('start')}**, Stanowisko: **{prefill.get('station')}**, Usługa: **{prefill.get('service', {}).get('name', 'Wybrana')}**")

        # Szybki wybór ze wspólnej bazy klientów (Depozyty + Kalendarz)
        cal_cli_opts = ["➕ Wpisz ręcznie / nowy klient"] + [
            f"{c.get('acronym', '')} | {c.get('phone', '') or 'brak tel.'} | {', '.join(c.get('plates', [])[:3])}"
            for c in sorted(all_clients_shared, key=lambda x: str(x.get("acronym", "")).lower())
        ]
        cal_cli_map = {
            f"{c.get('acronym', '')} | {c.get('phone', '') or 'brak tel.'} | {', '.join(c.get('plates', [])[:3])}": c
            for c in all_clients_shared
        }
        picked_cal_cli_lbl = st.selectbox(
            "👤 Podpowiedź ze wspólnej bazy klientów (opcjonalnie):",
            options=cal_cli_opts,
            key="cal_shared_cli_picker"
        )
        picked_cal_cli = cal_cli_map.get(picked_cal_cli_lbl)

        # Informacja, jeśli wybrany klient ma aktywne opony w przechowalni!
        if picked_cal_cli:
            cli_acr_low = str(picked_cal_cli.get("acronym", "")).strip().lower()
            cli_deps = [d for d in db_data.get("deposits", []) if str(d.get("clientName", "")).strip().lower() == cli_acr_low]
            if cli_deps:
                dep_summaries = [
                    f"**{d.get('location')}** ({d.get('carLicensePlate')} • {d.get('tireSize') or 'opony'} {d.get('tireBrand') or ''} • #{get_deposit_code(d)})"
                    for d in cli_deps
                ]
                st.success(f"📦 Klient ma opony w magazynie: " + " | ".join(dep_summaries))

        def_plate_val = prefill.get("plate", "")
        def_client_val = prefill.get("client", "")
        def_phone_val = prefill.get("phone", "")
        if picked_cal_cli:
            def_client_val = str(picked_cal_cli.get("acronym", ""))
            def_phone_val = str(picked_cal_cli.get("phone", "") or "")
            pls_c = picked_cal_cli.get("plates", [])
            if pls_c:
                def_plate_val = pls_c[0]

        with st.form("manual_appointment_form"):
            fa0, fa1, fa2 = st.columns([1, 1, 1])
            init_date = prefill.get("date") if prefill.get("date") else st.session_state["cal_date"]
            if not isinstance(init_date, date):
                init_date = date.today()
            a_date = fa0.date_input("Data wizyty *:", value=init_date)
            a_plate = fa1.text_input("Numer Rejestracyjny *", value=def_plate_val).upper().strip()
            a_client = fa2.text_input("Akronim / Imię Klienta *", value=def_client_val, placeholder="np. Nowak")

            fa3, fa4, fa5 = st.columns(3)
            a_phone = fa3.text_input("Telefon kontaktowy", value=def_phone_val, placeholder="np. 600 123 456")

            services = app_config.get("services", [])
            srv_opts = {f"{s.get('name')} - {s.get('price')} zł ({s.get('durationMinutes')} min)": s for s in services}
            srv_keys = list(srv_opts.keys())
            pref_srv_id = prefill.get("service", {}).get("id")
            def_srv_idx = 0
            if pref_srv_id:
                for idx_s, sk in enumerate(srv_keys):
                    if srv_opts[sk].get("id") == pref_srv_id:
                        def_srv_idx = idx_s
                        break
            chosen_srv_key = fa4.selectbox("Wybierz usługę:", srv_keys, index=def_srv_idx)
            selected_srv = srv_opts[chosen_srv_key]

            a_station = fa5.selectbox(
                "Stanowisko:",
                [1, 2],
                index=1 if prefill.get("station") == 2 else 0,
                format_func=lambda x: f"Stanowisko {x} (Podnośnik {'A' if x==1 else 'B'})"
            )

            fa6, fa7, fa8 = st.columns(3)
            a_start = fa6.text_input("Godzina rozpoczęcia (HH:MM):", value=prefill.get("start", "09:00"))
            dur = selected_srv.get("durationMinutes", 45)
            default_p = prefill.get("service", {}).get("price", selected_srv.get("price", 140))
            a_price = fa7.number_input("Cena usługi (PLN):", value=float(default_p), step=10.0)

            try:
                sh, sm = map(int, a_start.split(":"))
                end_m_calc = sh * 60 + sm + dur
                calc_end_str = f"{end_m_calc // 60:02d}:{end_m_calc % 60:02d}"
            except Exception:
                calc_end_str = "09:45"

            fa8.info(f"⏱️ **Czas trwania:** {dur} min | ⏰ **Koniec:** {calc_end_str}")

            if st.form_submit_button("💾 Dodaj wizytę do kalendarza", type="primary", use_container_width=True):
                if not a_plate or not a_client:
                    st.error("Wpisz numer rejestracyjny i nazwisko/akronim klienta.")
                else:
                    saved_date_str = a_date.strftime("%Y-%m-%d")
                    new_app = {
                        "id": f"app_{int(datetime.now().timestamp())}",
                        "date": saved_date_str,
                        "startTime": a_start,
                        "endTime": calc_end_str,
                        "station": int(a_station),
                        "carLicensePlate": a_plate,
                        "clientAcronym": a_client,
                        "clientPhone": a_phone,
                        "serviceId": selected_srv.get("id", "srv"),
                        "serviceName": selected_srv.get("name"),
                        "durationMinutes": dur,
                        "price": float(a_price),
                        "status": "planned"
                    }
                    db_data["appointments"].append(new_app)
                    upsert_client(db_data, acronym=a_client, phone=a_phone, plate=a_plate, add_plate=True)
                    save_db(db_data)
                    st.session_state["cal_date"] = a_date
                    st.session_state["form_prefill"] = {}
                    st.success(f"Dodano wizytę dla {a_plate} na dzień {saved_date_str}!")
                    st.rerun()

    # ZAKŁADKA B: POPRAW / USUŃ WIZYTĘ
    with tab_edit:
        if matching:
            del_opts = {f"{a.get('startTime')}-{a.get('endTime')} | St.{a.get('station')} | {a.get('carLicensePlate') or 'Brak rej.'} ({a.get('clientAcronym')}) - {a.get('serviceName')}": a.get("id") for a in matching}
            chosen_app_label = st.selectbox("Wybierz wizytę do poprawy:", list(del_opts.keys()), key="chosen_edit_app")
            chosen_app_id = del_opts[chosen_app_label]
            target_app = next((a for a in apps if a.get("id") == chosen_app_id), None)

            if target_app:
                with st.form("edit_appointment_form"):
                    ec1, ec2, ec3 = st.columns(3)
                    new_plate = ec1.text_input("Numer Rejestracyjny:", value=target_app.get("carLicensePlate", "")).upper().strip()
                    new_client = ec2.text_input("Akronim / Imię Klienta:", value=target_app.get("clientAcronym", "")).strip()
                    new_phone = ec3.text_input("Telefon kontaktowy:", value=target_app.get("clientPhone", "")).strip()

                    ec4, ec5, ec6 = st.columns(3)
                    services = app_config.get("services", [])
                    srv_opts_edit = {s.get("name", s.get("id")): s for s in services}
                    curr_srv_name = target_app.get("serviceName", "")
                    srv_index = 0
                    for idx, sname in enumerate(srv_opts_edit.keys()):
                        if sname == curr_srv_name:
                            srv_index = idx
                            break
                    selected_edit_srv_name = ec4.selectbox("Usługa:", list(srv_opts_edit.keys()), index=srv_index)
                    selected_edit_srv = srv_opts_edit[selected_edit_srv_name]

                    curr_station = int(target_app.get("station", 1))
                    new_station = ec5.selectbox("Stanowisko:", [1, 2], index=0 if curr_station == 1 else 1, format_func=lambda x: f"Stanowisko {x} (Podnośnik {'A' if x==1 else 'B'})"
                    )
                    
                    status_list = ["planned", "completed", "cancelled"]
                    curr_st_val = target_app.get("status", "planned")
                    st_idx = status_list.index(curr_st_val) if curr_st_val in status_list else 0
                    new_status = ec6.selectbox("Status wizyty:", status_list, index=st_idx, format_func=lambda x: "Zaplanowana" if x=="planned" else ("Zrealizowana" if x=="completed" else "Odwołana"))

                    ec7, ec8, ec9 = st.columns(3)
                    new_start = ec7.text_input("Godzina rozpoczęcia (HH:MM):", value=target_app.get("startTime", "08:00"))
                    new_end = ec8.text_input("Godzina zakończenia (HH:MM):", value=target_app.get("endTime", "09:00"))
                    new_price = ec9.number_input("Cena usługi (PLN):", value=float(target_app.get("price", 140)), step=10.0)

                    b_save_edit, b_del_edit = st.columns(2)
                    save_clicked = b_save_edit.form_submit_button("💾 Zapisz poprawki wizyty", type="primary", use_container_width=True)
                    if save_clicked:
                        target_app["carLicensePlate"] = new_plate
                        target_app["clientAcronym"] = new_client
                        target_app["clientPhone"] = new_phone
                        target_app["serviceName"] = selected_edit_srv.get("name")
                        target_app["serviceId"] = selected_edit_srv.get("id")
                        target_app["station"] = int(new_station)
                        target_app["status"] = new_status
                        target_app["startTime"] = new_start
                        target_app["endTime"] = new_end
                        target_app["price"] = float(new_price)
                        upsert_client(db_data, acronym=new_client, phone=new_phone, plate=new_plate, add_plate=True)
                        save_db(db_data)
                        st.success("✅ Pomyślnie zaktualizowano dane wizyty!")
                        st.rerun()

                if st.button("🗑️ Usuń tę wizytę z kalendarza", type="secondary", use_container_width=True):
                    db_data["appointments"] = [a for a in apps if a.get("id") != chosen_app_id]
                    save_db(db_data)
                    st.success("Usunięto wizytę.")
                    st.rerun()
        else:
            st.info("Brak zapisanych wizyt w tym dniu do edycji.")

    # ZAKŁADKA C: ASYSTENT AI
    with tab_ai:
        st.markdown("""
        <p style="font-size: 13px; color: #94a3b8; margin-bottom: 8px;">
            Wpisz polecenie w języku naturalnym, np. <em>"sobota po południu nr rej. PRA1234 Klient Olek"</em> lub <em>"wpisz Bolka na najbliższy poniedziałek na Alu Premium pierwszy wolny termin, ale po godzinie 12-tej"</em>
        </p>
        """, unsafe_allow_html=True)

        chip_c1, chip_c2, chip_c3 = st.columns(3)
        if chip_c1.button("⚡ Sobota po południu PRA1234 Olek", use_container_width=True):
            st.session_state["ai_cmd_input"] = "sobota po południu nr rej. PRA1234 Klient Olek"
        if chip_c2.button("🔍 Poniedziałek po 12:00 (Alu)", use_container_width=True):
            st.session_state["ai_cmd_input"] = "wpisz Bolka na najbliższy poniedziałek na Alu Premium pierwszy wolny termin, ale po godzinie 12-tej"
        if chip_c3.button("📅 Jutro 14:00 Koła stalowe", use_container_width=True):
            st.session_state["ai_cmd_input"] = "jutro na 14:00 koła stalowe Klient Nowak PRA9999"

        cmd_val = st.text_area(
            "Polecenie dla Asystenta:",
            value=st.session_state.get("ai_cmd_input", "sobota po południu nr rej. PRA1234 Klient Olek"),
            height=70
        )

        ac_c1, ac_c2 = st.columns([1, 2])
        if ac_c1.button("✨ Wykonaj polecenie dla Agenta", type="primary", use_container_width=True):
            res = parse_ai_prompt(cmd_val, db_data.get("appointments", []), app_config)
            if res and res.get("slot"):
                # Automatyczne uzupełnienie brakujących danych ze wspólnej bazy klientów
                m_cli = find_matching_client(all_clients_shared, res.get("client", ""), "", res.get("plate", ""))
                if m_cli:
                    if not res.get("plate") and m_cli.get("plates"):
                        res["plate"] = m_cli["plates"][0]
                    if (not res.get("client") or res.get("client") == "KLIENT") and m_cli.get("acronym"):
                        res["client"] = m_cli["acronym"]
                    res["phone"] = m_cli.get("phone", "")
                st.session_state["ai_proposed_visit"] = res
            else:
                req_d = res.get("requested_date", date.today()).strftime("%Y-%m-%d") if res else ""
                st.warning(f"Brak wolnego terminu w wybranym dniu ({req_d}) z uwzględnieniem wskazanej pory (np. po 12:00).")

        if st.session_state.get("ai_proposed_visit"):
            prop = st.session_state["ai_proposed_visit"]
            pslot = prop["slot"]
            psrv = prop["service"]
            st.markdown(f"""
            <div class="slot-result-card">
                <div class="slot-result-title">🤖 Agent znalazł termin i przygotował wizytę!</div>
                <div style="font-size: 14px; color: #e2e8f0; line-height: 1.6;">
                    Znalazłem wolny termin na <strong>{pslot['date']}</strong> w godzinach <strong>{pslot['startTime']} – {pslot['endTime']}</strong> ({pslot['durationMinutes']} min).<br>
                    Stanowisko: <strong>Stanowisko {pslot['station']} (Podnośnik {'A' if pslot['station']==1 else 'B'})</strong> | Usługa: <strong>{psrv.get('name')}</strong> | Cena: <strong style="color: #38bdf8;">{prop['price']} zł</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)

            prop_c1, prop_c2, prop_c3 = st.columns(3)
            final_plate = prop_c1.text_input("Numer rejestracyjny:", value=prop.get("plate", ""), key="ai_final_plate").upper().strip()
            final_client = prop_c2.text_input("Akronim / Klient:", value=prop.get("client", "KLIENT"), key="ai_final_client").strip()
            final_phone = prop_c3.text_input("Telefon (opcjonalnie):", value=prop.get("phone", ""), key="ai_final_phone").strip()

            prop_save_c1, prop_save_c2 = st.columns([1, 1])
            if prop_save_c1.button("✓ Zapisz i dodaj tę wizytę do kalendarza", type="primary", use_container_width=True):
                new_app = {
                    "id": f"app_{int(datetime.now().timestamp())}",
                    "date": pslot["date"],
                    "startTime": pslot["startTime"],
                    "endTime": pslot["endTime"],
                    "station": int(pslot["station"]),
                    "carLicensePlate": final_plate,
                    "clientAcronym": final_client,
                    "clientPhone": final_phone,
                    "serviceId": psrv.get("id", "srv"),
                    "serviceName": psrv.get("name"),
                    "durationMinutes": int(pslot["durationMinutes"]),
                    "price": float(prop["price"]),
                    "status": "planned"
                }
                db_data["appointments"].append(new_app)
                upsert_client(db_data, acronym=final_client, phone=final_phone, plate=final_plate, add_plate=True)
                save_db(db_data)
                st.session_state["ai_proposed_visit"] = None
                st.session_state["cal_date"] = datetime.strptime(pslot["date"], "%Y-%m-%d").date()
                st.success("Pomyślnie dodano wizytę!")
                st.rerun()

            if prop_save_c2.button("Anuluj", use_container_width=True):
                st.session_state["ai_proposed_visit"] = None
                st.rerun()

    # ZAKŁADKA D: SZUKAJ WOLNEGO TERMINU
    with tab_quick:
        sf_c1, sf_c2, sf_c3, sf_c4 = st.columns([2, 1, 1, 1])
        services = app_config.get("services", [])
        srv_opts = {f"{s.get('name')} ({s.get('price')} zł, {s.get('durationMinutes')}m)": s for s in services}
        chosen_sf_srv = sf_c1.selectbox("Wybierz usługę:", list(srv_opts.keys()))
        target_sf_obj = srv_opts[chosen_sf_srv]
        sf_st = sf_c2.selectbox("Preferowane stanowisko:", [0, 1, 2], format_func=lambda x: "Dowolne" if x==0 else f"Stanowisko {x}")
        sf_d = sf_c3.date_input("Szukaj od dnia:", value=date.today())
        
        if sf_c4.button("🔍 Znajdź termin", type="primary", use_container_width=True):
            slot = find_first_free_slot(db_data.get("appointments", []), app_config, target_sf_obj.get("durationMinutes", 45), sf_d, sf_st)
            if slot:
                st.session_state["admin_found_slot"] = {
                    "slot": slot,
                    "service": target_sf_obj
                }
            else:
                st.session_state["admin_found_slot"] = None
                st.warning("Brak wolnych terminów.")

        if st.session_state.get("admin_found_slot"):
            fs = st.session_state["admin_found_slot"]["slot"]
            so = st.session_state["admin_found_slot"]["service"]
            st.markdown(f"""
            <div class="slot-result-card" style="margin-top: 8px; margin-bottom: 12px;">
                <div class="slot-result-title">🎉 Znaleziono wolny termin!</div>
                <div style="font-size: 14px; color: #f8fafc; line-height: 1.6;">
                    📅 <strong>Data:</strong> {fs['date']}<br>
                    ⏰ <strong>Godziny:</strong> {fs['startTime']} – {fs['endTime']} ({fs['durationMinutes']} min)<br>
                    🚗 <strong>Stanowisko:</strong> Stanowisko {fs['station']} (Podnośnik {'A' if fs['station']==1 else 'B'})<br>
                    🔧 <strong>Usługa:</strong> {so.get('name')} | 💰 <strong>Cena:</strong> {so.get('price')} zł
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("##### ✍️ Szybka rejestracja na znaleziony termin:")
            rq1, rq2, rq3 = st.columns(3)
            quick_plate = rq1.text_input("Numer Rejestracyjny *:", key="quick_reg_plate_val").upper().strip()
            quick_client = rq2.text_input("Akronim / Klient *:", key="quick_reg_client_val", placeholder="np. Nowak").strip()
            quick_phone = rq3.text_input("Telefon (opcjonalnie):", key="quick_reg_phone_val").strip()

            bq1, bq2 = st.columns([1, 1])
            if bq1.button("💾 Zapisz wizytę na ten termin teraz", type="primary", use_container_width=True, key="btn_save_quick_direct"):
                if not quick_plate or not quick_client:
                    st.error("Wpisz numer rejestracyjny i nazwisko/akronim klienta.")
                else:
                    new_app = {
                        "id": f"app_{int(datetime.now().timestamp())}",
                        "date": fs["date"],
                        "startTime": fs["startTime"],
                        "endTime": fs["endTime"],
                        "station": int(fs["station"]),
                        "carLicensePlate": quick_plate,
                        "clientAcronym": quick_client,
                        "clientPhone": quick_phone,
                        "serviceId": so.get("id", "srv"),
                        "serviceName": so.get("name"),
                        "durationMinutes": int(fs["durationMinutes"]),
                        "price": float(so.get("price", 140)),
                        "status": "planned"
                    }
                    db_data["appointments"].append(new_app)
                    upsert_client(db_data, acronym=quick_client, phone=quick_phone, plate=quick_plate, add_plate=True)
                    save_db(db_data)
                    st.session_state["cal_date"] = datetime.strptime(fs["date"], "%Y-%m-%d").date()
                    st.session_state["admin_found_slot"] = None
                    st.session_state["form_prefill"] = {}
                    st.success(f"✅ Zapisano wizytę {quick_plate} ({quick_client}) na {fs['date']} godz. {fs['startTime']}!")
                    st.rerun()

            if bq2.button("📋 Przejdź do formularza ręcznego z tym terminem", use_container_width=True, key="btn_fill_form_manual"):
                st.session_state["form_prefill"] = {
                    "date": datetime.strptime(fs["date"], "%Y-%m-%d").date(),
                    "start": fs["startTime"],
                    "station": fs["station"],
                    "service": so
                }
                st.session_state["cal_date"] = datetime.strptime(fs["date"], "%Y-%m-%d").date()
                st.success(f"✅ Wypełniono formularz danymi na {fs['date']} godz. {fs['startTime']}. Przejdź do pierwszej zakładki '➕ Nowa Wizyta'.")

    # ZAKŁADKA E: WSPÓLNA BAZA KLIENTÓW
    with tab_cal_cli:
        render_clients_directory(db_data, key_prefix="cal")

    # ZAKŁADKA F: PEŁNA TABELA DLA DNIA
    with tab_table:
        if matching:
            df_apps = pd.DataFrame(matching)
            cols_show = ["startTime", "endTime", "station", "carLicensePlate", "clientAcronym", "clientPhone", "serviceName", "price", "status"]
            valid_cols = [c for c in cols_show if c in df_apps.columns]
            st.dataframe(df_apps[valid_cols].rename(columns={
                "startTime": "Od",
                "endTime": "Do",
                "station": "Stanowisko",
                "carLicensePlate": "Rejestracja",
                "clientAcronym": "Akronim",
                "clientPhone": "Telefon",
                "serviceName": "Usługa",
                "price": "Cena",
                "status": "Status"
            }), use_container_width=True)
        else:
            st.info("Brak zapisanych wizyt w tym dniu.")


# ==========================================================
# 3. MODUŁ DEPOZYTÓW OPON (POZIOME ZAKŁADKI — ZERO CHAOSU NA TELEFONIE)
# ==========================================================
elif active_page == "deposits" and st.session_state["authenticated"]:
    deposits = db_data.get("deposits", [])
    archive = db_data.get("archive", [])
    clients = db_data.get("clients", [])

    tab_nowy, tab_baza, tab_arch, tab_kli = st.tabs([
        "➕ Nowy",
        f"📊 Baza ({len(deposits)})",
        f"📜 Archiwum ({len(archive)})",
        f"👥 Klienci ({len(clients)})"
    ])

    # ----------------------------------------------------------
    # ZAKŁADKA 1: BAZA DEPOZYTÓW I AKTYWNE FILTRY MAGAZYNU
    # ----------------------------------------------------------
    with tab_baza:
        count_all = len(deposits)
        count_wiata = sum(1 for d in deposits if str(d.get("location", "")).lower() == "wiata")
        count_tdol = sum(1 for d in deposits if str(d.get("location", "")).lower() in ["tdół", "tdol"])
        count_tgora = sum(1 for d in deposits if str(d.get("location", "")).lower() in ["tgóra", "tgora"])
        aging = [d for d in deposits if calculate_days(d.get("depositDate", "")) >= 180]
        count_aging = len(aging)

        # Wąskie, małe kafelki filtrów w JEDNEJ LINII
        cur_f = st.session_state.get("dep_loc_filter", "Wszystkie")
        k1, k2, k3, k4, k5 = st.columns(5)
        with k1:
            st.markdown('<span class="keep-inline-compact"></span>', unsafe_allow_html=True)
            lbl_all = f"● Wszystkie ({count_all})" if cur_f == "Wszystkie" else f"Wszystkie ({count_all})"
            if st.button(lbl_all, key="kpi_dep_all", type="primary" if cur_f == "Wszystkie" else "secondary"):
                st.session_state["dep_loc_filter"] = "Wszystkie"
                st.rerun()
        with k2:
            lbl_w = f"● Wiata ({count_wiata})" if cur_f == "wiata" else f"Wiata ({count_wiata})"
            if st.button(lbl_w, key="kpi_dep_wiata", type="primary" if cur_f == "wiata" else "secondary"):
                st.session_state["dep_loc_filter"] = "wiata"
                st.rerun()
        with k3:
            lbl_td = f"● Tdół ({count_tdol})" if cur_f == "Tdół" else f"Tdół ({count_tdol})"
            if st.button(lbl_td, key="kpi_dep_tdol", type="primary" if cur_f == "Tdół" else "secondary"):
                st.session_state["dep_loc_filter"] = "Tdół"
                st.rerun()
        with k4:
            lbl_tg = f"● Tgóra ({count_tgora})" if cur_f == "Tgóra" else f"Tgóra ({count_tgora})"
            if st.button(lbl_tg, key="kpi_dep_tgora", type="primary" if cur_f == "Tgóra" else "secondary"):
                st.session_state["dep_loc_filter"] = "Tgóra"
                st.rerun()
        with k5:
            lbl_ag = f"● >180d ({count_aging})" if cur_f == "aging" else f">180d ({count_aging})"
            if st.button(lbl_ag, key="kpi_dep_aging", type="primary" if cur_f == "aging" else "secondary"):
                st.session_state["dep_loc_filter"] = "aging"
                st.rerun()

        # Wyszukiwarka + tryb widoku
        c_s, c_view = st.columns([3, 1.2])
        search_q = c_s.text_input(
            "🔍 Szukaj (ID, rejestracja, klient, telefon, rozmiar):",
            "",
            key="dep_search_input",
            placeholder="np. D-26-1000, PRA24WPL, Bartek..."
        ).lower().strip()
        view_mode = c_view.radio("Widok:", ["📱 Karty", "📋 Tabela"], horizontal=True, key="dep_view_mode")

        # Panel podglądu / wydruku pokwitowania (gdy wybrano przy rekordzie)
        if st.session_state.get("dep_receipt_id"):
            rec_dep = next((d for d in deposits if d.get("id") == st.session_state["dep_receipt_id"]), None)
            if rec_dep:
                rc_h1, rc_h2 = st.columns([3, 1])
                with rc_h1:
                    st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
                    st.markdown(f"**🖨️ Pokwitowanie `{get_deposit_code(rec_dep)}`**")
                with rc_h2:
                    if st.button("✕ Zamknij", key="btn_close_rec_preview", use_container_width=True):
                        st.session_state["dep_receipt_id"] = None
                        st.rerun()
                render_deposit_receipt(rec_dep, app_config.get("publicHeader", "Wulkanizacja Michał • Tel. 600 223 669"), key_suffix="dash")
                st.markdown("---")
            else:
                st.session_state["dep_receipt_id"] = None

        # Filtrowanie rekordów
        filtered = []
        for d in deposits:
            loc_val = str(d.get("location", "")).strip().lower()
            days_stored = calculate_days(d.get("depositDate", ""))
            if cur_f == "wiata" and loc_val != "wiata":
                continue
            elif cur_f == "Tdół" and loc_val not in ("tdół", "tdol"):
                continue
            elif cur_f == "Tgóra" and loc_val not in ("tgóra", "tgora"):
                continue
            elif cur_f == "aging" and days_stored < 180:
                continue

            dep_code = get_deposit_code(d)
            full_text = " ".join([
                dep_code,
                str(d.get("id", "")),
                str(d.get("carLicensePlate", "")),
                str(d.get("clientName", "")),
                str(d.get("clientPhone", "")),
                str(d.get("clientAddress", "")),
                str(d.get("clientEmail", "")),
                str(d.get("tireBrand", "")),
                str(d.get("tireSize", "")),
                str(d.get("tireSeason", "")),
                str(d.get("location", "")),
                str(d.get("notes", ""))
            ]).lower()
            if search_q in full_text:
                filtered.append(d)

        if filtered:
            if view_mode == "📱 Karty":
                for idx_d, d in enumerate(filtered):
                    dep_id = str(d.get("id", f"idx_{idx_d}"))
                    dep_code = html_lib.escape(get_deposit_code(d))
                    plate = html_lib.escape(str(d.get("carLicensePlate", "Brak rej.")))
                    client = html_lib.escape(str(d.get("clientName", "Brak nazwy")))
                    phone_raw = str(d.get("clientPhone", "") or "").strip()
                    phone_esc = html_lib.escape(phone_raw)
                    addr_raw = str(d.get("clientAddress", "") or "").strip()
                    addr_esc = html_lib.escape(addr_raw)
                    loc_esc = html_lib.escape(str(d.get("location", "—")))
                    t_size = html_lib.escape(str(d.get("tireSize", "") or "—"))
                    t_brand = html_lib.escape(str(d.get("tireBrand", "") or "—"))
                    t_season = html_lib.escape(str(d.get("tireSeason", "") or "—"))
                    t_rim = html_lib.escape(str(d.get("tireRimType", "") or "Brak"))
                    qty = d.get("quantity", 4)
                    try:
                        qty_txt = f"{int(qty)} szt."
                    except Exception:
                        qty_txt = "4 szt."
                    dep_date = html_lib.escape(str(d.get("depositDate", "—")))
                    days_val = calculate_days(d.get("depositDate", ""))
                    is_old = days_val >= 180
                    notes_raw = str(d.get("notes", "") or "").strip()
                    notes_esc = html_lib.escape(notes_raw)
                    price_val = d.get("price", 0)

                    phone_html = f'<a href="tel:{phone_esc}" class="dep-phone-link">📞 {phone_esc}</a>' if phone_raw else '<span style="color:#64748b;">Brak tel.</span>'
                    addr_html = f'<span>🏠 {addr_esc}</span>' if addr_raw else ""
                    notes_html = f'<div class="dep-notes-row">📝 Uwagi: {notes_esc}</div>' if notes_raw else ""

                    season_low = str(d.get("tireSeason", "") or "").lower()
                    rim_low = str(d.get("tireRimType", "") or "").lower()
                    if "letn" in season_low:
                        season_icon = "☀️"
                    elif "zim" in season_low:
                        season_icon = "❄️"
                    elif "całor" in season_low or "calor" in season_low or "wielo" in season_low:
                        season_icon = "🍂"
                    else:
                        season_icon = "🛞"

                    if "aluminiow" in rim_low or "stalow" in rim_low:
                        dep_type_cls = "dep-type-rims"
                    elif "letn" in season_low:
                        dep_type_cls = "dep-type-summer"
                    elif "zim" in season_low:
                        dep_type_cls = "dep-type-winter"
                    else:
                        dep_type_cls = "dep-type-allseason"

                    paid_upfront_b = bool(d.get("paidUpfront", False))
                    wants_inv_b = bool(d.get("wantsInvoice", False))
                    invoiced_b = bool(d.get("invoiced", False))
                    is_settled_b = paid_upfront_b or invoiced_b or bool(d.get("settled", False))
                    if is_settled_b:
                        settle_lbl = "✅ Rozliczone (z góry)" if paid_upfront_b else "✅ Rozliczone"
                        pay_badge_html = f'<span style="background:rgba(16,185,129,0.18); color:#6ee7b7; border:1px solid rgba(16,185,129,0.45); border-radius:999px; padding:1px 7px; font-size:11px; font-weight:700;">{settle_lbl}</span>'
                    else:
                        pay_badge_html = '<span style="background:rgba(239,68,68,0.18); color:#fca5a5; border:1px solid rgba(239,68,68,0.45); border-radius:999px; padding:1px 7px; font-size:11px; font-weight:700;">❌ Nierozliczone</span>'
                    inv_badge_html = '<span style="background:rgba(245,158,11,0.16); color:#fcd34d; border:1px solid rgba(245,158,11,0.35); border-radius:999px; padding:1px 7px; font-size:11px; font-weight:700;">🧾 Faktura</span>' if wants_inv_b else ""

                    render_html(f"""
                    <div class="dep-card {dep_type_cls} {'dep-aging' if is_old else ''}">
                        <div class="dep-card-header">
                            <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                                <span class="dep-id-badge">#{dep_code}</span>
                                <span class="dep-plate-badge">🚗 {plate}</span>
                                <strong style="font-size:13.5px; color:#f8fafc;">👤 {client}</strong>
                            </div>
                            <div style="display:flex; align-items:center; gap:5px; flex-wrap:wrap;">
                                <span class="dep-loc-badge">📍 {loc_esc}</span>
                                <span class="dep-days-badge {'warn' if is_old else ''}">{'⚠️ ' if is_old else ''}{days_val}d ({dep_date})</span>
                            </div>
                        </div>
                        <div class="dep-card-body">
                            <span>{phone_html}</span>
                            {addr_html}
                            <span>🛞 <strong>{qty_txt}</strong> • {t_size} • {t_brand}</span>
                            <span>{season_icon} {t_season} • Felgi: {t_rim}</span>
                            <span style="color:#34d399; font-weight:700;">💰 {price_val} zł</span>
                            {pay_badge_html}
                            {inv_badge_html}
                        </div>
                        {notes_html}
                    </div>
                    """)

                    # 3 małe, wąskie przyciski przy rekordzie W JEDNEJ LINII: Pokwitowanie | Edytuj | Wydaj
                    ac1, ac2, ac3 = st.columns(3)
                    with ac1:
                        st.markdown('<span class="keep-inline-compact"></span>', unsafe_allow_html=True)
                        if st.button("🖨️ Pokwitowanie", key=f"btn_rec_{dep_id}_{idx_d}"):
                            st.session_state["dep_receipt_id"] = dep_id
                            st.session_state["dep_edit_id"] = None
                            st.session_state["dep_confirm_release_id"] = None
                            st.rerun()
                    with ac2:
                        if st.button("✏️ Edytuj", key=f"btn_ed_{dep_id}_{idx_d}"):
                            st.session_state["dep_edit_id"] = dep_id
                            st.session_state["dep_receipt_id"] = None
                            st.session_state["dep_confirm_release_id"] = None
                            st.rerun()
                    with ac3:
                        if st.button("✅ Wydaj", key=f"btn_rel_{dep_id}_{idx_d}", type="primary"):
                            st.session_state["dep_confirm_release_id"] = dep_id
                            st.session_state["dep_edit_id"] = None
                            st.rerun()

                    # Formularz szybkiej edycji depozytu (gdy kliknięto Edytuj przy tym rekordzie)
                    if st.session_state.get("dep_edit_id") == dep_id:
                        with st.form(f"edit_dep_form_{dep_id}_{idx_d}"):
                            st.markdown(f"**✏️ Edycja depozytu `#{get_deposit_code(d)}`**")
                            ed1, ed2, ed3 = st.columns(3)
                            ed_cli = ed1.text_input("Klient / Akronim *:", value=str(d.get("clientName", "")))
                            ed_pl = ed2.text_input("Nr Rejestracyjny *:", value=str(d.get("carLicensePlate", ""))).upper().strip()
                            ed_ph = ed3.text_input("Telefon:", value=str(d.get("clientPhone", "") or ""))

                            ed4, ed5 = st.columns(2)
                            ed_addr = ed4.text_input("Adres:", value=str(d.get("clientAddress", "") or ""))
                            ed_em = ed5.text_input("E-mail:", value=str(d.get("clientEmail", "") or ""))

                            ed6, ed7, ed8 = st.columns(3)
                            ed_size = ed6.text_input("Rozmiar opon:", value=str(d.get("tireSize", "") or ""))
                            ed_brand = ed7.text_input("Marka / Model:", value=str(d.get("tireBrand", "") or ""))
                            season_opts = ["Zimowe", "Letnie", "Całoroczne"]
                            cur_seas = str(d.get("tireSeason", "Zimowe"))
                            ed_seas = ed8.selectbox("Sezon:", season_opts, index=season_opts.index(cur_seas) if cur_seas in season_opts else 0)

                            ed9, ed10, ed11 = st.columns(3)
                            rim_opts = ["Brak (same opony)", "Aluminiowe", "Stalowe", "Brak"]
                            cur_rim = str(d.get("tireRimType", "Brak (same opony)"))
                            ed_rim = ed9.selectbox("Felgi:", rim_opts, index=rim_opts.index(cur_rim) if cur_rim in rim_opts else 0)
                            try:
                                cur_qty_v = int(d.get("quantity", 4))
                            except Exception:
                                cur_qty_v = 4
                            ed_qty = ed10.number_input("Sztuki:", min_value=1, max_value=12, value=cur_qty_v)
                            loc_opts = ["wiata", "Tdół", "Tgóra"]
                            cur_loc_v = str(d.get("location", "wiata"))
                            loc_idx = 0
                            for li, lo in enumerate(loc_opts):
                                if lo.lower() == cur_loc_v.lower():
                                    loc_idx = li
                                    break
                            ed_loc = ed11.selectbox("Lokalizacja:", loc_opts, index=loc_idx)

                            ed12, ed13 = st.columns(2)
                            try:
                                cur_dt = datetime.strptime(str(d.get("depositDate", "")), "%Y-%m-%d").date()
                            except Exception:
                                cur_dt = date.today()
                            ed_date = ed12.date_input("Data przyjęcia:", value=cur_dt)
                            ed_price = ed13.number_input("Cena (PLN):", value=float(d.get("price", 140)), step=10.0)
                            ed_chk1, ed_chk2 = st.columns(2)
                            ed_paid_upfront = ed_chk1.checkbox("💳 Zapłacono z góry", value=bool(d.get("paidUpfront", False)))
                            ed_wants_inv = ed_chk2.checkbox("🧾 Faktura", value=bool(d.get("wantsInvoice", False)))
                            ed_notes = st.text_area("Uwagi:", value=str(d.get("notes", "") or ""), height=60)

                            eb1, eb2 = st.columns(2)
                            save_ed_dep = eb1.form_submit_button("💾 Zapisz poprawki", type="primary")
                            cancel_ed_dep = eb2.form_submit_button("✕ Anuluj")

                            if save_ed_dep:
                                if not ed_cli.strip() or not ed_pl:
                                    st.error("Klient i Nr Rejestracyjny są wymagane.")
                                else:
                                    d["clientName"] = ed_cli.strip()
                                    d["carLicensePlate"] = normalize_plate(ed_pl)
                                    d["clientPhone"] = ed_ph.strip()
                                    d["clientAddress"] = ed_addr.strip()
                                    d["clientEmail"] = ed_em.strip()
                                    d["tireSize"] = ed_size.strip()
                                    d["tireBrand"] = ed_brand.strip()
                                    d["tireSeason"] = ed_seas
                                    d["tireRimType"] = ed_rim
                                    d["quantity"] = int(ed_qty)
                                    d["location"] = ed_loc
                                    d["depositDate"] = ed_date.strftime("%Y-%m-%d")
                                    d["price"] = float(ed_price)
                                    d["paidUpfront"] = bool(ed_paid_upfront)
                                    d["wantsInvoice"] = bool(ed_wants_inv)
                                    d["notes"] = ed_notes.strip()
                                    upsert_client(
                                        db_data,
                                        acronym=d["clientName"],
                                        phone=d["clientPhone"],
                                        address=d["clientAddress"],
                                        email=d["clientEmail"],
                                        plate=d["carLicensePlate"],
                                        add_plate=True
                                    )
                                    save_db(db_data)
                                    st.session_state["dep_edit_id"] = None
                                    st.success(f"✅ Zapisano zmiany dla depozytu #{get_deposit_code(d)}!")
                                    st.rerun()
                            if cancel_ed_dep:
                                st.session_state["dep_edit_id"] = None
                                st.rerun()

                    if st.session_state.get("dep_confirm_release_id") == dep_id:
                        st.warning(f"⚠️ Wydać depozyt **#{get_deposit_code(d)}** ({d.get('carLicensePlate')})?")
                        cf1, cf2 = st.columns(2)
                        with cf1:
                            st.markdown('<span class="keep-inline-compact"></span>', unsafe_allow_html=True)
                            if st.button("✓ TAK, wydaj", key=f"btn_rel_yes_{dep_id}_{idx_d}", type="primary"):
                                d["status"] = "released"
                                d["releaseDate"] = date.today().strftime("%Y-%m-%d")
                                d["daysStored"] = days_val
                                d["settled"] = bool(d.get("paidUpfront", False))
                                d["invoiced"] = bool(d.get("invoiced", False))
                                db_data["deposits"] = [x for x in deposits if x.get("id") != dep_id]
                                db_data["archive"].insert(0, d)
                                save_db(db_data)
                                st.session_state["dep_confirm_release_id"] = None
                                if st.session_state.get("dep_receipt_id") == dep_id:
                                    st.session_state["dep_receipt_id"] = None
                                st.success(f"✅ Wydano opony dla {d.get('carLicensePlate')}!")
                                st.rerun()
                        with cf2:
                            if st.button("✕ Anuluj", key=f"btn_rel_no_{dep_id}_{idx_d}"):
                                st.session_state["dep_confirm_release_id"] = None
                                st.rerun()
            else:
                df_main = pd.DataFrame(filtered)
                df_main["receiptCode"] = [get_deposit_code(d) for d in filtered]
                df_main["daysStoredCalc"] = [calculate_days(d.get("depositDate", "")) for d in filtered]
                col_names = {
                    "receiptCode": "ID Pokwitowania",
                    "carLicensePlate": "Nr Rejestracyjny",
                    "clientName": "Klient / Akronim",
                    "clientPhone": "Telefon",
                    "clientAddress": "Adres",
                    "tireSize": "Rozmiar",
                    "tireBrand": "Marka",
                    "tireSeason": "Sezon",
                    "tireRimType": "Felgi",
                    "quantity": "Sztuki",
                    "location": "Lokalizacja",
                    "depositDate": "Data Przyjęcia",
                    "daysStoredCalc": "Dni",
                    "price": "Cena (PLN)",
                    "notes": "Uwagi"
                }
                st.dataframe(df_main[[c for c in col_names.keys() if c in df_main.columns]].rename(columns=col_names), use_container_width=True)

                out = io.BytesIO()
                with pd.ExcelWriter(out, engine='openpyxl') as wr:
                    df_main.to_excel(wr, index=False, sheet_name='Magazyn_Opon')
                st.download_button(
                    "📥 Pobierz widoczny stan (.xlsx)",
                    data=out.getvalue(),
                    file_name=f"stan_magazynu_{date.today().strftime('%Y-%m-%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
        else:
            st.info("Brak depozytów spełniających kryteria.")

    # ----------------------------------------------------------
    # ZAKŁADKA 2: PRZYJĘCIE NOWEGO DEPOZYTU (POPUP KLIENTA + 1/2 A4)
    # ----------------------------------------------------------
    with tab_nowy:
        for k_def, v_def in [
            ("in_acronym", ""), ("in_phone", ""), ("in_address", ""), ("in_email", ""),
            ("in_plate", ""), ("in_size", ""), ("in_brand", ""), ("in_notes", ""),
            ("in_qty", 4), ("in_price", 140), ("in_date", date.today()),
            ("matched_client_acronym", None),
            ("dismissed_client_sigs", []),
            ("plate_decisions", {}),
            ("pending_client_fill", None),
            ("pending_set_plate", None),
            ("pending_save_deposit_payload", None)
        ]:
            if k_def not in st.session_state:
                st.session_state[k_def] = v_def

        if st.session_state.get("intake_reset_pending"):
            for k_clr in ("in_acronym", "in_phone", "in_address", "in_email", "in_plate", "in_size", "in_brand", "in_notes"):
                st.session_state[k_clr] = ""
            st.session_state["in_qty"] = 4
            st.session_state["in_price"] = 140
            st.session_state["in_date"] = date.today()
            st.session_state["matched_client_acronym"] = None
            st.session_state["dismissed_client_sigs"] = []
            st.session_state["plate_decisions"] = {}
            st.session_state["pending_client_fill"] = None
            st.session_state["pending_set_plate"] = None
            st.session_state["pending_save_deposit_payload"] = None
            st.session_state["intake_reset_pending"] = False

        if st.session_state.get("pending_client_fill"):
            fill_data = st.session_state.pop("pending_client_fill")
            st.session_state["in_acronym"] = fill_data.get("acronym", "")
            st.session_state["in_phone"] = fill_data.get("phone", "")
            st.session_state["in_address"] = fill_data.get("address", "")
            st.session_state["in_email"] = fill_data.get("email", "")
            if fill_data.get("plate"):
                st.session_state["in_plate"] = fill_data["plate"]

        if st.session_state.get("pending_set_plate") is not None:
            st.session_state["in_plate"] = st.session_state.pop("pending_set_plate")

        def _commit_new_deposit(payload, add_plate_to_client=True):
            receipt_code = generate_deposit_code(db_data)
            new_item = {
                "id": f"dep_{int(datetime.now().timestamp())}",
                "receiptNo": receipt_code,
                "clientName": payload["clientName"],
                "clientPhone": payload["clientPhone"],
                "clientAddress": payload["clientAddress"],
                "clientEmail": payload["clientEmail"],
                "carLicensePlate": payload["carLicensePlate"],
                "tireSize": payload["tireSize"],
                "tireBrand": payload["tireBrand"],
                "tireSeason": payload["tireSeason"],
                "tireRimType": payload["tireRimType"],
                "quantity": payload["quantity"],
                "location": payload["location"],
                "depositDate": payload["depositDate"],
                "price": payload["price"],
                "paidUpfront": bool(payload.get("paidUpfront", False)),
                "wantsInvoice": bool(payload.get("wantsInvoice", False)),
                "settled": bool(payload.get("paidUpfront", False)),
                "invoiced": False,
                "notes": payload["notes"],
                "status": "active"
            }
            db_data["deposits"].insert(0, new_item)
            upsert_client(
                db_data,
                acronym=payload["clientName"],
                phone=payload["clientPhone"],
                address=payload["clientAddress"],
                email=payload["clientEmail"],
                plate=payload["carLicensePlate"],
                add_plate=add_plate_to_client
            )
            if save_db(db_data):
                st.session_state["last_created_deposit"] = new_item
                st.session_state["intake_reset_pending"] = True
                st.rerun()
            else:
                st.error("Nie udało się zapisać pliku bazy danych (database.json).")

        if st.session_state.get("last_created_deposit"):
            created = st.session_state["last_created_deposit"]
            c_code = get_deposit_code(created)
            st.success(f"✅ Zapisano depozyt **#{c_code}** dla **{created.get('clientName')}** ({created.get('carLicensePlate')}) w lokalizacji **{created.get('location')}**!")
            if st.button("✕ Ukryj pokwitowanie / Nowy wpis", key="btn_new_after_receipt"):
                st.session_state["last_created_deposit"] = None
                st.rerun()
            render_deposit_receipt(created, app_config.get("publicHeader", "Wulkanizacja Michał • Tel. 600 223 669"), key_suffix="new")
            st.markdown("---")

        hdr_c1, hdr_c2 = st.columns([3.5, 1.2])
        with hdr_c1:
            st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
            st.markdown("**1️⃣ Klient i Pojazd** *(szuka po tel., akronimie, rej.)*")
        with hdr_c2:
            if st.session_state.get("matched_client_acronym") or st.session_state.get("in_acronym") or st.session_state.get("in_phone") or st.session_state.get("in_plate"):
                if st.button("🔄 Wyczyść", key="btn_reset_cli_fields", use_container_width=True):
                    for k_clr in ("in_acronym", "in_phone", "in_address", "in_email", "in_plate"):
                        st.session_state[k_clr] = ""
                    st.session_state["matched_client_acronym"] = None
                    st.session_state["dismissed_client_sigs"] = []
                    st.rerun()

        if st.session_state.get("matched_client_acronym"):
            matched_obj = next((c for c in clients if str(c.get("acronym", "")).strip().lower() == str(st.session_state["matched_client_acronym"]).strip().lower()), None)
            if matched_obj and len(matched_obj.get("plates", [])) > 1:
                p_cols = st.columns(len(matched_obj["plates"][:4]))
                for idx_pl, kn_pl in enumerate(matched_obj["plates"][:4]):
                    with p_cols[idx_pl]:
                        if idx_pl == 0:
                            st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
                        is_cur_pl = compact_plate(st.session_state.get("in_plate", "")) == compact_plate(kn_pl)
                        pl_btn_lbl = f"● {kn_pl}" if is_cur_pl else kn_pl
                        if st.button(pl_btn_lbl, key=f"pill_pl_{idx_pl}_{kn_pl}", type="primary" if is_cur_pl else "secondary", use_container_width=True):
                            st.session_state["pending_set_plate"] = kn_pl
                            st.rerun()

        c1, c2 = st.columns(2)
        c_name = c1.text_input("Akronim / Nazwa Klienta *", key="in_acronym", placeholder="np. Bartek / Jan Kowalski")
        c_plate = c2.text_input("Nr Rejestracyjny *", key="in_plate", placeholder="np. PRA 24WPL")

        c3, c4, c5 = st.columns(3)
        c_phone = c3.text_input("Telefon", key="in_phone", placeholder="np. 600 223 559")
        c_address = c4.text_input("Adres", key="in_address", placeholder="np. ul. Polna 12")
        c_email = c5.text_input("E-mail (opcja)", key="in_email", placeholder="np. klient@email.pl")

        st.markdown("**2️⃣ Opony i Lokalizacja**")
        t1, t2, t3 = st.columns(3)
        t_size = t1.text_input("Rozmiar Opon (opcja)", key="in_size", placeholder="np. 205/55 R16")
        t_brand = t2.text_input("Marka / Model", key="in_brand", placeholder="np. Michelin")
        t_season = t3.selectbox("Sezon", ["Zimowe", "Letnie", "Całoroczne"], key="in_season")

        t4, t5, t6 = st.columns(3)
        t_rim = t4.selectbox("Felgi", ["Brak (same opony)", "Aluminiowe", "Stalowe"], key="in_rim")
        t_qty = t5.number_input("Sztuki", min_value=1, max_value=12, key="in_qty")
        t_loc = t6.selectbox("Lokalizacja *", ["wiata", "Tdół", "Tgóra"], key="in_loc")

        t7, t8 = st.columns(2)
        t_date = t7.date_input("Data przyjęcia", key="in_date")
        t_price = t8.number_input("Cena (PLN — bez druku na pokwitowaniu)", step=10, key="in_price")

        t_chk1, t_chk2 = st.columns(2)
        t_paid_upfront = t_chk1.checkbox("💳 Zapłacono z góry", value=False, key="in_paid_upfront")
        t_wants_invoice = t_chk2.checkbox("🧾 Faktura (do zafakturowania w programie magazynowym)", value=False, key="in_wants_invoice")

        t_notes = st.text_area("Uwagi (drukowane na pokwitowaniu)", key="in_notes", height=60)

        dialog_decorator = getattr(st, "dialog", getattr(st, "experimental_dialog", None))
        clean_name_cur = str(c_name or "").strip()
        clean_plate_cur = normalize_plate(c_plate)

        active_cli_obj = None
        if st.session_state.get("matched_client_acronym"):
            active_cli_obj = next((c for c in clients if str(c.get("acronym", "")).strip().lower() == str(st.session_state["matched_client_acronym"]).strip().lower()), None)
        elif clean_name_cur:
            active_cli_obj = next((c for c in clients if str(c.get("acronym", "")).strip().lower() == clean_name_cur.lower()), None)

        if st.button("💾 Zapisz Depozyt i Generuj Pokwitowanie", type="primary", use_container_width=True, key="btn_save_new_deposit"):
            missing = []
            if not clean_name_cur:
                missing.append("Akronim / Nazwa Klienta")
            if not clean_plate_cur:
                missing.append("Nr Rejestracyjny")
            if missing:
                st.error(f"Uzupełnij wymagane pola: **{', '.join(missing)}**.")
            else:
                payload = {
                    "clientName": clean_name_cur,
                    "clientPhone": str(c_phone or "").strip(),
                    "clientAddress": str(c_address or "").strip(),
                    "clientEmail": str(c_email or "").strip(),
                    "carLicensePlate": clean_plate_cur,
                    "tireSize": str(t_size or "").strip(),
                    "tireBrand": str(t_brand or "").strip(),
                    "tireSeason": t_season,
                    "tireRimType": t_rim,
                    "quantity": int(t_qty),
                    "location": t_loc,
                    "depositDate": t_date.strftime("%Y-%m-%d"),
                    "price": float(t_price),
                    "paidUpfront": bool(t_paid_upfront),
                    "wantsInvoice": bool(t_wants_invoice),
                    "notes": str(t_notes or "").strip()
                }
                if active_cli_obj:
                    known_pls = {compact_plate(x) for x in active_cli_obj.get("plates", []) if x}
                    dec_key = f"{active_cli_obj['acronym'].strip().lower()}|{compact_plate(clean_plate_cur)}"
                    if compact_plate(clean_plate_cur) not in known_pls and dec_key not in st.session_state["plate_decisions"]:
                        st.session_state["pending_save_deposit_payload"] = payload
                    else:
                        should_add_pl = st.session_state["plate_decisions"].get(dec_key, "add") == "add"
                        _commit_new_deposit(payload, add_plate_to_client=should_add_pl)
                else:
                    _commit_new_deposit(payload, add_plate_to_client=True)

        # Popupy rozpoznawania klienta i nowego numeru rejestracyjnego (tylko gdy nie jest otwarty podgląd pokwitowania z Bazy)
        if not st.session_state.get("dep_receipt_id"):
            cand_cli = None
            cand_sig = ""
            if st.session_state.get("matched_client_acronym") is None and not st.session_state.get("pending_save_deposit_payload"):
                cand_cli = find_matching_client(clients, clean_name_cur, c_phone, clean_plate_cur)
                if cand_cli:
                    cand_sig = f"{str(cand_cli.get('acronym','')).lower()}|{clean_name_cur.lower()}|{digits_only(c_phone)}|{compact_plate(clean_plate_cur)}"
                    if cand_sig in st.session_state.get("dismissed_client_sigs", []):
                        cand_cli = None

            ask_new_plate_cli = None
            ask_plate_dec_key = ""
            if not cand_cli and active_cli_obj and len(compact_plate(clean_plate_cur)) >= 4:
                known_pls_compact = {compact_plate(x) for x in active_cli_obj.get("plates", []) if x}
                if compact_plate(clean_plate_cur) not in known_pls_compact:
                    ask_plate_dec_key = f"{active_cli_obj['acronym'].strip().lower()}|{compact_plate(clean_plate_cur)}"
                    if ask_plate_dec_key not in st.session_state["plate_decisions"]:
                        ask_new_plate_cli = active_cli_obj

            if cand_cli and dialog_decorator:
                @dialog_decorator("👤 Czy to ten klient?")
                def _show_client_match_popup(cli_data, sig_str, typed_plate):
                    acr_v = str(cli_data.get("acronym", ""))
                    ph_v = str(cli_data.get("phone", "") or "—")
                    ad_v = str(cli_data.get("address", "") or "—")
                    em_v = str(cli_data.get("email", "") or "—")
                    pls_v = cli_data.get("plates", [])

                    st.markdown(f"**Klient / Akronim:** `{acr_v}`")
                    st.markdown(f"**Telefon:** `{ph_v}` | **Adres:** `{ad_v}`")
                    if em_v != "—":
                        st.caption(f"E-mail: {em_v}")

                    chosen_pl = typed_plate
                    typed_comp = compact_plate(typed_plate)
                    known_comp = [compact_plate(x) for x in pls_v]

                    if pls_v:
                        if typed_comp and typed_comp not in known_comp:
                            st.info(f"Zapisane auta: **{', '.join(pls_v)}**. Wpisano nowy nr: **{typed_plate}**.")
                            chosen_pl = typed_plate
                        elif len(pls_v) > 1:
                            def_idx = known_comp.index(typed_comp) if typed_comp in known_comp else 0
                            chosen_pl = st.radio("Wybierz pojazd klienta:", options=pls_v, index=def_idx, horizontal=True)
                        else:
                            st.markdown(f"**Zapisany pojazd:** `{pls_v[0]}`")
                            chosen_pl = pls_v[0]

                    b_yes, b_no = st.columns(2)
                    with b_yes:
                        st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
                        if st.button("✅ Tak, wypełnij", type="primary", use_container_width=True):
                            st.session_state["matched_client_acronym"] = acr_v
                            st.session_state["pending_client_fill"] = {
                                "acronym": acr_v,
                                "phone": str(cli_data.get("phone", "") or ""),
                                "address": str(cli_data.get("address", "") or ""),
                                "email": str(cli_data.get("email", "") or ""),
                                "plate": chosen_pl
                            }
                            st.rerun()
                    with b_no:
                        if st.button("✕ Nie", use_container_width=True):
                            st.session_state["dismissed_client_sigs"].append(sig_str)
                            st.rerun()

                _show_client_match_popup(cand_cli, cand_sig, clean_plate_cur)

            elif ask_new_plate_cli and dialog_decorator:
                @dialog_decorator("🚗 Nowy numer rejestracyjny — czy dodać?")
                def _show_add_plate_popup(cli_data, new_pl, dec_k):
                    acr_v = str(cli_data.get("acronym", ""))
                    existing_pls = ", ".join(cli_data.get("plates", [])) or "brak"
                    st.markdown(f"Klient **{acr_v}** ma auta: `{existing_pls}`.")
                    st.markdown(f"Wpisano nowy nr rej.: **`{new_pl}`**. Dodać do tego klienta?")

                    p_yes, p_no = st.columns(2)
                    with p_yes:
                        st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
                        if st.button("✅ Tak, dodaj", type="primary", use_container_width=True):
                            cli_data.setdefault("plates", [])
                            if compact_plate(new_pl) not in {compact_plate(x) for x in cli_data["plates"]}:
                                cli_data["plates"].append(new_pl)
                                save_db(db_data)
                            st.session_state["plate_decisions"][dec_k] = "add"
                            pending_payload = st.session_state.pop("pending_save_deposit_payload", None)
                            if pending_payload:
                                _commit_new_deposit(pending_payload, add_plate_to_client=True)
                            else:
                                st.rerun()
                    with p_no:
                        if st.button("✕ Nie dodawaj", use_container_width=True):
                            st.session_state["plate_decisions"][dec_k] = "skip"
                            pending_payload = st.session_state.pop("pending_save_deposit_payload", None)
                            if pending_payload:
                                _commit_new_deposit(pending_payload, add_plate_to_client=False)
                            else:
                                st.rerun()

                _show_add_plate_popup(ask_new_plate_cli, clean_plate_cur, ask_plate_dec_key)

    # ----------------------------------------------------------
    # ZAKŁADKA 3: ARCHIWUM WYDANYCH DEPOZYTÓW
    # ----------------------------------------------------------
    with tab_arch:
        if archive:
            if "arch_filter_mode" not in st.session_state:
                st.session_state["arch_filter_mode"] = "all"
            cnt_arch_all = len(archive)
            cnt_arch_unsettled = sum(1 for a in archive if not bool(a.get("settled", False)))
            cnt_arch_to_inv = sum(1 for a in archive if bool(a.get("wantsInvoice", False)) and not bool(a.get("invoiced", False)))

            af1, af2, af3 = st.columns(3)
            cur_af = st.session_state["arch_filter_mode"]
            with af1:
                st.markdown('<span class="keep-inline-compact"></span>', unsafe_allow_html=True)
                if st.button(f"{'● ' if cur_af == 'all' else ''}Wszystkie ({cnt_arch_all})", key="arch_f_all", type="primary" if cur_af == "all" else "secondary"):
                    st.session_state["arch_filter_mode"] = "all"
                    st.rerun()
            with af2:
                if st.button(f"{'● ' if cur_af == 'unsettled' else ''}⏳ Do rozliczenia ({cnt_arch_unsettled})", key="arch_f_unsettled", type="primary" if cur_af == "unsettled" else "secondary"):
                    st.session_state["arch_filter_mode"] = "unsettled"
                    st.rerun()
            with af3:
                if st.button(f"{'● ' if cur_af == 'to_invoice' else ''}🧾 Do faktury ({cnt_arch_to_inv})", key="arch_f_to_inv", type="primary" if cur_af == "to_invoice" else "secondary"):
                    st.session_state["arch_filter_mode"] = "to_invoice"
                    st.rerun()

            arch_q = st.text_input("🔍 Szukaj w archiwum (ID, rejestracja, klient, telefon):", "", key="arch_search").lower().strip()
            arch_filtered = []
            for a in archive:
                if cur_af == "unsettled" and bool(a.get("settled", False)):
                    continue
                if cur_af == "to_invoice" and not (bool(a.get("wantsInvoice", False)) and not bool(a.get("invoiced", False))):
                    continue
                if arch_q in f"{get_deposit_code(a)} {a.get('carLicensePlate','')} {a.get('clientName','')} {a.get('clientPhone','')} {a.get('tireSize','')} {a.get('tireBrand','')}".lower():
                    arch_filtered.append(a)

            if arch_filtered:
                for idx_a, a in enumerate(arch_filtered):
                    a_id = str(a.get("id", f"arch_{idx_a}"))
                    a_code = html_lib.escape(get_deposit_code(a))
                    a_plate = html_lib.escape(str(a.get("carLicensePlate", "—")))
                    a_cli = html_lib.escape(str(a.get("clientName", "—")))
                    a_ph = html_lib.escape(str(a.get("clientPhone", "") or "—"))
                    a_size = html_lib.escape(str(a.get("tireSize", "") or "—"))
                    a_brand = html_lib.escape(str(a.get("tireBrand", "") or "—"))
                    a_dep_d = html_lib.escape(str(a.get("depositDate", "—")))
                    a_rel_d = html_lib.escape(str(a.get("releaseDate", "—")))
                    a_loc = html_lib.escape(str(a.get("location", "—")))
                    a_price = a.get("price", 0)
                    a_paid_up = bool(a.get("paidUpfront", False))
                    a_wants_inv = bool(a.get("wantsInvoice", False))
                    a_invoiced = bool(a.get("invoiced", False))
                    a_settled = bool(a.get("settled", False)) or a_paid_up or a_invoiced

                    badges_a = []
                    if a_paid_up:
                        badges_a.append('<span style="background:rgba(16,185,129,0.14); color:#6ee7b7; border:1px solid rgba(16,185,129,0.3); border-radius:999px; padding:1px 7px; font-size:11px; font-weight:700;">💳 Z góry</span>')
                    if a_settled:
                        badges_a.append('<span style="background:rgba(34,197,94,0.18); color:#86efac; border:1px solid rgba(34,197,94,0.4); border-radius:999px; padding:1px 7px; font-size:11px; font-weight:700;">✅ Rozliczono</span>')
                    else:
                        badges_a.append('<span style="background:rgba(239,68,68,0.14); color:#fca5a5; border:1px solid rgba(239,68,68,0.35); border-radius:999px; padding:1px 7px; font-size:11px; font-weight:700;">⏳ Nierozliczono</span>')
                    if a_wants_inv:
                        if a_invoiced:
                            badges_a.append('<span style="background:rgba(56,189,248,0.18); color:#7dd3fc; border:1px solid rgba(56,189,248,0.4); border-radius:999px; padding:1px 7px; font-size:11px; font-weight:700;">🧾 Wyfakturowano</span>')
                        else:
                            badges_a.append('<span style="background:rgba(245,158,11,0.18); color:#fcd34d; border:1px solid rgba(245,158,11,0.45); border-radius:999px; padding:1px 7px; font-size:11px; font-weight:700;">🧾 Do faktury</span>')

                    border_col = "#10b981" if (a_settled and (not a_wants_inv or a_invoiced)) else "#f59e0b"
                    show_settle_chk = not a_settled
                    show_inv_chk = a_wants_inv and not a_invoiced

                    with st.container(border=True):
                        render_html(f"""
                        <div style="border-left:4px solid {border_col}; padding-left:10px;">
                            <div class="dep-card-header" style="margin-bottom:4px;">
                                <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                                    <span class="dep-id-badge">#{a_code}</span>
                                    <span class="dep-plate-badge">🚗 {a_plate}</span>
                                    <strong style="color:#f8fafc;">👤 {a_cli}</strong>
                                </div>
                                <span class="dep-days-badge">Wydano: {a_rel_d} (z {a_dep_d})</span>
                            </div>
                            <div class="dep-card-body">
                                <span>📞 {a_ph}</span>
                                <span>🛞 {a_size} • {a_brand}</span>
                                <span>📍 Była lok.: {a_loc}</span>
                                <span style="color:#34d399; font-weight:700;">💰 {a_price} zł</span>
                                {''.join(badges_a)}
                            </div>
                        </div>
                        """)

                        if show_settle_chk or show_inv_chk:
                            chk_cols = st.columns(2 if (show_settle_chk and show_inv_chk) else 1)
                            col_i = 0
                            if show_settle_chk:
                                with chk_cols[col_i]:
                                    st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
                                    if st.checkbox("✅ Oznacz jako rozliczone", value=False, key=f"arch_chk_settled_{a_id}_{idx_a}"):
                                        a["settled"] = True
                                        save_db(db_data)
                                        st.rerun()
                                col_i += 1
                            if show_inv_chk:
                                with chk_cols[col_i]:
                                    if col_i == 0:
                                        st.markdown('<span class="keep-inline"></span>', unsafe_allow_html=True)
                                    if st.checkbox("🧾 Oznacz jako wyfakturowane", value=False, key=f"arch_chk_inv_{a_id}_{idx_a}"):
                                        a["invoiced"] = True
                                        a["settled"] = True
                                        save_db(db_data)
                                        st.rerun()
            else:
                st.info("Brak wpisów w archiwum dla podanych kryteriów.")
        else:
            st.info("Archiwum jest puste.")

    # ----------------------------------------------------------
    # ZAKŁADKA 4: WSPÓLNA KARTOTEKA KLIENTÓW (DEPOZYTY + KALENDARZ)
    # ----------------------------------------------------------
    with tab_kli:
        render_clients_directory(db_data, key_prefix="dep")


# ==========================================================
# 6. KONFIGURACJA & SŁOWNIKI (DLA ZALOGOWANYCH)
# ==========================================================
elif active_page == "config" and st.session_state["authenticated"]:
    st.header("⚙️ Konfiguracja, Słowniki i Backup")

    # --- SEKCJA 0: BACKUP & RESTORE ---
    st.subheader("💾 Kopia Zapasowa (Backup) i Przywracanie (Restore)")
    st.caption("Pobierz pełny plik JSON przed większą aktualizacją. Zawiera: **depozyty, archiwum, terminarz wizyt, bazę klientów, słowniki usług, godziny pracy i ustawienia SMTP**.")
    bk_col1, bk_col2 = st.columns(2)
    with bk_col1:
        backup_payload = {
            "app": "Twoje4Kola Jutrosin",
            "exportedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "database": db_data,
            "config": app_config
        }
        backup_json_bytes = json.dumps(backup_payload, ensure_ascii=False, indent=2).encode("utf-8")
        bk_filename = f"backup_twoje4kola_{datetime.now().strftime('%Y-%m-%d_%H%M')}.json"
        st.download_button(
            label="⬇️ Pobierz pełny Backup (.json)",
            data=backup_json_bytes,
            file_name=bk_filename,
            mime="application/json",
            type="primary",
            use_container_width=True
        )
    with bk_col2:
        uploaded_bk = st.file_uploader("Wgraj plik Backup (.json), aby przywrócić dane:", type=["json"], key="bk_restore_uploader")
        if uploaded_bk is not None:
            try:
                parsed_bk = json.loads(uploaded_bk.getvalue().decode("utf-8"))
                bk_db = parsed_bk.get("database")
                bk_cfg = parsed_bk.get("config")
                if not isinstance(bk_db, dict) and not isinstance(bk_cfg, dict):
                    st.error("Nieprawidłowy format pliku backupu (brak sekcji `database` lub `config`).")
                else:
                    n_dep = len(bk_db.get("deposits", [])) if isinstance(bk_db, dict) else 0
                    n_arc = len(bk_db.get("archive", [])) if isinstance(bk_db, dict) else 0
                    n_app = len(bk_db.get("appointments", [])) if isinstance(bk_db, dict) else 0
                    n_cli = len(bk_db.get("clients", [])) if isinstance(bk_db, dict) else 0
                    n_srv = len(bk_cfg.get("services", [])) if isinstance(bk_cfg, dict) else 0
                    exp_at = parsed_bk.get("exportedAt", "nieznana data")
                    st.info(f"📦 Backup z **{exp_at}**: Depozyty: **{n_dep}**, Archiwum: **{n_arc}**, Wizyty: **{n_app}**, Klienci: **{n_cli}**, Usługi: **{n_srv}**.")
                    if st.button("♻️ Przywróć wszystkie dane z tego pliku", key="btn_confirm_restore_bk", type="primary", use_container_width=True):
                        ok_r = True
                        if isinstance(bk_db, dict):
                            bk_db.setdefault("deposits", [])
                            bk_db.setdefault("archive", [])
                            bk_db.setdefault("appointments", [])
                            bk_db.setdefault("clients", [])
                            sync_clients_from_records(bk_db)
                            ok_r = ok_r and save_db(bk_db)
                        if isinstance(bk_cfg, dict):
                            ok_r = ok_r and save_config(bk_cfg)
                        if ok_r:
                            st.success("✅ Pomyślnie przywrócono pełny backup (depozyty, terminarz, klienci i konfiguracja)!")
                            st.rerun()
                        else:
                            st.error("❌ Błąd podczas zapisywania przywracanych plików.")
            except Exception as exc_bk:
                st.error(f"❌ Nie udało się odczytać pliku JSON: {exc_bk}")

    st.markdown("---")
    st.caption("Wszystkie poniższe tabele są w pełni edytowalne. Możesz zmieniać nazwy, czasy trwania, ceny i godziny pracy.")

    # --- SEKCJA A: SŁOWNIK USŁUG ---
    st.subheader("🔧 Słownik Usług, Czasów Trwania i Cen")
    st.info("💡 Kliknij w dowolną komórkę tabeli, aby zmienić nazwę usługi, czas w minutach lub domyślną cenę. Możesz też dopisywać nowe usługi.")

    srv_list = app_config.get("services", [])
    services_edit_data = []
    for s in srv_list:
        services_edit_data.append({
            "Identyfikator": s.get("id", "usluga"),
            "Etykieta skrócona": s.get("shortLabel", s.get("id", "")),
            "Pełna nazwa usługi": s.get("name", ""),
            "Czas trwania (min)": int(s.get("durationMinutes", 45)),
            "Domyślna cena (PLN)": float(s.get("price", 100))
        })

    df_srv_input = pd.DataFrame(services_edit_data)
    edited_srv_df = st.data_editor(
        df_srv_input,
        num_rows="dynamic",
        use_container_width=True,
        key="data_editor_services",
        column_config={
            "Identyfikator": st.column_config.TextColumn("Klucz ID (unikalny)", required=True),
            "Etykieta skrócona": st.column_config.TextColumn("Etykieta (np. Stal, Alu)", width="small", required=True),
            "Pełna nazwa usługi": st.column_config.TextColumn("Pełna nazwa wyświetlana", width="large", required=True),
            "Czas trwania (min)": st.column_config.NumberColumn("Czas trwania (min)", min_value=10, max_value=240, step=5, required=True),
            "Domyślna cena (PLN)": st.column_config.NumberColumn("Cena domyślna (PLN)", min_value=0.0, step=10.0, required=True)
        }
    )

    st.markdown("---")

    # --- SEKCJA B: GODZINY PRACY W MIESIĄCACH ---
    st.subheader("🕒 Harmonogram Godzin Pracy (Wszystkie 12 Miesięcy)")
    months_names = [
        "1. Styczeń", "2. Luty", "3. Marzec", "4. Kwiecień", "5. Maj", "6. Czerwiec",
        "7. Lipiec", "8. Sierpień", "9. Wrzesień", "10. Październik", "11. Listopad", "12. Grudzień"
    ]
    monthly_dict = app_config.get("monthlyWorkingHours", {})
    m_rows = []
    for i in range(1, 13):
        m_k = str(i)
        mc = monthly_dict.get(m_k, {"start": "08:00", "end": "18:00", "saturdayStart": "08:00", "saturdayEnd": "14:00", "workSaturday": True, "note": ""})
        m_rows.append({
            "Miesiąc": months_names[i - 1],
            "Pon - Pt (Od)": mc.get("start", "08:00"),
            "Pon - Pt (Do)": mc.get("end", "18:00"),
            "Sobota (Od)": mc.get("saturdayStart", "08:00"),
            "Sobota (Do)": mc.get("saturdayEnd", "14:00"),
            "Czynne w soboty": bool(mc.get("workSaturday", True)),
            "Uwagi / Sezon": mc.get("note", "")
        })

    df_m_input = pd.DataFrame(m_rows)
    edited_months_df = st.data_editor(
        df_m_input,
        use_container_width=True,
        key="data_editor_months",
        column_config={
            "Miesiąc": st.column_config.TextColumn("Miesiąc", disabled=True),
            "Pon - Pt (Od)": st.column_config.TextColumn("Pon - Pt (Od)", width="small"),
            "Pon - Pt (Do)": st.column_config.TextColumn("Pon - Pt (Do)", width="small"),
            "Sobota (Od)": st.column_config.TextColumn("Sobota (Od)", width="small"),
            "Sobota (Do)": st.column_config.TextColumn("Sobota (Do)", width="small"),
            "Czynne w soboty": st.column_config.CheckboxColumn("Sobota czynna?"),
            "Uwagi / Sezon": st.column_config.TextColumn("Uwagi (np. Sezon zimowy)")
        }
    )

    st.markdown("---")

    # --- SEKCJA C: HASŁO, E-MAILE I NAGŁÓWEK ---
    st.subheader("🔐 Dostęp Pracowników i Nagłówek Kalendarza")
    c_p1, c_p2 = st.columns(2)
    cfg_pwd = c_p1.text_input("Hasło dostępu do Panelu Warsztatu:", value=app_config.get("adminPassword", "admin"), type="password")
    cfg_hdr = c_p2.text_input("Nagłówek kalendarza publicznego (telefon i nazwa):", value=app_config.get("publicHeader", "Wulkanizacja Michał - rezerwacja terminu 600223669"))

    curr_emails_val = app_config.get("allowedEmails", ["michal@twoje4kola.pl", "alert@itover.pl"])
    emails_txt = ", ".join(curr_emails_val) if isinstance(curr_emails_val, list) else str(curr_emails_val)
    cfg_emails = st.text_area("Uprawnione adresy e-mail pracowników (rozdzielone przecinkami):", value=emails_txt)

    st.markdown("---")
    st.subheader("✉️ Ustawienia wysyłki pokwitowań E-mail (SMTP)")
    st.caption("Dla Gmaila użyj hosta `smtp.gmail.com`, portu `587` (lub `465`) oraz **Hasła aplikacji** (App Password) z konta Google. Po wpisaniu danych kliknij najpierw Zapisz, a potem wyślij test.")
    cur_smtp = get_smtp_settings(app_config)
    sm1, sm2 = st.columns([3, 1])
    smtp_host_in = sm1.text_input("Serwer SMTP (host):", value=cur_smtp.get("host", "smtp.gmail.com"))
    smtp_port_in = sm2.number_input("Port SMTP:", value=int(cur_smtp.get("port", 587)), step=1)
    sm3, sm4 = st.columns(2)
    smtp_user_in = sm3.text_input("Login / E-mail nadawcy:", value=cur_smtp.get("user", ""))
    smtp_pass_in = sm4.text_input("Hasło / Hasło aplikacji SMTP:", value=cur_smtp.get("pass", ""), type="password")

    st_t1, st_t2 = st.columns([2.5, 1.5])
    test_to_in = st_t1.text_input("Adres do testu SMTP:", value=cur_smtp.get("user", ""), placeholder="np. michal@twoje4kola.pl", label_visibility="collapsed")
    if st_t2.button("🧪 Wyślij testowego e-maila", key="btn_test_smtp", use_container_width=True):
        if not smtp_host_in.strip() or not smtp_user_in.strip() or not smtp_pass_in.strip():
            st.warning("Wypełnij host, login i hasło SMTP przed testem.")
        elif not test_to_in.strip() or "@" not in test_to_in:
            st.warning("Podaj poprawny adres e-mail odbiorcy testu.")
        else:
            test_cfg = {"smtp": {"host": smtp_host_in.strip(), "port": int(smtp_port_in), "user": smtp_user_in.strip(), "pass": smtp_pass_in.strip()}}
            ok_t, msg_t = send_receipt_email(
                test_to_in.strip(),
                "Test SMTP — Twoje4Kola Jutrosin",
                "<h3>✅ Test SMTP zakończony sukcesem!</h3><p>Wysyłka pokwitowań depozytów z aplikacji Twoje4Kola Jutrosin działa poprawnie.</p>",
                test_cfg
            )
            if ok_t:
                st.success(f"✅ {msg_t}")
            else:
                st.error(f"❌ {msg_t}")

    if st.button("💾 Zapisz Całą Konfigurację i Słowniki", type="primary", use_container_width=True):
        new_services_list = []
        for _, r in edited_srv_df.iterrows():
            if str(r["Pełna nazwa usługi"]).strip():
                new_services_list.append({
                    "id": str(r["Identyfikator"]).strip(),
                    "shortLabel": str(r["Etykieta skrócona"]).strip(),
                    "name": str(r["Pełna nazwa usługi"]).strip(),
                    "durationMinutes": int(r["Czas trwania (min)"]),
                    "price": float(r["Domyślna cena (PLN)"])
                })
        app_config["services"] = new_services_list

        new_m_dict = {}
        for idx, r in edited_months_df.iterrows():
            m_idx_str = str(idx + 1)
            new_m_dict[m_idx_str] = {
                "start": str(r["Pon - Pt (Od)"]).strip(),
                "end": str(r["Pon - Pt (Do)"]).strip(),
                "saturdayStart": str(r["Sobota (Od)"]).strip(),
                "saturdayEnd": str(r["Sobota (Do)"]).strip(),
                "workSaturday": bool(r["Czynne w soboty"]),
                "note": str(r["Uwagi / Sezon"]).strip()
            }
        app_config["monthlyWorkingHours"] = new_m_dict

        app_config["adminPassword"] = cfg_pwd.strip()
        app_config["publicHeader"] = cfg_hdr.strip()
        parsed_e = [x.strip().lower() for x in cfg_emails.split(",") if x.strip()]
        app_config["allowedEmails"] = parsed_e
        app_config["smtp"] = {
            "host": smtp_host_in.strip(),
            "port": int(smtp_port_in),
            "user": smtp_user_in.strip(),
            "pass": smtp_pass_in.strip()
        }

        if save_config(app_config):
            st.success("✅ Pomyślnie zapisano wszystkie zmiany w konfiguracji, słowniku usług, SMTP i godzinach pracy!")
            st.rerun()
        else:
            st.error("Błąd podczas zapisywania konfiguracji do pliku.")
