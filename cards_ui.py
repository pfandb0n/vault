import flet as ft
import json
import os

# Nutzt /var/mobile/Documents auf dem iPhone (unsandboxed), sonst lokalen Ordner am PC
if os.path.exists("/var/mobile/Documents"):
    STORAGE_FILE = "/var/mobile/Documents/vault_cards.json"
else:
    STORAGE_FILE = "wallet_cards.json"

CARD_THEMES = {
    "Obsidian Matt": {"colors": ["#141519", "#23252E"], "badge": "PRIVATE PASS", "accent": "#E5C158"},
    "Girocard Tiefblau": {"colors": ["#0B192C", "#1E3E62"], "badge": "GIROCARD", "accent": "#7FA1C3"},
    "Platin Titan": {"colors": ["#3A3D45", "#1C1D21"], "badge": "ACCESS CARD", "accent": "#D1D5DB"},
    "Smaragd Dunkel": {"colors": ["#0D2B26", "#1B4D3E"], "badge": "KEYCARD", "accent": "#6EE7B7"},
    "Bordeaux Samt": {"colors": ["#2C0B14", "#591628"], "badge": "MEMBER", "accent": "#FDA4AF"},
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
    return ft.Container(
        width=46,
        height=34,
        border_radius=7,
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=["#F7DF8B", "#D4AF37", "#AA821E"],
        ),
        border=ft.Border.all(1, "#8F6B14"),
        content=ft.Stack([
            ft.Container(left=15, top=0, bottom=0, width=1, bgcolor="#7A590C"),
            ft.Container(right=15, top=0, bottom=0, width=1, bgcolor="#7A590C"),
            ft.Container(top=11, left=0, right=0, height=1, bgcolor="#7A590C"),
            ft.Container(bottom=11, left=0, right=0, height=1, bgcolor="#7A590C"),
        ]),
    )

def build_card_widget(card, on_tap=None, on_delete=None):
    theme = CARD_THEMES.get(card["theme"], CARD_THEMES["Obsidian Matt"])
    header_controls = [
        ft.Text(theme["badge"], size=12, weight=ft.FontWeight.W_700, color=theme["accent"]),
    ]
    if on_delete:
        header_controls.append(
            ft.IconButton(
                icon=ft.Icons.DELETE_OUTLINE,
                icon_size=18,
                icon_color=ft.Colors.WHITE54,
                on_click=lambda e: on_delete(card),
            )
        )
    else:
        header_controls.append(ft.Icon(ft.Icons.CONTACTLESS, color=ft.Colors.WHITE60, size=22))

    return ft.Container(
        on_click=lambda e: on_tap(card) if on_tap else None,
        height=205,
        border_radius=20,
        padding=22,
        animate=ft.Animation(300, ft.AnimationCurve.EASE_OUT_CUBIC),
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=theme["colors"],
        ),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.12, ft.Colors.WHITE)),
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=20,
            color=ft.Colors.with_opacity(0.55, ft.Colors.BLACK),
            offset=ft.Offset(0, 10),
        ),
        content=ft.Column(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=header_controls),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        build_emv_chip(),
                        ft.Text(card["uid"], size=11, font_family="monospace", color=ft.Colors.WHITE38),
                    ],
                ),
                ft.Column(
                    spacing=3,
                    controls=[
                        ft.Text(card["number"], size=17, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE, font_family="monospace"),
                        ft.Text(card["name"].upper(), size=11, color=ft.Colors.WHITE60),
                    ],
                ),
            ],
        ),
    )
