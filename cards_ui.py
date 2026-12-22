import flet as ft
import json
import os

STORAGE_FILE = "wallet_cards.json"

CARD_THEMES = {
    "Girocard Blau": {"colors": ["#0F2027", "#203A43", "#2C5364"], "badge": "GIROCARD"},
    "Zugangskarte Schwarz": {"colors": ["#141414", "#2B2B2B"], "badge": "ACCESS PASS"},
    "Platin Silber": {"colors": ["#434343", "#000000"], "badge": "MEMBER"},
    "Smaragd Grün": {"colors": ["#134E5E", "#71B280"], "badge": "KEYCARD"},
    "Mitternacht Violett": {"colors": ["#240b36", "#c31432"], "badge": "VIP PASS"},
}


def load_cards():
    if os.path.exists(STORAGE_FILE):
        with open(STORAGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_cards(cards):
    with open(STORAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(cards, f, indent=2)


def build_emv_chip():
    """Goldener EMV-Chip für das realistische Kartendesign"""
    return ft.Container(
        width=44,
        height=32,
        border_radius=6,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_left,
            end=ft.alignment.bottom_right,
            colors=["#F6D365", "#FDA085", "#D4AF37"],
        ),
        border=ft.border.all(1, "#B8860B"),
        content=ft.Stack([
            ft.Container(left=14, top=0, bottom=0, width=1, bgcolor="#996515"),
            ft.Container(right=14, top=0, bottom=0, width=1, bgcolor="#996515"),
            ft.Container(top=10, left=0, right=0, height=1, bgcolor="#996515"),
            ft.Container(bottom=10, left=0, right=0, height=1, bgcolor="#996515"),
        ])
    )


def build_card_widget(card, on_tap=None):
    """Minimalistische Karte mit Chip, Kontaktlos-Symbol, Name & Nummer"""
    theme = CARD_THEMES.get(card["theme"], CARD_THEMES["Girocard Blau"])
    return ft.Container(
        on_click=lambda e: on_tap(card) if on_tap else None,
        height=205,
        border_radius=18,
        padding=22,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_left,
            end=ft.alignment.bottom_right,
            colors=theme["colors"],
        ),
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=15,
            color=ft.Colors.with_opacity(0.45, ft.Colors.BLACK),
            offset=ft.Offset(0, 8),
        ),
        content=ft.Column(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(theme["badge"], size=13, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE70),
                        ft.Icon(ft.Icons.CONTACTLESS, color=ft.Colors.WHITE70, size=24),
                    ],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        build_emv_chip(),
                        ft.Text(f"UID: {card['uid']}", size=12, font_family="monospace", color=ft.Colors.WHITE54),
                    ],
                ),
                ft.Column(
                    spacing=4,
                    controls=[
                        ft.Text(card["number"], size=17, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE, font_family="monospace"),
                        ft.Text(card["name"].upper(), size=12, color=ft.Colors.WHITE70),
                    ],
                ),
            ],
        ),
    )
