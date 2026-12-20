import base64
import ctypes
import hashlib
import io
import json
import math
import os
import random
import re
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox
import urllib.parse
import urllib.request
import webbrowser
import zipfile
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

try:
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageTk
    HAS_PIL = True
except Exception:
    HAS_PIL = False

try:
    import pystray
    HAS_TRAY = True
except Exception:
    pystray = None
    HAS_TRAY = False

try:
    import winreg
except Exception:
    winreg = None

APP_TITLE = "PIX CLIENT LAUNCHER"
APP_VERSION = "v1"

BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

SHOP_URL = "https://printo-shop.com/collections/pix-hacks"

VERSIONS = [
    {
        "id": "v1.8-1.21.11",
        "brand": "PixHack",
        "label": "PixHack v1.8",
        "mc": "1.21.11",
        "mod_ver": "1.8",
        "bound_ver": "1.8.0",
        "has_ultra": False,
        "fallback_loader": "0.19.5",
        "desc": "Klassiker fuer Minecraft 1.21.11: Visual X-Ray, Freecam, Spieler-Radar, Smart-KillAura, 50ms ShieldBreak, Fly, PixVault-1.8 & Minigames.",
        "highlights": ["Visual X-Ray", "Freecam & Radar", "50ms ShieldBreak"],
        "license_files": ["pixhack_license_v1_8.dat"],
        "accent": "#b84dff",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "50ms ShieldBreak & Crit-Modi",
                "Auto-Sprint & Auto-Heal",
                "Fliegen (Normal & Anti-Kick) + NoFall",
                "Minigames beitreten",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray (Erze & Truhen)",
                "Freecam (Geister-Kamera)",
                "Spieler-Radar & Auto-Loeschen",
                "Ultra-Fly & Minigames hosten",
            ],
            "ultra": [
                "Erst ab PixHack v2.0 verfuegbar",
                "v1.8 bietet Free & Premium",
                "Fuer Self-Fight auf v2.0+ wechseln",
                "Fuer Auto-Lava auf v2.0+ wechseln",
                "Lizenz-System: PixVault-1.8",
            ],
        },
    },
    {
        "id": "v2.0-1.21.11",
        "brand": "PixHack",
        "label": "PixHack v2.0 (1.21.11)",
        "mc": "1.21.11",
        "mod_ver": "2.0",
        "bound_ver": "2.0.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "Ultra Pass Update fuer 1.21.11: Full Self Fighting, Auto-Lava, Auto-Heal, Freecam, Visual X-Ray, 48m Radar & PixVault-2.0.",
        "highlights": ["Full Self Fighting", "Auto-Lava & Heal", "Freecam & X-Ray"],
        "license_files": ["pixhack_license_v2_0.dat"],
        "accent": "#d946ef",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "50ms ShieldBreak & Crit-Modi",
                "Auto-Sprint & Auto-Heal",
                "Fliegen (Normal & Anti-Kick) + NoFall",
                "Minigames beitreten",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Spieler-Radar & Auto-Loeschen",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Unbegrenztes Full Self Fighting",
                "Auto-Lava (Feuer-Kombo)",
                "Automatische PvP-Assistenten",
                "Lizenz-System: PixVault-2.0",
            ],
        },
    },
    {
        "id": "v2.0-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.0 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.0",
        "bound_ver": "2.0.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "26.2 Port (Java 25): Full Self Fighting (Normal & Unauffaellig), Auto-Lava, Auto-Cobweb, Freecam, /pix Tarnmodus & PixVault-2.0.",
        "highlights": ["Self-Fight Unauff.", "Auto-Lava & Cobweb", "/pix Tarnmodus"],
        "license_files": ["pixhack_license_v2_0.dat"],
        "accent": "#e040fb",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "50ms ShieldBreak & Crit-Modi",
                "Auto-Sprint & Auto-Heal",
                "Fliegen + NoFall & Minigames",
                "/pix Service- & Tarnmodus",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal & Unauffaellig",
                "Auto-Lava & Auto-Cobweb",
                "Unbegrenzt ohne Tageslimit",
                "Lizenz-System: PixVault-2.0",
            ],
        },
    },
    {
        "id": "v2.1-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.1 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.1",
        "bound_ver": "2.1.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "Team-Update fuer 26.2 (Anti-Timer-Kick gefixt): /hunt, /team create|join|hunt, Positions-Merker bei Auto-Lava, Auto-Cobweb & PixVault-2.1.",
        "highlights": ["/hunt & /team", "Anti-Timer-Fix", "Lava-Merker"],
        "license_files": ["pixhack_license_v2_1.dat"],
        "accent": "#ffbe3b",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "Anti-Timer-Kick-Fix (kein Kick!)",
                "50ms ShieldBreak & Auto-Heal",
                "Fliegen + NoFall & /pix Modus",
                "Minigames beitreten",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal & Unauffaellig",
                "/hunt & /team (Team-Jagd)",
                "Auto-Lava Merker & Auto-Cobweb",
                "Lizenz-System: PixVault-2.1",
            ],
        },
    },
    {
        "id": "v2.2-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.2 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.2",
        "bound_ver": "2.2.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "Profi-Update fuer 26.2 (Anti-Timer-Kick gefixt): Self-Fight Normal / Unauffaellig / Profi + 1v1-Fix, Squad-Hunt (2-5+) & Soft-Block-Abbau.",
        "highlights": ["Profi Self-Fight", "Squad-Hunt 2-5+", "Anti-Timer-Fix"],
        "license_files": ["pixhack_license_v2_2.dat"],
        "accent": "#22d3ee",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "Anti-Timer-Kick-Fix (20 TPS safe)",
                "50ms ShieldBreak & Auto-Heal",
                "Fliegen + NoFall & Minigames",
                "/pix mit Launcher-Erkennung",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal, Unauff. & PROFI",
                "1v1-Fix + Offhand-Schild-Timing",
                "Squad-Hunt 360° (2-5+) & Weg-Abbau",
                "Auto-Lava, Cobweb & PixVault-2.2",
            ],
        },
    },
    {
        "id": "v2.2-26.3",
        "brand": "Pix Client",
        "label": "Pix Client v2.2 (26.3)",
        "mc": "26.3",
        "mod_ver": "2.2",
        "bound_ver": "2.2.0",
        "has_ultra": True,
        "fallback_loader": "0.20.1",
        "desc": "Pix Client v2.2 fuer MC 26.3 (SDL3 + Anti-Timer-Fix): Profi-Modus, 1v1-Fix, Squad-Hunt 360°, Soft-Block-Abbau & PixVault-2.2.",
        "highlights": ["Profi + 1v1-Fix", "Squad-Hunt 360°", "MC 26.3 SDL3"],
        "license_files": ["pixclient_license_v2_2.dat", "pixhack_license_v2_2.dat"],
        "accent": "#38e58d",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "MC 26.3 SDL3 + Anti-Timer-Fix",
                "50ms ShieldBreak & Auto-Heal",
                "Fliegen + NoFall & Minigames",
                "/pix mit Launcher-Erkennung",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal, Unauff. & PROFI",
                "1v1-Fix + Offhand-Schild-Timing",
                "Squad-Hunt 360° (2-5+) & Weg-Abbau",
                "Auto-Lava, Cobweb & PixVault-2.2",
            ],
        },
    },
    {
        "id": "v2.3-26.3",
        "brand": "Pix Client",
        "label": "Pix Client v2.3 Ghost (26.3)",
        "mc": "26.3",
        "mod_ver": "2.3",
        "bound_ver": "2.3.0",
        "has_ultra": True,
        "fallback_loader": "0.20.1",
        "desc": "Neuester Pix Client v2.3 fuer MC 26.3 (Ghost-Stealth & Anti-Spam): Server-exakte Anti-Spam-Firewall, GCD-Maus-Aiming, Zero Extra-Move-Pakete, 1-Tick ShieldBreak & PixVault-2.3.",
        "highlights": ["Anti-Spam-Firewall", "GCD Ghost-Stealth", "MC 26.3 SDL3"],
        "license_files": ["pixclient_license_v2_3.dat", "pixhack_license_v2_3.dat"],
        "accent": "#00f5d4",
        "packages": {
            "free": [
                "Ghost-Stealth (GCD-Aim & Anti-Spam)",
                "Kein Spam-Kick (Vanilla Budget-Guard)",
                "1-Tick ShieldBreak & Legit-KillAura",
                "Fliegen + Safe-NoFall & Minigames",
                "/pix mit Ghost-Stealth Status",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Silent Self-Fight (Normal/Unauff./Profi)",
                "Zero Extra-Rot/Crit Pakete (Anti-Cheat)",
                "Silent Squad-Hunt 360° & Weg-Abbau",
                "Auto-Lava, Cobweb & PixVault-2.3",
            ],
        },
    },
]

SKIN_POSES = [
    ("default", "Stehend"),
    ("marching", "Laufen"),
    ("lunging", "Kampf"),
    ("crouching", "Sneak"),
    ("head", "Kopf"),
]

FPS_BOOST_FLAGS = (
    "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=50 "
    "-XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC "
    "-XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 "
    "-XX:G1HeapRegionSize=8M -XX:G1ReservePercent=15"
)

THEMES = {
    "neon": {
        "name": "Neon Violett (Standard)",
        "BG": "#080412",
        "PANEL": "#110820",
        "CARD": "#1d0f36",
        "CARD_HOVER": "#2a164d",
        "SUB_CARD": "#150a28",
        "INPUT_BG": "#100620",
        "BORDER": "#6f2dc2",
        "BORDER_DIM": "#2e1754",
        "TEXT": "#f7f2ff",
        "MUTED": "#a896cc",
        "ACCENT": "#b84dff",
        "MAGENTA": "#f04dff",
        "CYAN": "#22d3ee",
        "GOLD": "#ffbe3b",
        "GREEN": "#38e58d",
        "RED": "#ff5c77",
        "STAGE_BG": "#080312",
    },
    "dark": {
        "name": "Dark Modus (Pitch Black)",
        "BG": "#0a0b0e",
        "PANEL": "#12141a",
        "CARD": "#1a1d24",
        "CARD_HOVER": "#252933",
        "SUB_CARD": "#14171d",
        "INPUT_BG": "#0e1015",
        "BORDER": "#3e4659",
        "BORDER_DIM": "#262b36",
        "TEXT": "#f2f4f8",
        "MUTED": "#9aa3b5",
        "ACCENT": "#7c6bff",
        "MAGENTA": "#a87dff",
        "CYAN": "#38bdf8",
        "GOLD": "#fbbf24",
        "GREEN": "#34d399",
        "RED": "#f87171",
        "STAGE_BG": "#0a0b0e",
    },
    "light": {
        "name": "Hell-Modus (Clean Light)",
        "BG": "#eaedf5",
        "PANEL": "#ffffff",
        "CARD": "#f3f5fb",
        "CARD_HOVER": "#e4e8f7",
        "SUB_CARD": "#ebeef8",
        "INPUT_BG": "#ffffff",
        "BORDER": "#7c4dff",
        "BORDER_DIM": "#cfd6e6",
        "TEXT": "#161829",
        "MUTED": "#545d78",
        "ACCENT": "#7c3aed",
        "MAGENTA": "#a21caf",
        "CYAN": "#0284c7",
        "GOLD": "#b45309",
        "GREEN": "#059669",
        "RED": "#dc2626",
        "STAGE_BG": "#130b24",
    },
    "cyber_blue": {
        "name": "Cyber Blue (Ocean Neon)",
        "BG": "#040b14",
        "PANEL": "#081524",
        "CARD": "#0f2238",
        "CARD_HOVER": "#16314f",
        "SUB_CARD": "#0b1a2c",
        "INPUT_BG": "#06101c",
        "BORDER": "#0ea5e9",
        "BORDER_DIM": "#173759",
        "TEXT": "#eef8ff",
        "MUTED": "#8cb3d4",
        "ACCENT": "#38bdf8",
        "MAGENTA": "#22d3ee",
        "CYAN": "#67e8f9",
        "GOLD": "#fbbf24",
        "GREEN": "#34d399",
        "RED": "#fb7185",
        "STAGE_BG": "#040b14",
    },
    "crimson": {
        "name": "Crimson Red (Obsidian)",
        "BG": "#100508",
        "PANEL": "#1a080e",
        "CARD": "#290e18",
        "CARD_HOVER": "#3b1422",
        "SUB_CARD": "#200a12",
        "INPUT_BG": "#14060a",
        "BORDER": "#e11d48",
        "BORDER_DIM": "#4c1727",
        "TEXT": "#fff1f4",
        "MUTED": "#c996a5",
        "ACCENT": "#f43f5e",
        "MAGENTA": "#fb7185",
        "CYAN": "#38bdf8",
        "GOLD": "#fbbf24",
        "GREEN": "#34d399",
        "RED": "#ff4d6d",
        "STAGE_BG": "#0f0407",
    },
}

BG = THEMES["neon"]["BG"]
PANEL = THEMES["neon"]["PANEL"]
CARD = THEMES["neon"]["CARD"]
CARD_HOVER = THEMES["neon"]["CARD_HOVER"]
SUB_CARD = THEMES["neon"]["SUB_CARD"]
INPUT_BG = THEMES["neon"]["INPUT_BG"]
BORDER = THEMES["neon"]["BORDER"]
BORDER_DIM = THEMES["neon"]["BORDER_DIM"]
TEXT = THEMES["neon"]["TEXT"]
MUTED = THEMES["neon"]["MUTED"]
ACCENT = THEMES["neon"]["ACCENT"]
MAGENTA = THEMES["neon"]["MAGENTA"]
CYAN = THEMES["neon"]["CYAN"]
GOLD = THEMES["neon"]["GOLD"]
GREEN = THEMES["neon"]["GREEN"]
RED = THEMES["neon"]["RED"]
STAGE_BG = THEMES["neon"]["STAGE_BG"]


def apply_global_theme(theme_key: str):
    global BG, PANEL, CARD, CARD_HOVER, SUB_CARD, INPUT_BG, BORDER, BORDER_DIM
    global TEXT, MUTED, ACCENT, MAGENTA, CYAN, GOLD, GREEN, RED, STAGE_BG
    t = THEMES.get(theme_key, THEMES["neon"])
    BG = t["BG"]
    PANEL = t["PANEL"]
    CARD = t["CARD"]
    CARD_HOVER = t["CARD_HOVER"]
    SUB_CARD = t["SUB_CARD"]
    INPUT_BG = t["INPUT_BG"]
    BORDER = t["BORDER"]
    BORDER_DIM = t["BORDER_DIM"]
    TEXT = t["TEXT"]
    MUTED = t["MUTED"]
    ACCENT = t["ACCENT"]
    MAGENTA = t["MAGENTA"]
    CYAN = t["CYAN"]
    GOLD = t["GOLD"]
    GREEN = t["GREEN"]
    RED = t["RED"]
    STAGE_BG = t["STAGE_BG"]




# ==============================================================================
# ROBLOX CLIENT ENGINE: LIVE-ERKENNUNG + HTTP-BRIDGE (127.0.0.1:47891) + .RBXMX EXPORT
# ==============================================================================
ROBLOX_BRIDGE_PORT = 47891


def _lua_escape(s: str) -> str:
    return (s or "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").replace("\r", " ")


def find_roblox_versions_dirs():
    """Findet alle installierten Roblox Versions-Ordner unter Windows."""
    dirs = []
    if sys.platform != "win32":
        return dirs
    roots = []
    local = os.environ.get("LOCALAPPDATA", "")
    if local:
        roots.append(Path(local) / "Roblox" / "Versions")
    for pf in ("PROGRAMFILES(X86)", "PROGRAMFILES"):
        v = os.environ.get(pf, "")
        if v:
            roots.append(Path(v) / "Roblox" / "Versions")
    for r in roots:
        if r.exists():
            for child in r.iterdir():
                if child.is_dir():
                    dirs.append(child)
    return dirs


def find_roblox_executable(exe_name: str):
    """Sucht RobloxPlayerBeta.exe oder RobloxStudioBeta.exe."""
    candidates = []
    for d in find_roblox_versions_dirs():
        p = d / exe_name
        if p.exists():
            candidates.append(p)
    if not candidates:
        return None
    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0]


def detect_running_roblox_processes():
    """Prueft leise (ohne Konsolenfenster), ob Roblox Player oder Roblox Studio laeuft."""
    player_running = False
    studio_running = False
    if sys.platform != "win32":
        return False, False
    try:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        res = subprocess.run(
            ["tasklist", "/FO", "CSV", "/NH"],
            capture_output=True, text=True, timeout=3, creationflags=flags
        )
        out_low = (res.stdout or "").lower()
        player_running = "robloxplayerbeta.exe" in out_low
        studio_running = "robloxstudiobeta.exe" in out_low
    except Exception:
        pass
    return player_running, studio_running


def parse_latest_roblox_log():
    """
    Liest die neueste Roblox-Logdatei unter %LOCALAPPDATA%\\Roblox\\logs, um live zu erkennen,
    ob der Spieler gerade in einem Spiel ist und welche PlaceId aktiv ist.
    """
    info = {"in_game": False, "place_id": "", "job_id": "", "log_age_s": 9999.0}
    if sys.platform != "win32":
        return info
    local = os.environ.get("LOCALAPPDATA", "")
    if not local:
        return info
    logs_dir = Path(local) / "Roblox" / "logs"
    if not logs_dir.exists():
        return info
    try:
        log_files = [p for p in logs_dir.glob("*.log") if p.is_file()]
        if not log_files:
            return info
        newest = max(log_files, key=lambda p: p.stat().st_mtime)
        info["log_age_s"] = max(0.0, time.time() - newest.stat().st_mtime)
        # Nur die letzten 64 KB lesen fuer Blitzgeschwindigkeit
        size = newest.stat().st_size
        with newest.open("rb") as fh:
            if size > 65536:
                fh.seek(size - 65536)
            chunk = fh.read().decode("utf-8", errors="ignore")

        last_join_idx = -1
        last_leave_idx = -1
        place_id = ""
        job_id = ""

        for m in re.finditer(r"Joining game '([^']+)' place (\d+)", chunk):
            last_join_idx = m.start()
            job_id = m.group(1)
            place_id = m.group(2)

        if not place_id:
            for m in re.finditer(r"placeId[=:\s]+(\d+)", chunk, re.IGNORECASE):
                last_join_idx = max(last_join_idx, m.start())
                place_id = m.group(1)

        for pat in (
            r"Sending disconnect with reason",
            r"Connection lost",
            r"leaveGame",
            r"ShutdownClient",
            r"Disconnected from server",
        ):
            for m in re.finditer(pat, chunk, re.IGNORECASE):
                if m.start() > last_leave_idx:
                    last_leave_idx = m.start()

        if last_join_idx > last_leave_idx and place_id:
            info["in_game"] = True
            info["place_id"] = place_id
            info["job_id"] = job_id
    except Exception:
        pass
    return info


def apply_roblox_fps_fflags(target_fps: int) -> int:
    """Schreibt DFIntTaskSchedulerTargetFps in ClientSettings/ClientAppSettings.json aller Roblox-Player-Ordner."""
    updated = 0
    for d in find_roblox_versions_dirs():
        if not (d / "RobloxPlayerBeta.exe").exists():
            continue
        cs_dir = d / "ClientSettings"
        cs_dir.mkdir(parents=True, exist_ok=True)
        cfg_file = cs_dir / "ClientAppSettings.json"
        data = {}
        if cfg_file.exists():
            try:
                data = json.loads(cfg_file.read_text(encoding="utf-8"))
            except Exception:
                data = {}
        if target_fps <= 60:
            data.pop("DFIntTaskSchedulerTargetFps", None)
        else:
            data["DFIntTaskSchedulerTargetFps"] = int(target_fps)
        cfg_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
        updated += 1
    return updated


class RobloxBridgeServer:
    """
    Lokaler 2-Wege HTTP-Bridge-Server auf 127.0.0.1:47891 fuer Live-Kommunikation
    zwischen Pix Client Launcher und Roblox (Studio / lokale Server mit aktiviertem HttpService).
    """
    def __init__(self, port: int = ROBLOX_BRIDGE_PORT):
        self.port = port
        self.httpd = None
        self.thread = None
        self.running = False
        self.lock = threading.Lock()

        self.command_queue = []
        self.last_heartbeat_ts = 0.0
        self.live_players = []
        self.live_place_id = ""
        self.live_place_name = ""
        self.live_is_studio = False
        self.live_fly_active = False
        self.live_noclip_active = False
        self.last_ack_msg = ""
        self.ack_log = []

        # OpenFront "Full Self Front" Live-Bridge State & Config (2-Wege Sync mit Revision!)
        self.of_config = {
            "enabled": False,
            "strategy": "ausgeglichen",
            "alliance_mode": "ai",  # "ai" | "manual" | "accept" | "ignore" | "reject"
            "auto_control": True,
            "auto_alliance_decide": True,
            "auto_alliance_send": True,
            "max_allies": 3,
            "auto_build": True,
            "build_city": True,
            "build_port": True,
            "build_factory": True,
            "build_defense": True,
            "build_sam": True,
            "build_silo": True,
            "troop_ratio": 52,
            "attack_ratio": 26,
            "cfg_rev": 1,
        }
        self.of_pending_ui_sync = None
        self.of_command_queue = []
        self.of_last_heartbeat_ts = 0.0
        self.of_state = {
            "in_match": False,
            "url": "",
            "gold": "—",
            "troops": "—",
            "strategy": "ausgeglichen",
            "enabled": False,
            "allies_accepted": 0,
            "allies_ignored": 0,
            "allies_rejected": 0,
            "allies_sent": 0,
            "buildings_built": 0,
            "expansions": 0,
            "win_chance": 74,
            "last_action": "Wartet auf openfront.io...",
            "log": [],
        }

    def start(self) -> bool:
        if self.running:
            return True
        bridge = self

        class BridgeHandler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                return  # Keine Konsolen-Ausgaben

            def _send_cors_headers(self):
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Allow-Private-Network", "true")

            def do_OPTIONS(self):
                self.send_response(204)
                self._send_cors_headers()
                self.send_header("Content-Length", "0")
                self.end_headers()

            def _send_json(self, code: int, payload: dict):
                raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def _read_json(self) -> dict:
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    if length <= 0 or length > 131072:
                        return {}
                    body = self.rfile.read(length).decode("utf-8", errors="ignore")
                    return json.loads(body) if body else {}
                except Exception:
                    return {}

            def do_GET(self):
                path = self.path.split("?", 1)[0]
                if path == "/api/ping":
                    self._send_json(200, {"ok": True, "app": "PixClientLauncher", "version": APP_VERSION, "port": bridge.port})
                elif path == "/api/poll":
                    with bridge.lock:
                        cmds = list(bridge.command_queue)
                        bridge.command_queue.clear()
                    self._send_json(200, {"ok": True, "commands": cmds})
                elif path == "/api/openfront/config":
                    with bridge.lock:
                        cfg = dict(bridge.of_config)
                        cmds = list(bridge.of_command_queue)
                        bridge.of_command_queue.clear()
                    self._send_json(200, {"ok": True, "config": cfg, "commands": cmds})
                else:
                    self._send_json(404, {"ok": False, "error": "not_found"})

            def do_POST(self):
                path = self.path.split("?", 1)[0]
                data = self._read_json()
                if path == "/api/heartbeat":
                    with bridge.lock:
                        bridge.last_heartbeat_ts = time.time()
                        players = data.get("players")
                        if isinstance(players, list):
                            bridge.live_players = [str(p) for p in players if str(p).strip()]
                        bridge.live_place_id = str(data.get("placeId", "") or "")
                        bridge.live_place_name = str(data.get("placeName", "") or "")
                        bridge.live_is_studio = bool(data.get("isStudio", False))
                        bridge.live_fly_active = bool(data.get("flyActive", False))
                        bridge.live_noclip_active = bool(data.get("noclipActive", False))
                    self._send_json(200, {"ok": True})
                elif path == "/api/ack":
                    msg = str(data.get("message", "") or "").strip()
                    if msg:
                        ts = datetime.now().strftime("%H:%M:%S")
                        with bridge.lock:
                            bridge.last_ack_msg = f"[{ts}] {msg}"
                            bridge.ack_log.append(bridge.last_ack_msg)
                            if len(bridge.ack_log) > 25:
                                bridge.ack_log = bridge.ack_log[-25:]
                    self._send_json(200, {"ok": True})
                elif path == "/api/openfront/state":
                    bridge._ingest_openfront_state(data, default_source="browser")
                    self._send_json(200, {"ok": True})
                else:
                    self._send_json(404, {"ok": False, "error": "not_found"})

        for cand_port in (self.port, self.port + 1, self.port + 2):
            try:
                self.httpd = ThreadingHTTPServer(("127.0.0.1", cand_port), BridgeHandler)
                self.httpd.daemon_threads = True
                self.port = cand_port
                self.running = True
                self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True, name="PixRobloxBridge")
                self.thread.start()
                return True
            except Exception:
                continue
        return False

    def stop(self):
        self.running = False
        if self.httpd is not None:
            try:
                self.httpd.shutdown()
                self.httpd.server_close()
            except Exception:
                pass
            self.httpd = None

    def enqueue_command(self, action: str, target: str = "", arg1: str = "", arg2: str = ""):
        with self.lock:
            self.command_queue.append({
                "action": action,
                "target": target,
                "arg1": arg1,
                "arg2": arg2,
                "ts": int(time.time() * 1000),
            })

    def get_snapshot(self) -> dict:
        with self.lock:
            age = time.time() - self.last_heartbeat_ts if self.last_heartbeat_ts > 0 else 9999.0
            return {
                "running": self.running,
                "port": self.port,
                "connected": age <= 5.5,
                "players": list(self.live_players),
                "place_id": self.live_place_id,
                "place_name": self.live_place_name,
                "is_studio": self.live_is_studio,
                "fly_active": self.live_fly_active,
                "noclip_active": self.live_noclip_active,
                "last_ack": self.last_ack_msg,
                "ack_log": list(self.ack_log),
            }

    def set_openfront_config(self, cfg: dict):
        with self.lock:
            rev = int(self.of_config.get("cfg_rev", 1)) + 1
            self.of_config.update(cfg)
            self.of_config["cfg_rev"] = rev

    def enqueue_openfront_command(self, action: str, arg: str = ""):
        with self.lock:
            self.of_command_queue.append({
                "action": action,
                "arg": arg,
                "ts": int(time.time() * 1000),
            })

    def consume_openfront_sync_bundle(self):
        with self.lock:
            cfg = dict(self.of_config)
            cmds = list(self.of_command_queue)
            self.of_command_queue.clear()
            return cfg, cmds

    def consume_pending_openfront_ui_sync(self):
        with self.lock:
            res = self.of_pending_ui_sync
            self.of_pending_ui_sync = None
            return res

    def _ingest_openfront_state(self, data: dict, default_source: str = "browser"):
        if not isinstance(data, dict):
            return
        with self.lock:
            self.of_last_heartbeat_ts = time.time()
            self.of_state["source"] = str(data.get("source", default_source) or default_source)
            for k in (
                "in_match", "url", "gold", "troops", "strategy", "enabled",
                "allies_accepted", "allies_ignored", "allies_rejected",
                "allies_sent", "buildings_built", "expansions", "win_chance", "last_action"
            ):
                if k in data:
                    self.of_state[k] = data[k]

            # Wenn der Spieler IM SPIEL die Strategie oder Einstellungen umentscheidet -> im Launcher uebernehmen!
            ov = data.get("cfg_override")
            if isinstance(ov, dict) and ov:
                allowed = {
                    "enabled", "strategy", "alliance_mode", "auto_control",
                    "auto_alliance_decide", "auto_alliance_send", "max_allies",
                    "auto_build", "troop_ratio", "attack_ratio",
                }
                clean_ov = {k: v for k, v in ov.items() if k in allowed}
                if clean_ov:
                    self.of_config.update(clean_ov)
                    self.of_pending_ui_sync = dict(self.of_config)

            ev = str(data.get("event", "") or "").strip()
            if ev:
                ts = datetime.now().strftime("%H:%M:%S")
                line = f"[{ts}] {ev}"
                self.of_state["last_action"] = line
                self.of_state["log"].append(line)
                if len(self.of_state["log"]) > 30:
                    self.of_state["log"] = self.of_state["log"][-30:]

    def update_openfront_state_from_cdp(self, data: dict):
        self._ingest_openfront_state(data, default_source="steam")

    def get_openfront_snapshot(self) -> dict:
        with self.lock:
            age = time.time() - self.of_last_heartbeat_ts if self.of_last_heartbeat_ts > 0 else 9999.0
            snap = dict(self.of_state)
            snap["connected"] = age <= 6.0
            snap["port"] = self.port
            snap["source"] = self.of_state.get("source", "browser")
            snap["log"] = list(self.of_state.get("log", []))
            return snap


def generate_roblox_server_luau(admins_csv: str, fly_speed: int, noclip: bool, bridge_port: int = ROBLOX_BRIDGE_PORT) -> str:
    admins = [a.strip() for a in (admins_csv or "").split(",") if a.strip()]
    if not admins:
        admins = ["DeinRobloxName"]
    admin_entries = ",\n".join(f'    ["{_lua_escape(a.lower())}"] = true' for a in admins)
    noclip_lua = "true" if noclip else "false"
    spd = max(16, min(300, int(fly_speed)))

    return f"""-- =====================================================================
-- PIX CLIENT ROBLOX ADMIN & FLY SUITE - SERVER SCRIPT + LIVE BRIDGE
-- Einfuegen in: ServerScriptService -> Script ("PixAdminServer")
-- (Oder einfach die exportierte PixClientRobloxAdmin.rbxmx in Roblox Studio ziehen!)
-- Generiert von Pix Client Launcher {APP_VERSION}
-- =====================================================================

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")
local StarterPlayer = game:GetService("StarterPlayer")

local BRIDGE_URL = "http://127.0.0.1:{int(bridge_port)}"
local DEFAULT_FLY_SPEED = {spd}
local DEFAULT_NOCLIP = {noclip_lua}

-- Auto-Installer falls als .rbxmx Modell in Workspace/ServerScriptService gezogen:
do
    local sps = StarterPlayer:FindFirstChild("StarterPlayerScripts")
    local embeddedClient = script:FindFirstChild("PixAdminClient")
        or (script.Parent and script.Parent:FindFirstChild("PixAdminClient"))
    if embeddedClient and sps and not sps:FindFirstChild("PixAdminClient") then
        local c = embeddedClient:Clone()
        c.Disabled = false
        c.Parent = sps
        for _, plr in ipairs(Players:GetPlayers()) do
            local pg = plr:FindFirstChild("PlayerGui")
            if pg and not pg:FindFirstChild("PixAdminClient") then
                local c2 = embeddedClient:Clone()
                c2.Disabled = false
                c2.Parent = pg
            end
        end
    end
end

-- Admin-Liste (Kleinschreibung - automatisch aus Pix Client Launcher uebernommen)
local ADMINS = {{
{admin_entries}
}}

local SessionBans = {{}}
local remote = ReplicatedStorage:FindFirstChild("PixClientAdminRE")
if not remote then
    remote = Instance.new("RemoteEvent")
    remote.Name = "PixClientAdminRE"
    remote.Parent = ReplicatedStorage
end

local function isAdmin(player)
    if not player then return false end
    if ADMINS[string.lower(player.Name)] then return true end
    if game.CreatorId > 0 and player.UserId == game.CreatorId then return true end
    if RunService:IsStudio() then return true end
    return false
end

local function findPlayerByPartialName(query)
    if not query or query == "" then return nil end
    local low = string.lower(query)
    for _, plr in ipairs(Players:GetPlayers()) do
        if string.lower(plr.Name) == low or string.lower(plr.DisplayName) == low then
            return plr
        end
    end
    for _, plr in ipairs(Players:GetPlayers()) do
        if string.sub(string.lower(plr.Name), 1, #low) == low then
            return plr
        end
    end
    return nil
end

local function getPrimaryAdmin()
    for _, plr in ipairs(Players:GetPlayers()) do
        if isAdmin(plr) then return plr end
    end
    return Players:GetPlayers()[1]
end

local function bridgeAck(msg)
    pcall(function()
        HttpService:PostAsync(
            BRIDGE_URL .. "/api/ack",
            HttpService:JSONEncode({{ message = tostring(msg) }}),
            Enum.HttpContentType.ApplicationJson
        )
    end)
end

local function notify(admin, msg)
    if admin and admin.Parent then
        remote:FireClient(admin, "Notify", msg)
    end
    bridgeAck(msg)
end

local function banPlayer(admin, target, reason, durationSec)
    if not target or (admin and target == admin) then
        notify(admin, "Du kannst dich nicht selbst bannen!")
        return
    end
    local cleanReason = (reason and reason ~= "") and reason or "Vom Pix Admin Panel gebannt."
    SessionBans[target.UserId] = cleanReason
    local ok = pcall(function()
        Players:BanAsync({{
            UserIds = {{ target.UserId }},
            Duration = durationSec or -1,
            DisplayReason = cleanReason,
            PrivateReason = "PixAdmin Ban",
            ExcludeAltAccounts = false,
            ApplyToUniverse = true,
        }})
    end)
    if target.Parent then
        target:Kick("[PIX ADMIN BAN] " .. cleanReason)
    end
    notify(admin, target.Name .. (ok and " dauerhaft gebannt (BanAsync)!" or " gebannt & gekickt (Session-Ban)!"))
end

local function executeAction(admin, action, targetName, arg1, arg2, fromBridge)
    if not fromBridge and not isAdmin(admin) then return end
    if not admin then admin = getPrimaryAdmin() end
    action = string.lower(tostring(action or ""))

    if action == "checkadmin" then
        if admin then
            remote:FireClient(admin, "AdminGranted", {{
                flySpeed = DEFAULT_FLY_SPEED,
                noclip = DEFAULT_NOCLIP,
            }})
        end
        return
    end

    if action == "announce" then
        local text = tostring(targetName or "")
        if text ~= "" then
            local byName = admin and admin.Name or "PIX CLIENT"
            remote:FireAllClients("Announce", text, byName)
            bridgeAck("Ankuendigung gesendet: " .. text)
        end
        return
    end

    if action == "unban" then
        local uname = tostring(targetName or "")
        if uname == "" then return end
        local ok, uid = pcall(function() return Players:GetUserIdFromNameAsync(uname) end)
        if ok and uid then
            SessionBans[uid] = nil
            pcall(function()
                Players:UnbanAsync({{ UserIds = {{ uid }}, ApplyToUniverse = true }})
            end)
            notify(admin, uname .. " wurde entbannt!")
        else
            notify(admin, "Spieler '" .. uname .. "' nicht gefunden.")
        end
        return
    end

    local target = (targetName and targetName ~= "" and targetName ~= "me")
        and findPlayerByPartialName(targetName)
        or admin

    if not target then
        notify(admin, "Spieler '" .. tostring(targetName) .. "' nicht gefunden.")
        return
    end

    local char = target.Character
    local hrp = char and char:FindFirstChild("HumanoidRootPart")
    local hum = char and char:FindFirstChildOfClass("Humanoid")

    if action == "kick" then
        if admin and target == admin then
            notify(admin, "Du kannst dich nicht selbst kicken!")
            return
        end
        local reason = (arg1 and arg1 ~= "") and tostring(arg1) or "Vom Pix Admin Panel gekickt."
        target:Kick("[PIX ADMIN KICK] " .. reason)
        notify(admin, target.Name .. " wurde gekickt.")

    elseif action == "ban" then
        banPlayer(admin, target, tostring(arg1 or ""), -1)

    elseif action == "tempban" then
        local hours = tonumber(arg2) or 24
        banPlayer(admin, target, tostring(arg1 or ""), hours * 3600)

    elseif action == "goto" then
        local aHrp = admin and admin.Character and admin.Character:FindFirstChild("HumanoidRootPart")
        if aHrp and hrp then
            aHrp.CFrame = hrp.CFrame * CFrame.new(0, 0, 4)
            notify(admin, "Teleportiert zu " .. target.Name)
        end

    elseif action == "bring" then
        local aHrp = admin and admin.Character and admin.Character:FindFirstChild("HumanoidRootPart")
        if aHrp and hrp then
            hrp.CFrame = aHrp.CFrame * CFrame.new(0, 0, -4)
            notify(admin, target.Name .. " zu dir geholt.")
        end

    elseif action == "freeze" then
        if hrp then
            hrp.Anchored = true
            notify(admin, target.Name .. " eingefroren.")
        end

    elseif action == "unfreeze" then
        if hrp then
            hrp.Anchored = false
            notify(admin, target.Name .. " aufgetaut.")
        end

    elseif action == "heal" then
        if hum then
            hum.Health = hum.MaxHealth
            notify(admin, target.Name .. " voll geheilt.")
        end

    elseif action == "god" then
        if hum then
            if hum.MaxHealth == math.huge then
                hum.MaxHealth = 100
                hum.Health = 100
                notify(admin, "Godmode AUS fuer " .. target.Name)
            else
                hum.MaxHealth = math.huge
                hum.Health = math.huge
                notify(admin, "Godmode AN fuer " .. target.Name)
            end
        end

    elseif action == "speed" then
        if hum then
            local spdVal = math.clamp(tonumber(arg1) or 50, 8, 250)
            hum.WalkSpeed = spdVal
            notify(admin, "WalkSpeed fuer " .. target.Name .. " = " .. spdVal)
        end

    elseif action == "fly" then
        local state = (arg1 == nil or arg1 == true or arg1 == "on" or arg1 == "true")
        local spdVal = tonumber(arg2) or DEFAULT_FLY_SPEED
        remote:FireClient(target, "SetFly", state, spdVal, DEFAULT_NOCLIP)
        notify(admin, "Fly " .. (state and "AN" or "AUS") .. " fuer " .. target.Name)

    elseif action == "unfly" then
        remote:FireClient(target, "SetFly", false, DEFAULT_FLY_SPEED, DEFAULT_NOCLIP)
        notify(admin, "Fly AUS fuer " .. target.Name)

    elseif action == "noclip" then
        local state = (arg1 == true or arg1 == "on" or arg1 == "true")
        remote:FireClient(target, "SetNoclip", state)
        notify(admin, "Noclip " .. (state and "AN" or "AUS") .. " fuer " .. target.Name)
    end
end

remote.OnServerEvent:Connect(function(player, action, targetName, arg1, arg2)
    executeAction(player, action, targetName, arg1, arg2, false)
end)

Players.PlayerAdded:Connect(function(player)
    if SessionBans[player.UserId] then
        player:Kick("[PIX ADMIN BAN] " .. SessionBans[player.UserId])
        return
    end
    if isAdmin(player) then
        task.delay(0.8, function()
            if player.Parent then
                remote:FireClient(player, "AdminGranted", {{
                    flySpeed = DEFAULT_FLY_SPEED,
                    noclip = DEFAULT_NOCLIP,
                }})
            end
        end)
        player.Chatted:Connect(function(msg)
            if string.sub(msg, 1, 1) ~= ":" then return end
            local parts = string.split(string.sub(msg, 2), " ")
            local cmd = string.lower(parts[1] or "")
            local target = parts[2] or ""
            local rest = (#parts >= 3) and table.concat(parts, " ", 3) or ""
            if cmd == "fly" then
                executeAction(player, "fly", target ~= "" and target or "me", true, DEFAULT_FLY_SPEED, false)
            elseif cmd == "unfly" then
                executeAction(player, "unfly", target ~= "" and target or "me", false, DEFAULT_FLY_SPEED, false)
            elseif cmd == "kick" or cmd == "ban" or cmd == "unban" or cmd == "bring" or cmd == "goto"
                or cmd == "freeze" or cmd == "unfreeze" or cmd == "heal" or cmd == "god" or cmd == "speed" then
                executeAction(player, cmd, target, rest, nil, false)
            elseif cmd == "announce" then
                executeAction(player, "announce", table.concat(parts, " ", 2), nil, nil, false)
            end
        end)
    end
end)

-- =====================================================================
-- LIVE-KOMMUNIKATIONS-BRIDGE ZUM PIX CLIENT LAUNCHER (127.0.0.1:{int(bridge_port)})
-- Hinweis: In Roblox Studio unter Game Settings -> Security -> Allow HTTP Requests = AN!
-- =====================================================================
task.spawn(function()
    local hbCounter = 0
    while true do
        task.wait(0.45)
        hbCounter += 1
        if hbCounter >= 3 then
            hbCounter = 0
            local names = {{}}
            for _, plr in ipairs(Players:GetPlayers()) do
                table.insert(names, plr.Name)
            end
            pcall(function()
                HttpService:PostAsync(
                    BRIDGE_URL .. "/api/heartbeat",
                    HttpService:JSONEncode({{
                        placeId = tostring(game.PlaceId),
                        placeName = tostring(game.Name),
                        isStudio = RunService:IsStudio(),
                        players = names,
                    }}),
                    Enum.HttpContentType.ApplicationJson
                )
            end)
        end

        local ok, resp = pcall(function()
            return HttpService:GetAsync(BRIDGE_URL .. "/api/poll")
        end)
        if ok and resp and resp ~= "" then
            local decOk, data = pcall(function()
                return HttpService:JSONDecode(resp)
            end)
            if decOk and type(data) == "table" and type(data.commands) == "table" then
                for _, cmd in ipairs(data.commands) do
                    executeAction(getPrimaryAdmin(), cmd.action, cmd.target, cmd.arg1, cmd.arg2, true)
                end
            end
        end
    end
end)
"""


def generate_roblox_client_luau(fly_key: str, panel_key: str, fly_speed: int, noclip: bool) -> str:
    fk = fly_key if fly_key in ("F", "E", "G", "LeftAlt") else "F"
    pk = panel_key if panel_key in ("RightShift", "F4", "M", "P") else "RightShift"
    spd = max(16, min(300, int(fly_speed)))
    nc = "true" if noclip else "false"

    return f"""-- =====================================================================
-- PIX CLIENT ROBLOX ADMIN & FLY SUITE - CLIENT SCRIPT (LOCAL)
-- Einfuegen in: StarterPlayer -> StarterPlayerScripts -> LocalScript ("PixAdminClient")
-- Tasten: Fly = [{fk}] | Admin-Panel = [{pk}] | Hoch = Space | Runter = Shift | Turbo = Ctrl
-- =====================================================================

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local player = Players.LocalPlayer
local remote = ReplicatedStorage:WaitForChild("PixClientAdminRE")

local FLY_KEY = Enum.KeyCode.{fk}
local PANEL_KEY = Enum.KeyCode.{pk}

local isAdmin = false
local flying = false
local noclipEnabled = {nc}
local flySpeed = {spd}
local selectedTargetName = player.Name

local flyAttachment, flyVel, flyAlign = nil, nil, nil
local gui, mainFrame, playerListFrame, reasonBox, statusLbl, flyBtn, noclipBtn, announceBanner

local function stopFly()
    flying = false
    if flyVel then flyVel:Destroy(); flyVel = nil end
    if flyAlign then flyAlign:Destroy(); flyAlign = nil end
    if flyAttachment then flyAttachment:Destroy(); flyAttachment = nil end
    local char = player.Character
    local hum = char and char:FindFirstChildOfClass("Humanoid")
    if hum then hum.PlatformStand = false end
    if char then
        for _, p in ipairs(char:GetDescendants()) do
            if p:IsA("BasePart") then p.CanCollide = true end
        end
    end
    if flyBtn then flyBtn.Text = "Fly [{fk}]: AUS" end
end

local function startFly()
    local char = player.Character
    local hrp = char and char:FindFirstChild("HumanoidRootPart")
    local hum = char and char:FindFirstChildOfClass("Humanoid")
    if not hrp or not hum then return end

    stopFly()
    flying = true
    hum.PlatformStand = true

    flyAttachment = Instance.new("Attachment")
    flyAttachment.Name = "PixFlyAttachment"
    flyAttachment.Parent = hrp

    flyVel = Instance.new("LinearVelocity")
    flyVel.Attachment0 = flyAttachment
    flyVel.MaxForce = math.huge
    flyVel.VectorVelocity = Vector3.zero
    flyVel.Parent = hrp

    flyAlign = Instance.new("AlignOrientation")
    flyAlign.Attachment0 = flyAttachment
    flyAlign.Mode = Enum.OrientationAlignmentMode.OneAttachment
    flyAlign.MaxTorque = math.huge
    flyAlign.Responsiveness = 45
    flyAlign.CFrame = workspace.CurrentCamera.CFrame
    flyAlign.Parent = hrp

    if flyBtn then flyBtn.Text = "Fly [{fk}]: AN" end
end

local function toggleFly()
    if not isAdmin then return end
    if flying then stopFly() else startFly() end
end

RunService.RenderStepped:Connect(function()
    if not flying then return end
    local char = player.Character
    local hrp = char and char:FindFirstChild("HumanoidRootPart")
    local cam = workspace.CurrentCamera
    if not hrp or not cam or not flyVel or not flyAlign then
        stopFly()
        return
    end
    local dir = Vector3.zero
    if UserInputService:IsKeyDown(Enum.KeyCode.W) then dir += cam.CFrame.LookVector end
    if UserInputService:IsKeyDown(Enum.KeyCode.S) then dir -= cam.CFrame.LookVector end
    if UserInputService:IsKeyDown(Enum.KeyCode.D) then dir += cam.CFrame.RightVector end
    if UserInputService:IsKeyDown(Enum.KeyCode.A) then dir -= cam.CFrame.RightVector end
    if UserInputService:IsKeyDown(Enum.KeyCode.Space) then dir += Vector3.new(0, 1, 0) end
    if UserInputService:IsKeyDown(Enum.KeyCode.LeftShift) then dir -= Vector3.new(0, 1, 0) end

    local mult = UserInputService:IsKeyDown(Enum.KeyCode.LeftControl) and 2.0 or 1.0
    if dir.Magnitude > 0.01 then
        flyVel.VectorVelocity = dir.Unit * (flySpeed * mult)
    else
        flyVel.VectorVelocity = Vector3.zero
    end
    flyAlign.CFrame = cam.CFrame
end)

RunService.Stepped:Connect(function()
    if flying and noclipEnabled and player.Character then
        for _, p in ipairs(player.Character:GetDescendants()) do
            if p:IsA("BasePart") then p.CanCollide = false end
        end
    end
end)

player.CharacterAdded:Connect(function()
    stopFly()
end)

local function refreshPlayerList()
    if not playerListFrame then return end
    for _, child in ipairs(playerListFrame:GetChildren()) do
        if child:IsA("TextButton") then child:Destroy() end
    end
    local y = 0
    for _, plr in ipairs(Players:GetPlayers()) do
        local b = Instance.new("TextButton")
        b.Size = UDim2.new(1, -6, 0, 28)
        b.Position = UDim2.new(0, 3, 0, y)
        b.BackgroundColor3 = (plr.Name == selectedTargetName) and Color3.fromRGB(150, 55, 235) or Color3.fromRGB(28, 15, 52)
        b.TextColor3 = Color3.fromRGB(245, 240, 255)
        b.Font = Enum.Font.GothamBold
        b.TextSize = 13
        b.Text = plr.Name .. (plr == player and " (Du)" or "")
        b.BorderSizePixel = 0
        local uc = Instance.new("UICorner"); uc.CornerRadius = UDim.new(0, 6); uc.Parent = b
        b.MouseButton1Click:Connect(function()
            selectedTargetName = plr.Name
            if statusLbl then statusLbl.Text = "Ziel: " .. plr.Name end
            refreshPlayerList()
        end)
        b.Parent = playerListFrame
        y += 32
    end
    playerListFrame.CanvasSize = UDim2.new(0, 0, 0, y + 6)
end

local function makeActionBtn(parent, text, col, x, y, w, h, cb)
    local b = Instance.new("TextButton")
    b.Size = UDim2.new(0, w, 0, h)
    b.Position = UDim2.new(0, x, 0, y)
    b.BackgroundColor3 = col
    b.TextColor3 = Color3.fromRGB(255, 255, 255)
    b.Font = Enum.Font.GothamBold
    b.TextSize = 12
    b.Text = text
    b.BorderSizePixel = 0
    local uc = Instance.new("UICorner"); uc.CornerRadius = UDim.new(0, 7); uc.Parent = b
    b.MouseButton1Click:Connect(cb)
    b.Parent = parent
    return b
end

local function buildAdminGui()
    if gui then gui:Destroy() end
    gui = Instance.new("ScreenGui")
    gui.Name = "PixClientRobloxAdmin"
    gui.ResetOnSpawn = false
    gui.Parent = player:WaitForChild("PlayerGui")

    announceBanner = Instance.new("TextLabel")
    announceBanner.Size = UDim2.new(0.6, 0, 0, 38)
    announceBanner.Position = UDim2.new(0.2, 0, 0, 12)
    announceBanner.BackgroundColor3 = Color3.fromRGB(22, 10, 44)
    announceBanner.TextColor3 = Color3.fromRGB(34, 211, 238)
    announceBanner.Font = Enum.Font.GothamBold
    announceBanner.TextSize = 15
    announceBanner.Visible = false
    local ac = Instance.new("UICorner"); ac.CornerRadius = UDim.new(0, 10); ac.Parent = announceBanner
    local ast = Instance.new("UIStroke"); ast.Color = Color3.fromRGB(184, 77, 255); ast.Thickness = 2; ast.Parent = announceBanner
    announceBanner.Parent = gui

    local openBtn = makeActionBtn(gui, "PIX ADMIN [{pk}]", Color3.fromRGB(145, 45, 225), 14, 14, 145, 32, function()
        if mainFrame then mainFrame.Visible = not mainFrame.Visible end
    end)
    openBtn.ZIndex = 5

    mainFrame = Instance.new("Frame")
    mainFrame.Size = UDim2.new(0, 520, 0, 380)
    mainFrame.Position = UDim2.new(0.5, -260, 0.5, -190)
    mainFrame.BackgroundColor3 = Color3.fromRGB(15, 8, 28)
    mainFrame.Active = true
    mainFrame.Draggable = true
    mainFrame.Visible = true
    local mc = Instance.new("UICorner"); mc.CornerRadius = UDim.new(0, 12); mc.Parent = mainFrame
    local ms = Instance.new("UIStroke"); ms.Color = Color3.fromRGB(184, 77, 255); ms.Thickness = 2; ms.Parent = mainFrame
    mainFrame.Parent = gui

    local title = Instance.new("TextLabel")
    title.Size = UDim2.new(1, -20, 0, 34)
    title.Position = UDim2.new(0, 12, 0, 6)
    title.BackgroundTransparency = 1
    title.TextXAlignment = Enum.TextXAlignment.Left
    title.TextColor3 = Color3.fromRGB(240, 120, 255)
    title.Font = Enum.Font.GothamBlack
    title.TextSize = 16
    title.Text = "PIX CLIENT — ROBLOX ADMIN & FLY PANEL"
    title.Parent = mainFrame

    playerListFrame = Instance.new("ScrollingFrame")
    playerListFrame.Size = UDim2.new(0, 175, 0, 290)
    playerListFrame.Position = UDim2.new(0, 12, 0, 46)
    playerListFrame.BackgroundColor3 = Color3.fromRGB(10, 5, 20)
    playerListFrame.BorderSizePixel = 0
    playerListFrame.ScrollBarThickness = 5
    local pc = Instance.new("UICorner"); pc.CornerRadius = UDim.new(0, 8); pc.Parent = playerListFrame
    playerListFrame.Parent = mainFrame

    reasonBox = Instance.new("TextBox")
    reasonBox.Size = UDim2.new(0, 308, 0, 30)
    reasonBox.Position = UDim2.new(0, 198, 0, 46)
    reasonBox.BackgroundColor3 = Color3.fromRGB(24, 12, 46)
    reasonBox.TextColor3 = Color3.fromRGB(255, 255, 255)
    reasonBox.PlaceholderText = "Grund / Nachricht / Unban-Name..."
    reasonBox.Text = ""
    reasonBox.Font = Enum.Font.Gotham
    reasonBox.TextSize = 13
    local rc = Instance.new("UICorner"); rc.CornerRadius = UDim.new(0, 6); rc.Parent = reasonBox
    reasonBox.Parent = mainFrame

    local ax, ay = 198, 86
    flyBtn = makeActionBtn(mainFrame, "Fly [{fk}]: AUS", Color3.fromRGB(32, 165, 115), ax, ay, 148, 32, toggleFly)
    noclipBtn = makeActionBtn(mainFrame, "Noclip: " .. (noclipEnabled and "AN" or "AUS"), Color3.fromRGB(45, 115, 195), ax + 160, ay, 148, 32, function()
        noclipEnabled = not noclipEnabled
        noclipBtn.Text = "Noclip: " .. (noclipEnabled and "AN" or "AUS")
    end)

    ay += 40
    makeActionBtn(mainFrame, "KICKEN", Color3.fromRGB(215, 120, 35), ax, ay, 96, 32, function()
        remote:FireServer("kick", selectedTargetName, reasonBox.Text)
    end)
    makeActionBtn(mainFrame, "BAN (PERM)", Color3.fromRGB(210, 42, 68), ax + 106, ay, 96, 32, function()
        remote:FireServer("ban", selectedTargetName, reasonBox.Text)
    end)
    makeActionBtn(mainFrame, "BAN (24H)", Color3.fromRGB(170, 35, 95), ax + 212, ay, 96, 32, function()
        remote:FireServer("tempban", selectedTargetName, reasonBox.Text, 24)
    end)

    ay += 40
    makeActionBtn(mainFrame, "Goto (Zu Ziel)", Color3.fromRGB(85, 50, 165), ax, ay, 148, 32, function()
        remote:FireServer("goto", selectedTargetName)
    end)
    makeActionBtn(mainFrame, "Bring (Herholen)", Color3.fromRGB(85, 50, 165), ax + 160, ay, 148, 32, function()
        remote:FireServer("bring", selectedTargetName)
    end)

    ay += 40
    makeActionBtn(mainFrame, "Freeze", Color3.fromRGB(35, 130, 185), ax, ay, 96, 32, function()
        remote:FireServer("freeze", selectedTargetName)
    end)
    makeActionBtn(mainFrame, "Unfreeze", Color3.fromRGB(35, 155, 145), ax + 106, ay, 96, 32, function()
        remote:FireServer("unfreeze", selectedTargetName)
    end)
    makeActionBtn(mainFrame, "Godmode", Color3.fromRGB(165, 115, 25), ax + 212, ay, 96, 32, function()
        remote:FireServer("god", selectedTargetName)
    end)

    ay += 40
    makeActionBtn(mainFrame, "Speed 60", Color3.fromRGB(110, 45, 190), ax, ay, 96, 32, function()
        remote:FireServer("speed", selectedTargetName, 60)
    end)
    makeActionBtn(mainFrame, "Speed 16", Color3.fromRGB(70, 45, 120), ax + 106, ay, 96, 32, function()
        remote:FireServer("speed", selectedTargetName, 16)
    end)
    makeActionBtn(mainFrame, "Heilen", Color3.fromRGB(38, 160, 95), ax + 212, ay, 96, 32, function()
        remote:FireServer("heal", selectedTargetName)
    end)

    ay += 40
    makeActionBtn(mainFrame, "Ankuendigung senden", Color3.fromRGB(145, 45, 210), ax, ay, 198, 32, function()
        if reasonBox.Text ~= "" then
            remote:FireServer("announce", reasonBox.Text)
        end
    end)
    makeActionBtn(mainFrame, "Unban", Color3.fromRGB(40, 130, 95), ax + 208, ay, 100, 32, function()
        if reasonBox.Text ~= "" then
            remote:FireServer("unban", reasonBox.Text)
        end
    end)

    statusLbl = Instance.new("TextLabel")
    statusLbl.Size = UDim2.new(1, -24, 0, 26)
    statusLbl.Position = UDim2.new(0, 12, 1, -32)
    statusLbl.BackgroundTransparency = 1
    statusLbl.TextXAlignment = Enum.TextXAlignment.Left
    statusLbl.TextColor3 = Color3.fromRGB(56, 229, 141)
    statusLbl.Font = Enum.Font.GothamBold
    statusLbl.TextSize = 12
    statusLbl.Text = "Admin aktiv! Ziel: " .. selectedTargetName .. " | Fly: [{fk}] (Space/Shift/Ctrl)"
    statusLbl.Parent = mainFrame

    refreshPlayerList()
end

Players.PlayerAdded:Connect(refreshPlayerList)
Players.PlayerRemoving:Connect(refreshPlayerList)

UserInputService.InputBegan:Connect(function(input, gp)
    if gp or not isAdmin then return end
    if input.KeyCode == FLY_KEY then
        toggleFly()
    elseif input.KeyCode == PANEL_KEY and mainFrame then
        mainFrame.Visible = not mainFrame.Visible
    end
end)

remote.OnClientEvent:Connect(function(kind, a, b, c)
    if kind == "AdminGranted" then
        isAdmin = true
        if type(a) == "table" then
            if a.flySpeed then flySpeed = a.flySpeed end
            if a.noclip ~= nil then noclipEnabled = a.noclip end
        end
        buildAdminGui()
    elseif kind == "SetFly" then
        isAdmin = true
        if b then flySpeed = b end
        if c ~= nil then noclipEnabled = c end
        if a then startFly() else stopFly() end
    elseif kind == "SetNoclip" then
        noclipEnabled = (a == true)
        if noclipBtn then noclipBtn.Text = "Noclip: " .. (noclipEnabled and "AN" or "AUS") end
    elseif kind == "Notify" then
        if statusLbl then statusLbl.Text = "OK: " .. tostring(a) end
    elseif kind == "Announce" then
        if announceBanner then
            announceBanner.Text = "[ADMIN " .. tostring(b or "") .. "] " .. tostring(a or "")
            announceBanner.Visible = true
            task.delay(5, function()
                if announceBanner then announceBanner.Visible = false end
            end)
        end
    end
end)

remote:FireServer("CheckAdmin")
"""


def is_roblox_foreground_window() -> bool:
    """Prueft unter Windows, ob aktuell das Roblox-Fenster im Vordergrund aktiv ist."""
    if sys.platform != "win32":
        return False
    try:
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return False
        length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return False
        buf = ctypes.create_unicode_buffer(length + 1)
        ctypes.windll.user32.GetWindowTextW(hwnd, buf, length + 1)
        return "roblox" in (buf.value or "").lower()
    except Exception:
        return False


def win32_key_down(vk_code: int) -> bool:
    if sys.platform != "win32":
        return False
    try:
        return bool(ctypes.windll.user32.GetAsyncKeyState(vk_code) & 0x8000)
    except Exception:
        return False


def win32_tap_key(vk_code: int):
    """Sendet einen kurzen Tastendruck (nur aufgerufen, wenn Roblox im Vordergrund ist)."""
    if sys.platform != "win32":
        return
    try:
        KEYEVENTF_KEYUP = 0x0002
        ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)
        time.sleep(0.025)
        ctypes.windll.user32.keybd_event(vk_code, 0, KEYEVENTF_KEYUP, 0)
    except Exception:
        pass


def win32_left_click():
    if sys.platform != "win32":
        return
    try:
        MOUSEEVENTF_LEFTDOWN = 0x0002
        MOUSEEVENTF_LEFTUP = 0x0004
        ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
    except Exception:
        pass


def generate_roblox_standalone_client_luau(fly_key: str, panel_key: str, fly_speed: int, noclip: bool) -> str:
    """
    100% eigenstaendiges Client-Only Luau Skript — KEIN Server-Skript in Roblox Studio noetig!
    Erstellt direkt im Spiel das schwebende PixClient In-Game Panel mit:
      - Freiem Fliegen [F] (WASD + Space/Shift + Ctrl 2x Turbo)
      - Noclip (durch Waende fliegen)
      - WalkSpeed (16 / 40 / 80 / 140) & JumpPower (50 / 100 / 160)
      - Infinite Jump (in der Luft springen)
      - Spieler-ESP (Highlight-Umrisse durch Waende)
      - Spielerliste: Goto (Teleport zu Spieler) & Lokal Ausblenden
    """
    fk = fly_key if fly_key in ("F", "E", "G", "LeftAlt") else "F"
    pk = panel_key if panel_key in ("RightShift", "F4", "M", "P") else "RightShift"
    spd = max(16, min(300, int(fly_speed)))
    nc = "true" if noclip else "false"

    return f"""-- =====================================================================
-- PIX CLIENT IN-GAME PANEL — STANDALONE CLIENT-ONLY (KEIN SERVER NOETIG!)
-- Funktioniert komplett ohne ServerScriptService / RemoteEvents!
-- Tasten: Fly = [{fk}] | Panel ein/aus = [{pk}] | Hoch = Space | Runter = Shift | Turbo = Ctrl
-- =====================================================================

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local player = Players.LocalPlayer
local FLY_KEY = Enum.KeyCode.{fk}
local PANEL_KEY = Enum.KeyCode.{pk}

local flying = false
local noclipEnabled = {nc}
local infJumpEnabled = false
local espEnabled = false
local flySpeed = {spd}
local walkSpeedVal = 16
local jumpPowerVal = 50
local selectedTargetName = player.Name
local hiddenPlayers = {{}}

local flyAttachment, flyVel, flyAlign = nil, nil, nil
local gui, mainFrame, playerListFrame, statusLbl, flyBtn, noclipBtn, infJumpBtn, espBtn

local function setStatus(txt)
    if statusLbl then statusLbl.Text = txt end
end

local function stopFly()
    flying = false
    if flyVel then flyVel:Destroy(); flyVel = nil end
    if flyAlign then flyAlign:Destroy(); flyAlign = nil end
    if flyAttachment then flyAttachment:Destroy(); flyAttachment = nil end
    local char = player.Character
    local hum = char and char:FindFirstChildOfClass("Humanoid")
    if hum then hum.PlatformStand = false end
    if char then
        for _, p in ipairs(char:GetDescendants()) do
            if p:IsA("BasePart") then p.CanCollide = true end
        end
    end
    if flyBtn then flyBtn.Text = "Fly [{fk}]: AUS" end
end

local function startFly()
    local char = player.Character
    local hrp = char and char:FindFirstChild("HumanoidRootPart")
    local hum = char and char:FindFirstChildOfClass("Humanoid")
    if not hrp or not hum then return end

    stopFly()
    flying = true
    hum.PlatformStand = true

    flyAttachment = Instance.new("Attachment")
    flyAttachment.Name = "PixFlyAttachment"
    flyAttachment.Parent = hrp

    flyVel = Instance.new("LinearVelocity")
    flyVel.Attachment0 = flyAttachment
    flyVel.MaxForce = math.huge
    flyVel.VectorVelocity = Vector3.zero
    flyVel.Parent = hrp

    flyAlign = Instance.new("AlignOrientation")
    flyAlign.Attachment0 = flyAttachment
    flyAlign.Mode = Enum.OrientationAlignmentMode.OneAttachment
    flyAlign.MaxTorque = math.huge
    flyAlign.Responsiveness = 45
    flyAlign.CFrame = workspace.CurrentCamera.CFrame
    flyAlign.Parent = hrp

    if flyBtn then flyBtn.Text = "Fly [{fk}]: AN" end
    setStatus("Fly AN (Tempo: " .. tostring(flySpeed) .. ") | Space/Shift/Ctrl")
end

local function toggleFly()
    if flying then
        stopFly()
        setStatus("Fly AUS")
    else
        startFly()
    end
end

local function applyStatsToHumanoid()
    local char = player.Character
    local hum = char and char:FindFirstChildOfClass("Humanoid")
    if not hum then return end
    hum.WalkSpeed = walkSpeedVal
    hum.UseJumpPower = true
    hum.JumpPower = jumpPowerVal
end

local function refreshEsp()
    for _, plr in ipairs(Players:GetPlayers()) do
        if plr ~= player and plr.Character then
            local existing = plr.Character:FindFirstChild("PixClientESP")
            if espEnabled then
                if not existing then
                    local hl = Instance.new("Highlight")
                    hl.Name = "PixClientESP"
                    hl.FillColor = Color3.fromRGB(184, 77, 255)
                    hl.OutlineColor = Color3.fromRGB(34, 211, 238)
                    hl.FillTransparency = 0.65
                    hl.OutlineTransparency = 0.0
                    hl.Parent = plr.Character
                end
            elseif existing then
                existing:Destroy()
            end
        end
    end
end

local function applyLocalHide(plr, hide)
    if not plr or plr == player or not plr.Character then return end
    for _, desc in ipairs(plr.Character:GetDescendants()) do
        if desc:IsA("BasePart") or desc:IsA("Decal") then
            desc.LocalTransparencyModifier = hide and 1 or 0
        end
    end
end

RunService.RenderStepped:Connect(function()
    if not flying then return end
    local char = player.Character
    local hrp = char and char:FindFirstChild("HumanoidRootPart")
    local cam = workspace.CurrentCamera
    if not hrp or not cam or not flyVel or not flyAlign then
        stopFly()
        return
    end
    local dir = Vector3.zero
    if UserInputService:IsKeyDown(Enum.KeyCode.W) then dir += cam.CFrame.LookVector end
    if UserInputService:IsKeyDown(Enum.KeyCode.S) then dir -= cam.CFrame.LookVector end
    if UserInputService:IsKeyDown(Enum.KeyCode.D) then dir += cam.CFrame.RightVector end
    if UserInputService:IsKeyDown(Enum.KeyCode.A) then dir -= cam.CFrame.RightVector end
    if UserInputService:IsKeyDown(Enum.KeyCode.Space) then dir += Vector3.new(0, 1, 0) end
    if UserInputService:IsKeyDown(Enum.KeyCode.LeftShift) then dir -= Vector3.new(0, 1, 0) end

    local mult = UserInputService:IsKeyDown(Enum.KeyCode.LeftControl) and 2.0 or 1.0
    if dir.Magnitude > 0.01 then
        flyVel.VectorVelocity = dir.Unit * (flySpeed * mult)
    else
        flyVel.VectorVelocity = Vector3.zero
    end
    flyAlign.CFrame = cam.CFrame
end)

RunService.Stepped:Connect(function()
    if (flying or noclipEnabled) and noclipEnabled and player.Character then
        for _, p in ipairs(player.Character:GetDescendants()) do
            if p:IsA("BasePart") then p.CanCollide = false end
        end
    end
end)

UserInputService.JumpRequest:Connect(function()
    if not infJumpEnabled then return end
    local char = player.Character
    local hum = char and char:FindFirstChildOfClass("Humanoid")
    if hum then
        hum:ChangeState(Enum.HumanoidStateType.Jumping)
    end
end)

player.CharacterAdded:Connect(function()
    stopFly()
    task.wait(0.4)
    applyStatsToHumanoid()
end)

local function findTargetPlayer()
    for _, plr in ipairs(Players:GetPlayers()) do
        if plr.Name == selectedTargetName then return plr end
    end
    return nil
end

local function refreshPlayerList()
    if not playerListFrame then return end
    for _, child in ipairs(playerListFrame:GetChildren()) do
        if child:IsA("TextButton") then child:Destroy() end
    end
    local y = 0
    for _, plr in ipairs(Players:GetPlayers()) do
        local b = Instance.new("TextButton")
        b.Size = UDim2.new(1, -6, 0, 26)
        b.Position = UDim2.new(0, 3, 0, y)
        b.BackgroundColor3 = (plr.Name == selectedTargetName) and Color3.fromRGB(150, 55, 235) or Color3.fromRGB(28, 15, 52)
        b.TextColor3 = Color3.fromRGB(245, 240, 255)
        b.Font = Enum.Font.GothamBold
        b.TextSize = 12
        b.Text = plr.Name .. (plr == player and " (Du)" or (hiddenPlayers[plr.Name] and " [Aus]" or ""))
        b.BorderSizePixel = 0
        local uc = Instance.new("UICorner"); uc.CornerRadius = UDim.new(0, 6); uc.Parent = b
        b.MouseButton1Click:Connect(function()
            selectedTargetName = plr.Name
            setStatus("Ziel gewaehlt: " .. plr.Name)
            refreshPlayerList()
        end)
        b.Parent = playerListFrame
        y += 30
    end
    playerListFrame.CanvasSize = UDim2.new(0, 0, 0, y + 6)
end

local function makeBtn(parent, text, col, x, y, w, h, cb)
    local b = Instance.new("TextButton")
    b.Size = UDim2.new(0, w, 0, h)
    b.Position = UDim2.new(0, x, 0, y)
    b.BackgroundColor3 = col
    b.TextColor3 = Color3.fromRGB(255, 255, 255)
    b.Font = Enum.Font.GothamBold
    b.TextSize = 12
    b.Text = text
    b.BorderSizePixel = 0
    local uc = Instance.new("UICorner"); uc.CornerRadius = UDim.new(0, 7); uc.Parent = b
    b.MouseButton1Click:Connect(cb)
    b.Parent = parent
    return b
end

local function buildGui()
    local old = player:WaitForChild("PlayerGui"):FindFirstChild("PixClientStandalonePanel")
    if old then old:Destroy() end

    gui = Instance.new("ScreenGui")
    gui.Name = "PixClientStandalonePanel"
    gui.ResetOnSpawn = false
    gui.Parent = player:WaitForChild("PlayerGui")

    local toggleBtn = makeBtn(gui, "PIX CLIENT [{pk}]", Color3.fromRGB(145, 45, 225), 14, 14, 158, 32, function()
        if mainFrame then mainFrame.Visible = not mainFrame.Visible end
    end)
    toggleBtn.ZIndex = 5

    mainFrame = Instance.new("Frame")
    mainFrame.Size = UDim2.new(0, 500, 0, 345)
    mainFrame.Position = UDim2.new(0.5, -250, 0.5, -172)
    mainFrame.BackgroundColor3 = Color3.fromRGB(15, 8, 28)
    mainFrame.Active = true
    mainFrame.Draggable = true
    mainFrame.Visible = true
    local mc = Instance.new("UICorner"); mc.CornerRadius = UDim.new(0, 12); mc.Parent = mainFrame
    local ms = Instance.new("UIStroke"); ms.Color = Color3.fromRGB(34, 211, 238); ms.Thickness = 2; ms.Parent = mainFrame
    mainFrame.Parent = gui

    local title = Instance.new("TextLabel")
    title.Size = UDim2.new(1, -24, 0, 32)
    title.Position = UDim2.new(0, 12, 0, 6)
    title.BackgroundTransparency = 1
    title.TextXAlignment = Enum.TextXAlignment.Left
    title.TextColor3 = Color3.fromRGB(34, 211, 238)
    title.Font = Enum.Font.GothamBlack
    title.TextSize = 15
    title.Text = "PIX CLIENT — IN-GAME PANEL (CLIENT-ONLY)"
    title.Parent = mainFrame

    playerListFrame = Instance.new("ScrollingFrame")
    playerListFrame.Size = UDim2.new(0, 165, 0, 260)
    playerListFrame.Position = UDim2.new(0, 12, 0, 44)
    playerListFrame.BackgroundColor3 = Color3.fromRGB(10, 5, 20)
    playerListFrame.BorderSizePixel = 0
    playerListFrame.ScrollBarThickness = 5
    local pc = Instance.new("UICorner"); pc.CornerRadius = UDim.new(0, 8); pc.Parent = playerListFrame
    playerListFrame.Parent = mainFrame

    local ax, ay = 188, 44
    flyBtn = makeBtn(mainFrame, "Fly [{fk}]: AUS", Color3.fromRGB(32, 165, 115), ax, ay, 145, 32, toggleFly)
    noclipBtn = makeBtn(mainFrame, "Noclip: " .. (noclipEnabled and "AN" or "AUS"), Color3.fromRGB(45, 115, 195), ax + 155, ay, 145, 32, function()
        noclipEnabled = not noclipEnabled
        noclipBtn.Text = "Noclip: " .. (noclipEnabled and "AN" or "AUS")
        setStatus("Noclip " .. (noclipEnabled and "AN" or "AUS"))
    end)

    ay += 40
    infJumpBtn = makeBtn(mainFrame, "Inf-Jump: AUS", Color3.fromRGB(115, 50, 195), ax, ay, 145, 32, function()
        infJumpEnabled = not infJumpEnabled
        infJumpBtn.Text = "Inf-Jump: " .. (infJumpEnabled and "AN" or "AUS")
        setStatus("Infinite Jump " .. (infJumpEnabled and "AN" or "AUS"))
    end)
    espBtn = makeBtn(mainFrame, "Spieler-ESP: AUS", Color3.fromRGB(175, 45, 155), ax + 155, ay, 145, 32, function()
        espEnabled = not espEnabled
        espBtn.Text = "Spieler-ESP: " .. (espEnabled and "AN" or "AUS")
        refreshEsp()
        setStatus("Spieler-ESP " .. (espEnabled and "AN" or "AUS"))
    end)

    ay += 42
    makeBtn(mainFrame, "Speed 16", Color3.fromRGB(65, 45, 115), ax, ay, 70, 30, function() walkSpeedVal = 16; applyStatsToHumanoid(); setStatus("WalkSpeed = 16") end)
    makeBtn(mainFrame, "Speed 45", Color3.fromRGB(95, 50, 170), ax + 76, ay, 70, 30, function() walkSpeedVal = 45; applyStatsToHumanoid(); setStatus("WalkSpeed = 45") end)
    makeBtn(mainFrame, "Speed 90", Color3.fromRGB(125, 55, 210), ax + 152, ay, 70, 30, function() walkSpeedVal = 90; applyStatsToHumanoid(); setStatus("WalkSpeed = 90") end)
    makeBtn(mainFrame, "Speed 150", Color3.fromRGB(165, 45, 220), ax + 228, ay, 72, 30, function() walkSpeedVal = 150; applyStatsToHumanoid(); setStatus("WalkSpeed = 150") end)

    ay += 38
    makeBtn(mainFrame, "Jump 50", Color3.fromRGB(40, 95, 130), ax, ay, 96, 30, function() jumpPowerVal = 50; applyStatsToHumanoid(); setStatus("JumpPower = 50") end)
    makeBtn(mainFrame, "Jump 110", Color3.fromRGB(35, 130, 175), ax + 102, ay, 96, 30, function() jumpPowerVal = 110; applyStatsToHumanoid(); setStatus("JumpPower = 110") end)
    makeBtn(mainFrame, "Jump 180", Color3.fromRGB(25, 165, 210), ax + 204, ay, 96, 30, function() jumpPowerVal = 180; applyStatsToHumanoid(); setStatus("JumpPower = 180") end)

    ay += 40
    makeBtn(mainFrame, "Fly-Tempo +25", Color3.fromRGB(32, 135, 110), ax, ay, 145, 30, function()
        flySpeed = math.min(250, flySpeed + 25)
        setStatus("Fly-Tempo = " .. tostring(flySpeed))
    end)
    makeBtn(mainFrame, "Fly-Tempo -25", Color3.fromRGB(70, 80, 105), ax + 155, ay, 145, 30, function()
        flySpeed = math.max(20, flySpeed - 25)
        setStatus("Fly-Tempo = " .. tostring(flySpeed))
    end)

    ay += 40
    makeBtn(mainFrame, "Teleport zu Ziel", Color3.fromRGB(85, 50, 175), ax, ay, 145, 32, function()
        local t = findTargetPlayer()
        local myHrp = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
        local tHrp = t and t.Character and t.Character:FindFirstChild("HumanoidRootPart")
        if myHrp and tHrp then
            myHrp.CFrame = tHrp.CFrame * CFrame.new(0, 0, 3)
            setStatus("Teleportiert zu " .. t.Name)
        end
    end)
    makeBtn(mainFrame, "Ziel ausblenden", Color3.fromRGB(185, 65, 85), ax + 155, ay, 145, 32, function()
        local t = findTargetPlayer()
        if t and t ~= player then
            local nextState = not hiddenPlayers[t.Name]
            hiddenPlayers[t.Name] = nextState
            applyLocalHide(t, nextState)
            refreshPlayerList()
            setStatus(t.Name .. (nextState and " lokal ausgeblendet" or " wieder sichtbar"))
        end
    end)

    statusLbl = Instance.new("TextLabel")
    statusLbl.Size = UDim2.new(1, -24, 0, 24)
    statusLbl.Position = UDim2.new(0, 12, 1, -30)
    statusLbl.BackgroundTransparency = 1
    statusLbl.TextXAlignment = Enum.TextXAlignment.Left
    statusLbl.TextColor3 = Color3.fromRGB(56, 229, 141)
    statusLbl.Font = Enum.Font.GothamBold
    statusLbl.TextSize = 12
    statusLbl.Text = "Bereit! Druecke [{fk}] fuer Fly | [{pk}] fuer Panel (kein Server-Skript noetig)"
    statusLbl.Parent = mainFrame

    refreshPlayerList()
end

Players.PlayerAdded:Connect(function(plr)
    refreshPlayerList()
    plr.CharacterAdded:Connect(function()
        task.wait(0.5)
        if espEnabled then refreshEsp() end
    end)
end)
Players.PlayerRemoving:Connect(refreshPlayerList)

UserInputService.InputBegan:Connect(function(input, gp)
    if gp then return end
    if input.KeyCode == FLY_KEY then
        toggleFly()
    elseif input.KeyCode == PANEL_KEY and mainFrame then
        mainFrame.Visible = not mainFrame.Visible
    end
end)

buildGui()
"""


def generate_roblox_rbxmx_model(server_src: str, client_src: str) -> str:
    """
    Erzeugt eine fertige .rbxmx Roblox-Modelldatei (Drag & Drop direkt in Roblox Studio!).
    PixAdminServer enthaelt PixAdminClient und installiert sich beim Spielstart automatisch selbst.
    """
    srv_xml = xml_escape(server_src)
    cli_xml = xml_escape(client_src)
    return f"""<roblox version="4">
  <Item class="Script" referent="RBX0">
    <Properties>
      <string name="Name">PixAdminServer</string>
      <bool name="Disabled">false</bool>
      <ProtectedString name="Source">{srv_xml}</ProtectedString>
    </Properties>
    <Item class="LocalScript" referent="RBX1">
      <Properties>
        <string name="Name">PixAdminClient</string>
        <bool name="Disabled">true</bool>
        <ProtectedString name="Source">{cli_xml}</ProtectedString>
      </Properties>
    </Item>
  </Item>
</roblox>
"""


# ==============================================================================
# OPENFRONT.IO — "FULL SELF FRONT" AUTOPILOT ENGINE & BROWSER EXTENSION GENERATOR
# ==============================================================================
OPENFRONT_URL = "https://openfront.io"

OPENFRONT_STRATEGIES = {
    "grossmacht": {
        "name": "Grossmacht",
        "tag": "REICH & EXPANSION",
        "color": "#ff5c77",
        "troop_ratio": 75,
        "attack_ratio": 32,
        "max_allies": 2,
        "alliance_mode": "ai",
        "win_chance": 68,
        "win_chance_note": "Stark im Mid-/Late-Game, Risiko bei fruehem Mehrfrontenkrieg",
        "desc": "Aggressives Wachstum & Grenz-Dominanz: 75% Truppen, starke Offensiven, baut zuerst Verteidigungsposten, Staedte, Raketensilos & Flugabwehr. Lehnt schwache Nachbarn ab (zum Erobern) und sichert nur 1-2 starke Flanken.",
        "build_order": ["defense", "city", "silo", "sam", "port", "factory"],
        "alliance_summary": "Schwach -> Ablehnen | Mittel -> Ignorieren | Starke Flanke -> Annehmen",
    },
    "militaer": {
        "name": "Militaer",
        "tag": "TOTALE KRIEGSFUEHRUNG",
        "color": "#ff3b3b",
        "troop_ratio": 88,
        "attack_ratio": 38,
        "max_allies": 1,
        "alliance_mode": "ai",
        "win_chance": 58,
        "win_chance_note": "Sehr stark im Early-Rush & 1v1, schwaechere Spaet-Wirtschaft",
        "desc": "Maximale Feuerkraft & Dauer-Offensive: 88% Truppen / 12% Arbeiter, harte 38%-Angriffe, baut sofort Verteidigungsposten, Raketensilos, Flugabwehr (SAM) & Staedte. Lehnt fast alle Allianzen ab (max. 1 taktischer Pakt).",
        "build_order": ["defense", "silo", "sam", "city", "port", "factory"],
        "alliance_summary": "Fast alle Ablehnen & Erobern | Max. 1 starker Flanken-Pakt",
    },
    "millionaer": {
        "name": "Millionaer",
        "tag": "GOLD & WIRTSCHAFT",
        "color": "#ffbe3b",
        "troop_ratio": 35,
        "attack_ratio": 20,
        "max_allies": 5,
        "alliance_mode": "ai",
        "win_chance": 64,
        "win_chance_note": "Sehr stark im Late-Game durch Gold, verwundbar gegen Frueh-Rush",
        "desc": "Maximaler Gold-Gewinn: 65% Arbeiter, baut zuerst Haefen, Fabriken & Staedte fuer riesiges Handels-Einkommen + SAM-Schutz. Nimmt friedliche/reiche Allianzen an und sendet aktiv Handels-Allianzen.",
        "build_order": ["port", "factory", "city", "sam", "defense", "silo"],
        "alliance_summary": "Friedlich/Reich -> Annehmen & Senden | Mini-Bot -> Ignorieren",
    },
    "drehkreuz": {
        "name": "Drehkreuz",
        "tag": "HANDELS- & HAFEN-NETZ",
        "color": "#22d3ee",
        "troop_ratio": 45,
        "attack_ratio": 24,
        "max_allies": 5,
        "alliance_mode": "ai",
        "win_chance": 62,
        "win_chance_note": "Top auf Wasser-/Handelskarten, abhaengig von sicheren Kuesten",
        "desc": "Zentrales Handels-Drehkreuz: 55% Arbeiter, maximaler Ausbau von Haefen (Seehandel) und Fabriken (Zug-Netz) plus Grenz-Festungen. Sendet proaktiv Allianzen an moeglichst viele erreichbare Handelspartner.",
        "build_order": ["port", "factory", "city", "defense", "sam", "silo"],
        "alliance_summary": "Handelspartner -> Aktiv Senden & Annehmen | Angreifer -> Ablehnen",
    },
    "ausgeglichen": {
        "name": "Ausgeglichen",
        "tag": "ADAPTIVER ALLROUNDER",
        "color": "#38e58d",
        "troop_ratio": 52,
        "attack_ratio": 26,
        "max_allies": 3,
        "alliance_mode": "ai",
        "win_chance": 74,
        "win_chance_note": "Konstanteste Siegquote ueber alle Karten & Spielphasen",
        "desc": "Intelligente Balance aus Wachstum, Gold & Verteidigung: 52% Truppen / 48% Arbeiter, ausgewogener Mix aus Staedten, Haefen, Verteidigung, Fabriken & SAM. Bewertet jede Allianz-Anfrage dynamisch.",
        "build_order": ["city", "port", "defense", "factory", "sam", "silo"],
        "alliance_summary": "Dynamische KI-Wertung: Annehmen, Ignorieren oder Ablehnen + eigene senden",
    },
    "du_entscheidest": {
        "name": "Du entscheidest",
        "tag": "LIVE UMENTSCHEIDEN",
        "color": "#c084fc",
        "troop_ratio": 55,
        "attack_ratio": 25,
        "max_allies": 3,
        "alliance_mode": "manual",
        "win_chance": 80,
        "win_chance_note": "Hoechstes Potenzial durch Live-Wechsel & eigene Reaktionen",
        "desc": "Freie Live-Kontrolle mitten im Match: Du kannst dich jederzeit im Spiel umentscheiden! Wechsle live per Klick oder Alt+1..6 in jedes andere Profil, stelle Allianzen (Manuell / Annehmen / Ignorieren / Ablehnen / KI), Truppen % sowie Auto-Front & Auto-Bau direkt im HUD um.",
        "build_order": ["city", "defense", "port", "factory", "sam", "silo"],
        "alliance_summary": "Standard: Manuell — jederzeit live im Spiel umschaltbar!",
    },
}

OPENFRONT_ALLIANCE_MODES = [
    ("ai", "KI-Wertung"),
    ("manual", "Manuell (Du klickst)"),
    ("accept", "Alle Annehmen"),
    ("ignore", "Alle Ignorieren"),
    ("reject", "Alle Ablehnen"),
]


def generate_openfront_js(cfg: dict, bridge_port: int = ROBLOX_BRIDGE_PORT, as_userscript: bool = True) -> str:
    """
    Erzeugt die komplette OpenFront.io 'Full Self Front' Autopilot-Engine (JavaScript):
    - 6 Profile: Grossmacht | Militaer | Millionaer | Drehkreuz | Ausgeglichen | Du entscheidest
    - Bei 'Du entscheidest' (und jederzeit live!) per HUD-Buttons oder Alt+1..6 mitten im Spiel umentscheiden
    - 2-Wege Live-Sync mit dem Pix Client Launcher (Steam CDP + Browser Extension / Userscript)
    """
    init_json = json.dumps({
        "enabled": bool(cfg.get("enabled", True)),
        "strategy": str(cfg.get("strategy", "ausgeglichen")),
        "alliance_mode": str(cfg.get("alliance_mode", "ai")),
        "auto_control": bool(cfg.get("auto_control", True)),
        "auto_alliance_decide": bool(cfg.get("auto_alliance_decide", True)),
        "auto_alliance_send": bool(cfg.get("auto_alliance_send", True)),
        "max_allies": int(cfg.get("max_allies", 3)),
        "auto_build": bool(cfg.get("auto_build", True)),
        "build_city": bool(cfg.get("build_city", True)),
        "build_port": bool(cfg.get("build_port", True)),
        "build_factory": bool(cfg.get("build_factory", True)),
        "build_defense": bool(cfg.get("build_defense", True)),
        "build_sam": bool(cfg.get("build_sam", True)),
        "build_silo": bool(cfg.get("build_silo", True)),
        "troop_ratio": int(cfg.get("troop_ratio", 52)),
        "attack_ratio": int(cfg.get("attack_ratio", 26)),
        "cfg_rev": int(cfg.get("cfg_rev", 1)),
    }, ensure_ascii=False)

    header = ""
    if as_userscript:
        header = f"""// ==UserScript==
// @name         Pix Client - OpenFront Full Self Front
// @namespace    https://printo-shop.com/collections/pix-hacks
// @version      1.1.0
// @description  OpenFront Full Self Front (6 Profile: Grossmacht, Militaer, Millionaer, Drehkreuz, Ausgeglichen, Du entscheidest — live im Spiel umentscheidbar!)
// @match        https://openfront.io/*
// @match        https://*.openfront.io/*
// @grant        GM_xmlhttpRequest
// @connect      127.0.0.1
// @run-at       document-idle
// ==/UserScript==

"""

    body = f"""(function() {{
  "use strict";
  if (window.__PIX_FULL_SELF_FRONT_LOADED__) {{
    if (window.__PIX_FSF_HUD_TOGGLE__) window.__PIX_FSF_HUD_TOGGLE__(true);
    return;
  }}
  window.__PIX_FULL_SELF_FRONT_LOADED__ = true;

  const BRIDGE_BASE = "http://127.0.0.1:{int(bridge_port)}";
  const STRAT_ORDER = ["grossmacht", "militaer", "millionaer", "drehkreuz", "ausgeglichen", "du_entscheidest"];
  const ALLY_MODE_ORDER = ["manual", "ai", "accept", "ignore", "reject"];
  const ALLY_MODE_LABELS = {{
    manual: "Manuell",
    ai: "KI-Wertung",
    accept: "Annehmen",
    ignore: "Ignorieren",
    reject: "Ablehnen"
  }};

  const STRATEGIES = {{
    grossmacht: {{
      label: "Grossmacht",
      color: "#ff5c77",
      baseWinChance: 68,
      troopRatio: 75,
      attackRatio: 32,
      maxAllies: 2,
      defaultAllyMode: "ai",
      allyBias: -18,
      acceptAt: 22,
      rejectAt: -10,
      expandMs: 1350,
      buildMs: 6500,
      sendAllyMs: 26000,
      buildOrder: ["defense", "city", "silo", "sam", "port", "factory"]
    }},
    militaer: {{
      label: "Militaer",
      color: "#ff3b3b",
      baseWinChance: 58,
      troopRatio: 88,
      attackRatio: 38,
      maxAllies: 1,
      defaultAllyMode: "ai",
      allyBias: -30,
      acceptAt: 28,
      rejectAt: -4,
      expandMs: 950,
      buildMs: 5600,
      sendAllyMs: 34000,
      buildOrder: ["defense", "silo", "sam", "city", "port", "factory"]
    }},
    millionaer: {{
      label: "Millionaer",
      color: "#ffbe3b",
      baseWinChance: 64,
      troopRatio: 35,
      attackRatio: 20,
      maxAllies: 5,
      defaultAllyMode: "ai",
      allyBias: 28,
      acceptAt: 10,
      rejectAt: -28,
      expandMs: 2600,
      buildMs: 5200,
      sendAllyMs: 14000,
      buildOrder: ["port", "factory", "city", "sam", "defense", "silo"]
    }},
    drehkreuz: {{
      label: "Drehkreuz",
      color: "#22d3ee",
      baseWinChance: 62,
      troopRatio: 45,
      attackRatio: 24,
      maxAllies: 5,
      defaultAllyMode: "ai",
      allyBias: 32,
      acceptAt: 8,
      rejectAt: -22,
      expandMs: 2100,
      buildMs: 5400,
      sendAllyMs: 11500,
      buildOrder: ["port", "factory", "city", "defense", "sam", "silo"]
    }},
    ausgeglichen: {{
      label: "Ausgeglichen",
      color: "#38e58d",
      baseWinChance: 74,
      troopRatio: 52,
      attackRatio: 26,
      maxAllies: 3,
      defaultAllyMode: "ai",
      allyBias: 6,
      acceptAt: 16,
      rejectAt: -14,
      expandMs: 1800,
      buildMs: 6000,
      sendAllyMs: 19000,
      buildOrder: ["city", "port", "defense", "factory", "sam", "silo"]
    }},
    du_entscheidest: {{
      label: "Du entscheidest",
      color: "#c084fc",
      baseWinChance: 80,
      troopRatio: 55,
      attackRatio: 25,
      maxAllies: 3,
      defaultAllyMode: "manual",
      allyBias: 4,
      acceptAt: 16,
      rejectAt: -14,
      expandMs: 1900,
      buildMs: 6200,
      sendAllyMs: 22000,
      buildOrder: ["city", "defense", "port", "factory", "sam", "silo"]
    }}
  }};

  const BUILD_META = {{
    city:    {{ name: "Stadt",        minGold: 125000, keys: ["city", "stadt"] }},
    port:    {{ name: "Hafen",        minGold: 125000, keys: ["port", "hafen", "harbor"] }},
    factory: {{ name: "Fabrik",       minGold: 150000, keys: ["factory", "fabrik", "train"] }},
    defense: {{ name: "Verteidigung", minGold: 50000,  keys: ["defense", "post", "verteidigung", "bunker"] }},
    sam:     {{ name: "Flugabwehr",   minGold: 1500000, keys: ["sam", "anti-air", "flugabwehr", "launcher"] }},
    silo:    {{ name: "Raketensilo",  minGold: 1000000, keys: ["silo", "missile", "rakete", "nuke"] }}
  }};

  let cfg = Object.assign({{}}, {init_json});
  let lastSeenLauncherRev = Number(cfg.cfg_rev || 0);
  let pendingOverride = null;

  let stats = {{
    bridgeConnected: false,
    alliesAccepted: 0,
    alliesIgnored: 0,
    alliesRejected: 0,
    alliesSent: 0,
    buildingsBuilt: 0,
    expansions: 0,
    goldText: "—",
    goldNum: 0,
    troopsText: "—",
    lastAction: "Full Self Front bereit (F9 = Pause | Alt+1..6 = Profil)"
  }};

  const handledAlliances = new WeakSet();
  const sentAllyNames = new Set();
  let homeAnchor = null;
  let homeRgb = null;
  let ownPoints = [];
  let coastPoints = [];
  let enemyBorderPoints = [];
  let anchorStatus = "Warte auf 1. Klick";
  let lastGridScanAt = 0;
  let dragTracking = false;
  let dragLastX = 0;
  let dragLastY = 0;

  // Widerstands- & Gegner-Gedaechtnis (Fix #1: erkennt starke vs. schwache Gegner!)
  const enemyResistance = new Map(); // colorKey -> {{ fails, cooldownUntil, weakUntil }}
  let lastExpandAt = 0;
  let lastBuildAt = 0;
  let lastSendAllyAt = 0;
  let lastSliderAt = 0;
  let buildCursor = 0;
  let hudEl = null;

  function markInGameOverride(patch, msg) {{
    Object.assign(cfg, patch);
    pendingOverride = Object.assign(pendingOverride || {{}}, patch);
    if (msg) reportEvent(msg);
    else updateHud();
  }}

  function bridgeRequest(method, path, payload) {{
    return new Promise((resolve) => {{
      const url = BRIDGE_BASE + path;
      try {{
        if (typeof chrome !== "undefined" && chrome.runtime && chrome.runtime.sendMessage) {{
          chrome.runtime.sendMessage(
            {{ type: "PIX_OF_BRIDGE", method, url, payload }},
            (resp) => {{
              if (chrome.runtime.lastError || !resp || !resp.ok) resolve(null);
              else resolve(resp.data || null);
            }}
          );
          return;
        }}
      }} catch (_e) {{}}

      try {{
        if (typeof GM_xmlhttpRequest === "function") {{
          GM_xmlhttpRequest({{
            method, url,
            headers: {{ "Content-Type": "application/json" }},
            data: payload ? JSON.stringify(payload) : undefined,
            timeout: 2200,
            onload: (res) => {{ try {{ resolve(JSON.parse(res.responseText)); }} catch (_e) {{ resolve(null); }} }},
            onerror: () => resolve(null),
            ontimeout: () => resolve(null)
          }});
          return;
        }}
      }} catch (_e) {{}}

      fetch(url, {{
        method,
        headers: payload ? {{ "Content-Type": "application/json" }} : undefined,
        body: payload ? JSON.stringify(payload) : undefined
      }})
        .then((r) => r.ok ? r.json() : null)
        .then((d) => resolve(d))
        .catch(() => resolve(null));
    }});
  }}

  function computeLiveWinChance(strat) {{
    const base = (strat && strat.baseWinChance) ? strat.baseWinChance : 65;
    let score = base * 0.70;
    if (stats.goldNum >= 2000000) score += 14;
    else if (stats.goldNum >= 500000) score += 9;
    else if (stats.goldNum >= 125000) score += 4;
    score += Math.min(16, stats.buildingsBuilt * 2.2);
    score += Math.min(10, stats.expansions * 0.7);
    if (ownPoints.length >= 25) score += 6;
    else if (ownPoints.length >= 10) score += 3;
    const maxA = Math.max(1, cfg.max_allies || (strat ? strat.maxAllies : 3));
    const effectiveAllies = Math.min(stats.alliesAccepted, maxA);
    score += Math.min(10, effectiveAllies * 3.5);
    if (stats.alliesAccepted > maxA + 2) score -= 4;
    if (!cfg.enabled) score -= 5;
    return Math.max(10, Math.min(96, Math.round(score)));
  }}

  function buildStatePayload(eventMsg, consumeOverride) {{
    const strat = STRATEGIES[cfg.strategy] || STRATEGIES.ausgeglichen;
    const out = {{
      in_match: !!findGameCanvas(),
      url: location.href,
      gold: stats.goldText,
      troops: stats.troopsText,
      strategy: cfg.strategy,
      enabled: cfg.enabled,
      allies_accepted: stats.alliesAccepted,
      allies_ignored: stats.alliesIgnored,
      allies_rejected: stats.alliesRejected,
      allies_sent: stats.alliesSent,
      buildings_built: stats.buildingsBuilt,
      expansions: stats.expansions,
      win_chance: computeLiveWinChance(strat),
      last_action: stats.lastAction,
      event: eventMsg || ""
    }};
    if (pendingOverride) {{
      out.cfg_override = pendingOverride;
      if (consumeOverride) pendingOverride = null;
    }}
    return out;
  }}

  function reportEvent(msg) {{
    stats.lastAction = msg;
    updateHud();
    if (!window.__PIX_FSF_STEAM_MODE__) {{
      bridgeRequest("POST", "/api/openfront/state", buildStatePayload(msg, true));
    }}
  }}

  function queryAllDeep(selector, root) {{
    const out = [];
    const seen = new Set();
    function walk(node) {{
      if (!node || seen.has(node)) return;
      seen.add(node);
      try {{
        if (node.querySelectorAll) {{
          const found = node.querySelectorAll(selector);
          for (let i = 0; i < found.length; i++) out.push(found[i]);
        }}
        const all = node.querySelectorAll ? node.querySelectorAll("*") : [];
        for (let i = 0; i < all.length; i++) {{
          if (all[i].shadowRoot) walk(all[i].shadowRoot);
        }}
      }} catch (_e) {{}}
    }}
    walk(root || document);
    return out;
  }}

  function isVisible(el) {{
    if (!el || !el.getBoundingClientRect) return false;
    const r = el.getBoundingClientRect();
    return r.width > 4 && r.height > 4 && r.bottom >= 0 && r.right >= 0;
  }}

  function parseHumanNumber(txt) {{
    if (!txt) return 0;
    const m = String(txt).replace(/,/g, ".").match(/(\d+(?:\.\d+)?)\s*([kKmMbB])?/);
    if (!m) return 0;
    let v = parseFloat(m[1]);
    const suf = (m[2] || "").toLowerCase();
    if (suf === "k") v *= 1e3;
    else if (suf === "m") v *= 1e6;
    else if (suf === "b") v *= 1e9;
    return Math.round(v);
  }}

  function findGameCanvas() {{
    const canvases = queryAllDeep("canvas");
    let best = null;
    let bestArea = 0;
    for (const cv of canvases) {{
      const r = cv.getBoundingClientRect();
      const area = r.width * r.height;
      if (area > bestArea && r.width > 300 && r.height > 200) {{
        bestArea = area;
        best = cv;
      }}
    }}
    return best;
  }}

  // -------------------------------------------------------------------
  // FIX #2: AUTO-TRACKING ANKER BEIM KLICKEN, ZIEHEN (PAN) & ZOOMEN (WHEEL)
  // -------------------------------------------------------------------
  document.addEventListener("pointerdown", (e) => {{
    if (hudEl && hudEl.contains(e.target)) return;
    const cv = findGameCanvas();
    if (!cv) return;
    const r = cv.getBoundingClientRect();
    if (e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom) {{
      dragTracking = true;
      dragLastX = e.clientX;
      dragLastY = e.clientY;
      if (!homeAnchor || !homeRgb) {{
        const rgb = sampleCanvasRgb(cv, e.clientX, e.clientY);
        if (rgb && !isWaterRgb(rgb)) {{
          homeAnchor = {{ x: e.clientX, y: e.clientY }};
          homeRgb = rgb;
          anchorStatus = "Auto-Track ✔";
          lastGridScanAt = 0;
          updateHud();
        }}
      }}
    }}
  }}, true);

  document.addEventListener("pointermove", (e) => {{
    if (!dragTracking || !homeAnchor) return;
    if (e.buttons === 0) {{
      dragTracking = false;
      return;
    }}
    const dx = e.clientX - dragLastX;
    const dy = e.clientY - dragLastY;
    if (Math.abs(dx) + Math.abs(dy) >= 2) {{
      dragLastX = e.clientX;
      dragLastY = e.clientY;
      homeAnchor.x += dx;
      homeAnchor.y += dy;
      for (let i = 0; i < ownPoints.length; i++) {{
        ownPoints[i].x += dx;
        ownPoints[i].y += dy;
      }}
      for (let i = 0; i < coastPoints.length; i++) {{
        coastPoints[i].x += dx;
        coastPoints[i].y += dy;
      }}
      lastGridScanAt = 0;
    }}
  }}, true);

  window.addEventListener("pointerup", () => {{ dragTracking = false; }}, true);

  document.addEventListener("wheel", (e) => {{
    if (!homeAnchor) return;
    if (hudEl && hudEl.contains(e.target)) return;
    const cv = findGameCanvas();
    if (!cv) return;
    const r = cv.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) return;
    const scale = e.deltaY < 0 ? 1.12 : 0.89;
    homeAnchor.x = e.clientX + (homeAnchor.x - e.clientX) * scale;
    homeAnchor.y = e.clientY + (homeAnchor.y - e.clientY) * scale;
    lastGridScanAt = 0;
  }}, {{ passive: true, capture: true }});

  // -------------------------------------------------------------------
  // SCHNELLER CANVAS FRAME-READER + FARB- & TERRAIN-KLASSIFIKATION
  // -------------------------------------------------------------------
  function captureFrameReader(cv) {{
    try {{
      const ctx = cv.getContext("2d", {{ willReadFrequently: true }});
      if (!ctx || cv.width <= 0 || cv.height <= 0) return null;
      const r = cv.getBoundingClientRect();
      const img = ctx.getImageData(0, 0, cv.width, cv.height);
      const data = img.data;
      const cw = cv.width;
      const ch = cv.height;
      const rw = Math.max(1, r.width);
      const rh = Math.max(1, r.height);
      return {{
        rect: r,
        get(clientX, clientY) {{
          const px = Math.floor(((clientX - r.left) / rw) * cw);
          const py = Math.floor(((clientY - r.top) / rh) * ch);
          if (px < 0 || py < 0 || px >= cw || py >= ch) return null;
          const idx = (py * cw + px) * 4;
          return [data[idx], data[idx + 1], data[idx + 2]];
        }}
      }};
    }} catch (_e) {{
      return null;
    }}
  }}

  function sampleCanvasRgb(cv, clientX, clientY, frame) {{
    if (frame) return frame.get(clientX, clientY);
    try {{
      const ctx = cv.getContext("2d", {{ willReadFrequently: true }});
      if (!ctx) return null;
      const r = cv.getBoundingClientRect();
      const px = Math.floor(((clientX - r.left) / Math.max(1, r.width)) * cv.width);
      const py = Math.floor(((clientY - r.top) / Math.max(1, r.height)) * cv.height);
      if (px < 0 || py < 0 || px >= cv.width || py >= cv.height) return null;
      const d = ctx.getImageData(px, py, 1, 1).data;
      return [d[0], d[1], d[2]];
    }} catch (_e) {{
      return null;
    }}
  }}

  function colorDist(a, b) {{
    if (!a || !b) return 999;
    return Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]);
  }}

  function colorBucketKey(rgb) {{
    if (!rgb) return "";
    return Math.round(rgb[0] / 24) + "," + Math.round(rgb[1] / 24) + "," + Math.round(rgb[2] / 24);
  }}

  function isWaterRgb(rgb) {{
    if (!rgb) return false;
    const r = rgb[0], g = rgb[1], b = rgb[2];
    // Typisches OpenFront Ozean-, Kuesten- und Fluss-Blau (Blau deutlich ueber Rot & Gruen)
    if (b >= 78 && (b - r) >= 18 && (b - g) >= 4 && r <= 175) return true;
    // Tiefsee / dunkles Blau-Cyan
    if (b >= 60 && r <= 85 && g <= 145 && (b - r) >= 14 && b >= g) return true;
    return false;
  }}

  function isOwnRgb(rgb) {{
    if (!rgb || !homeRgb) return false;
    const d = colorDist(rgb, homeRgb);
    if (d <= 40) return true;
    // Dunklerer eigener Grenzrand (gleiches Farbverhaeltnis, nur abgedunkelt)
    const hr = Math.max(1, homeRgb[0]), hg = Math.max(1, homeRgb[1]), hb = Math.max(1, homeRgb[2]);
    const ratioR = rgb[0] / hr, ratioG = rgb[1] / hg, ratioB = rgb[2] / hb;
    const avg = (ratioR + ratioG + ratioB) / 3;
    if (avg >= 0.45 && avg <= 0.92) {{
      const spread = Math.max(ratioR, ratioG, ratioB) - Math.min(ratioR, ratioG, ratioB);
      if (spread < 0.16 && !isWaterRgb(rgb)) return true;
    }}
    return false;
  }}

  function isNeutralTerrainRgb(rgb, cv, tx, ty, frame) {{
    if (!rgb || isWaterRgb(rgb) || isOwnRgb(rgb)) return false;
    const r = rgb[0], g = rgb[1], b = rgb[2];
    const maxC = Math.max(r, g, b);
    const minC = Math.min(r, g, b);
    const chroma = maxC - minC;

    // 1. Schnee / Berge / graues Gestein / neutraler Boden (geringe Farbsaettigung)
    if (chroma <= 32) return true;

    // 2. Natuerliches Gelaende (Grasland, Wald, Wueste/Sand) hat weiche Erd-/Gruentoene + leichte Textur-Varianz
    const earthyGreen = (g >= r && g >= b && chroma <= 62 && r >= 85 && g >= 115 && b >= 65);
    const desertSand = (r >= g && g >= b && chroma <= 65 && r >= 155 && g >= 135 && b >= 95);
    if (earthyGreen || desertSand) {{
      const n1 = sampleCanvasRgb(cv, tx + 5, ty, frame);
      const n2 = sampleCanvasRgb(cv, tx, ty + 5, frame);
      const localVar = ((n1 ? colorDist(rgb, n1) : 0) + (n2 ? colorDist(rgb, n2) : 0)) * 0.5;
      if (localVar >= 8 || chroma <= 48) return true;
    }}
    return false;
  }}

  function estimateTargetClusterSpan(cv, tx, ty, targetRgb, frame) {{
    // Misst in 6 Richtungen wie gross das gegnerische Gebiet ist (0 = winzig/schwach, 100 = riesige Grossmacht)
    let totalSteps = 0;
    const dirs = 6;
    const maxSteps = 7;
    const stepPx = 18;
    for (let d = 0; d < dirs; d++) {{
      const ang = (d / dirs) * Math.PI * 2;
      for (let s = 1; s <= maxSteps; s++) {{
        const px = tx + Math.cos(ang) * (s * stepPx);
        const py = ty + Math.sin(ang) * (s * stepPx);
        const c = sampleCanvasRgb(cv, px, py, frame);
        if (!c || colorDist(c, targetRgb) > 36) break;
        totalSteps++;
      }}
    }}
    return Math.round((totalSteps / (dirs * maxSteps)) * 100);
  }}

  // FIX #2 + #3: Scannt das gesamte sichtbare Gebiet -> findet Anker automatisch neu + kartiert Kuesten & Feindgrenzen!
  function ensureTerritoryMap(cv, frame, forceScan) {{
    if (!homeRgb) return false;
    const now = Date.now();
    const r = cv.getBoundingClientRect();

    let anchorStillValid = false;
    if (homeAnchor && homeAnchor.x >= r.left + 8 && homeAnchor.x <= r.right - 8 && homeAnchor.y >= r.top + 8 && homeAnchor.y <= r.bottom - 8) {{
      const c = sampleCanvasRgb(cv, homeAnchor.x, homeAnchor.y, frame);
      if (isOwnRgb(c)) anchorStillValid = true;
    }}

    if (anchorStillValid && !forceScan && ownPoints.length > 0 && (now - lastGridScanAt) < 2400) {{
      anchorStatus = "Auto-Track ✔";
      return true;
    }}

    lastGridScanAt = now;
    const foundOwn = [];
    const foundCoast = [];
    const foundEnemyBorders = [];

    const cols = 22;
    const rows = 14;
    const padX = Math.max(24, r.width * 0.04);
    const padY = Math.max(24, r.height * 0.05);
    const stepX = (r.width - padX * 2) / Math.max(1, cols - 1);
    const stepY = (r.height - padY * 2) / Math.max(1, rows - 1);

    for (let gy = 0; gy < rows; gy++) {{
      const y = r.top + padY + gy * stepY;
      for (let gx = 0; gx < cols; gx++) {{
        const x = r.left + padX + gx * stepX;
        const rgb = sampleCanvasRgb(cv, x, y, frame);
        if (!isOwnRgb(rgb)) continue;
        foundOwn.push({{ x, y }});
      }}
    }}

    if (foundOwn.length === 0) {{
      anchorStatus = "Nicht im Blickfeld";
      return anchorStillValid;
    }}

    // Schwerpunkt (Centroid) des eigenen Landes berechnen -> waehlt den naechsten echten eigenen Punkt!
    let sx = 0, sy = 0;
    for (const p of foundOwn) {{ sx += p.x; sy += p.y; }}
    const cx = sx / foundOwn.length;
    const cy = sy / foundOwn.length;

    let bestAnchor = foundOwn[0];
    let bestD = Infinity;
    for (const p of foundOwn) {{
      const d = Math.hypot(p.x - cx, p.y - cy);
      if (d < bestD) {{ bestD = d; bestAnchor = p; }}
    }}

    ownPoints = foundOwn;
    homeAnchor = {{ x: bestAnchor.x, y: bestAnchor.y }};
    anchorStatus = "Auto-Track ✔ (" + foundOwn.length + ")";

    // Kuesten- & Feindgrenz-Punkte fuer Hafenbau & Verteidigungsposten direkt mitkartieren!
    const probeOrigins = foundOwn.length <= 16 ? foundOwn : foundOwn.filter((_p, i) => i % Math.ceil(foundOwn.length / 16) === 0);
    for (const pt of probeOrigins) {{
      for (let ray = 0; ray < 8; ray++) {{
        const ang = (ray / 8) * Math.PI * 2;
        let lastOwnX = pt.x, lastOwnY = pt.y;
        for (let dist = 10; dist <= 90; dist += 10) {{
          const tx = pt.x + Math.cos(ang) * dist;
          const ty = pt.y + Math.sin(ang) * dist;
          if (tx < r.left + 12 || tx > r.right - 12 || ty < r.top + 12 || ty > r.bottom - 12) break;
          const c = sampleCanvasRgb(cv, tx, ty, frame);
          if (!c) break;
          if (isOwnRgb(c)) {{
            lastOwnX = tx;
            lastOwnY = ty;
            continue;
          }}
          if (isWaterRgb(c)) {{
            // Kuestenpunkt gefunden: sicher 5px landeinwaerts auf eigenem Kuestenpixel!
            const coastX = lastOwnX - Math.cos(ang) * 4;
            const coastY = lastOwnY - Math.sin(ang) * 4;
            if (isOwnRgb(sampleCanvasRgb(cv, coastX, coastY, frame))) {{
              foundCoast.push({{ x: coastX, y: coastY }});
            }} else {{
              foundCoast.push({{ x: lastOwnX, y: lastOwnY }});
            }}
          }} else if (!isNeutralTerrainRgb(c, cv, tx, ty, frame)) {{
            const defX = lastOwnX - Math.cos(ang) * 6;
            const defY = lastOwnY - Math.sin(ang) * 6;
            foundEnemyBorders.push({{ x: isOwnRgb(sampleCanvasRgb(cv, defX, defY, frame)) ? defX : lastOwnX, y: isOwnRgb(sampleCanvasRgb(cv, defX, defY, frame)) ? defY : lastOwnY }});
          }}
          break;
        }}
      }}
    }}

    coastPoints = foundCoast;
    enemyBorderPoints = foundEnemyBorders;
    return true;
  }}

  function dispatchCanvasClick(cv, clientX, clientY, button) {{
    const opts = {{
      bubbles: true,
      cancelable: true,
      composed: true,
      clientX: Math.round(clientX),
      clientY: Math.round(clientY),
      button: button || 0,
      buttons: button === 2 ? 2 : 1
    }};
    if (button === 2) {{
      cv.dispatchEvent(new MouseEvent("contextmenu", opts));
    }} else {{
      cv.dispatchEvent(new PointerEvent("pointerdown", opts));
      cv.dispatchEvent(new MouseEvent("mousedown", opts));
      cv.dispatchEvent(new PointerEvent("pointerup", Object.assign({{}}, opts, {{ buttons: 0 }})));
      cv.dispatchEvent(new MouseEvent("mouseup", Object.assign({{}}, opts, {{ buttons: 0 }})));
      cv.dispatchEvent(new MouseEvent("click", Object.assign({{}}, opts, {{ buttons: 0 }})));
    }}
  }}

  function readHudResources() {{
    const els = queryAllDeep("span, div, p");
    for (const el of els) {{
      if (hudEl && hudEl.contains(el)) continue;
      if (el.children && el.children.length > 2) continue;
      const txt = (el.textContent || "").trim();
      if (!txt || txt.length > 28) continue;
      const low = txt.toLowerCase();
      if (low.includes("gold") || txt.includes("🪙") || txt.includes("$")) {{
        const val = parseHumanNumber(txt);
        if (val > 0) {{
          stats.goldNum = val;
          stats.goldText = txt;
        }}
      }} else if (low.includes("troop") || low.includes("truppen") || txt.includes("⚔")) {{
        if (/\d/.test(txt)) stats.troopsText = txt;
      }}
    }}
  }}

  function syncSlidersToStrategy(strat) {{
    const now = Date.now();
    if (now - lastSliderAt < 3200) return;
    lastSliderAt = now;
    const targetTroop = cfg.troop_ratio || strat.troopRatio;
    const targetAtk = cfg.attack_ratio || strat.attackRatio;
    const ranges = queryAllDeep('input[type="range"]');
    for (const inp of ranges) {{
      if (hudEl && hudEl.contains(inp)) continue;
      if (!isVisible(inp)) continue;
      const hint = (
        (inp.id || "") + " " + (inp.name || "") + " " +
        (inp.getAttribute("aria-label") || "") + " " +
        ((inp.parentElement && inp.parentElement.textContent) || "")
      ).toLowerCase();
      let desired = null;
      if (hint.includes("worker") || hint.includes("arbeiter")) desired = 100 - targetTroop;
      else if (hint.includes("troop") || hint.includes("truppen")) desired = targetTroop;
      else if (hint.includes("attack") || hint.includes("angriff")) desired = targetAtk;
      if (desired !== null) {{
        const min = parseFloat(inp.min || "0");
        const max = parseFloat(inp.max || "100");
        const scaled = min + ((max - min) * (desired / 100));
        if (Math.abs(parseFloat(inp.value) - scaled) > (max - min) * 0.05) {{
          inp.value = String(Math.round(scaled));
          inp.dispatchEvent(new Event("input", {{ bubbles: true, composed: true }}));
          inp.dispatchEvent(new Event("change", {{ bubbles: true, composed: true }}));
        }}
      }}
    }}
  }}

  function evaluateAllianceDecision(contextText, strat) {{
    const mode = cfg.alliance_mode || strat.defaultAllyMode || "ai";
    if (mode === "manual") return "manual";
    if (mode === "accept") return "accept";
    if (mode === "ignore") return "ignore";
    if (mode === "reject") return "reject";

    const maxA = Math.max(1, cfg.max_allies || strat.maxAllies);
    let score = strat.allyBias;
    if (stats.alliesAccepted >= maxA) score -= 36;
    else if (stats.alliesAccepted === 0) score += 12;

    const low = (contextText || "").toLowerCase();
    if (low.includes("bot ") || low.includes("[bot]")) {{
      score -= (cfg.strategy === "grossmacht" || cfg.strategy === "militaer" ? 24 : 8);
    }}
    score += (Math.random() * 20) - 10;

    if (score >= strat.acceptAt) return "accept";
    if (score <= strat.rejectAt) return "reject";
    return "ignore";
  }}

  function processIncomingAlliances(strat) {{
    if (!cfg.auto_alliance_decide) return;
    const mode = cfg.alliance_mode || strat.defaultAllyMode || "ai";
    if (mode === "manual") return;

    const buttons = queryAllDeep("button");
    for (const btn of buttons) {{
      if (hudEl && hudEl.contains(btn)) continue;
      if (!isVisible(btn) || handledAlliances.has(btn)) continue;
      const txt = (btn.textContent || btn.getAttribute("aria-label") || btn.title || "").trim().toLowerCase();
      if (!(txt === "accept" || txt === "annehmen" || txt.includes("accept alliance") || txt === "✓")) continue;
      const container = btn.closest("div, li, section, article") || btn.parentElement;
      if (!container || handledAlliances.has(container)) continue;
      const cText = (container.textContent || "").toLowerCase();
      if (!(cText.includes("allian") || cText.includes("ally") || cText.includes("accept") || cText.includes("reject"))) continue;

      const siblings = Array.from(container.querySelectorAll("button"));
      const rejectBtn = siblings.find((b) => {{
        if (b === btn) return false;
        const bt = (b.textContent || b.getAttribute("aria-label") || b.title || "").trim().toLowerCase();
        return bt === "reject" || bt === "decline" || bt === "ablehnen" || bt === "✕" || bt === "x";
      }});

      handledAlliances.add(container);
      handledAlliances.add(btn);
      if (rejectBtn) handledAlliances.add(rejectBtn);

      const decision = evaluateAllianceDecision(cText, strat);
      if (decision === "accept") {{
        btn.click();
        stats.alliesAccepted++;
        reportEvent("Allianz ANGENOMMEN (" + strat.label + ")");
      }} else if (decision === "reject" && rejectBtn) {{
        rejectBtn.click();
        stats.alliesRejected++;
        reportEvent("Allianz ABGELEHNT (" + strat.label + ")");
      }} else if (decision === "ignore") {{
        stats.alliesIgnored++;
        reportEvent("Allianz IGNORIERT (" + strat.label + ")");
      }}
      return;
    }}
  }}

  function trySendOwnAlliance(strat) {{
    if (!cfg.auto_alliance_send) return;
    if ((cfg.alliance_mode || strat.defaultAllyMode) === "manual") return;
    const now = Date.now();
    const maxA = Math.max(1, cfg.max_allies || strat.maxAllies);
    if (stats.alliesAccepted + stats.alliesSent >= maxA + 2) return;
    if (now - lastSendAllyAt < strat.sendAllyMs) return;

    const buttons = queryAllDeep("button");
    for (const btn of buttons) {{
      if (hudEl && hudEl.contains(btn)) continue;
      if (!isVisible(btn) || btn.disabled) continue;
      const label = (btn.textContent || btn.getAttribute("aria-label") || btn.title || "").trim().toLowerCase();
      if (
        (label.includes("send alliance") || label.includes("allianz senden") || label === "ally" || label === "alliance")
        && !label.includes("break") && !label.includes("cancel") && !label.includes("reject")
      ) {{
        const key = (btn.parentElement && btn.parentElement.textContent || label).slice(0, 40);
        if (sentAllyNames.has(key)) continue;
        sentAllyNames.add(key);
        btn.click();
        lastSendAllyAt = now;
        stats.alliesSent++;
        reportEvent("Eigene Allianz-Anfrage GESENDET (" + strat.label + ")");
        return;
      }}
    }}
  }}

  // -------------------------------------------------------------------
  // FIX #3: SMARTE GEBAEUDE-PLATZIERUNG (KUESTE FUER HAFEN, GRENZE FUER VERTEIDIGUNG, KERNLAND FUER STADT/FABRIK)
  // -------------------------------------------------------------------
  function findSmartBuildSpot(bKey, cv, frame) {{
    if (bKey === "port") {{
      if (coastPoints.length > 0) {{
        const pt = coastPoints[Math.floor(Math.random() * coastPoints.length)];
        return {{ x: pt.x, y: pt.y, zone: "Kueste" }};
      }}
      // Keine Kueste sichtbar -> Hafen NICHT sinnlos im Inland versuchen!
      return null;
    }}

    if (bKey === "defense" && enemyBorderPoints.length > 0) {{
      const pt = enemyBorderPoints[Math.floor(Math.random() * enemyBorderPoints.length)];
      return {{ x: pt.x, y: pt.y, zone: "Grenze" }};
    }}

    // Kernland-Punkt fuer Stadt, Fabrik, SAM & Silo (sicher von eigenem Gebiet umgeben!)
    if (ownPoints.length > 0) {{
      const shuffled = ownPoints.slice().sort(() => Math.random() - 0.5);
      for (let i = 0; i < Math.min(12, shuffled.length); i++) {{
        const p = shuffled[i];
        const ok1 = isOwnRgb(sampleCanvasRgb(cv, p.x + 12, p.y, frame));
        const ok2 = isOwnRgb(sampleCanvasRgb(cv, p.x - 12, p.y, frame));
        const ok3 = isOwnRgb(sampleCanvasRgb(cv, p.x, p.y + 12, frame));
        const ok4 = isOwnRgb(sampleCanvasRgb(cv, p.x, p.y - 12, frame));
        if (ok1 && ok2 && ok3 && ok4) {{
          return {{ x: p.x, y: p.y, zone: "Kernland" }};
        }}
      }}
      const fb = ownPoints[Math.floor(Math.random() * ownPoints.length)];
      return {{ x: fb.x, y: fb.y, zone: "Gebiet" }};
    }}

    if (homeAnchor && isOwnRgb(sampleCanvasRgb(cv, homeAnchor.x, homeAnchor.y, frame))) {{
      return {{ x: homeAnchor.x, y: homeAnchor.y, zone: "Anker" }};
    }}
    return null;
  }}

  function pickNextBuildingAndSpot(strat, cv, frame) {{
    const order = strat.buildOrder || ["city", "port", "defense", "factory", "sam", "silo"];
    const enabledMap = {{
      city: cfg.build_city,
      port: cfg.build_port,
      factory: cfg.build_factory,
      defense: cfg.build_defense,
      sam: cfg.build_sam,
      silo: cfg.build_silo
    }};
    for (let i = 0; i < order.length; i++) {{
      const key = order[(buildCursor + i) % order.length];
      if (!enabledMap[key]) continue;
      const meta = BUILD_META[key];
      if (stats.goldNum > 0 && stats.goldNum < meta.minGold) continue;
      const spot = findSmartBuildSpot(key, cv, frame);
      if (!spot) continue; // z.B. Hafen ueberspringen wenn keine Kueste im Gebiet!
      buildCursor = (buildCursor + i + 1) % order.length;
      return {{ key, meta, spot }};
    }}
    return null;
  }}

  function tryAutoBuild(strat, cv, frame) {{
    if (!cfg.auto_build) return;
    const now = Date.now();
    if (now - lastBuildAt < strat.buildMs) return;
    if (!cv || !homeRgb) return;

    const chosen = pickNextBuildingAndSpot(strat, cv, frame);
    if (!chosen) return;

    lastBuildAt = now;
    dispatchCanvasClick(cv, chosen.spot.x, chosen.spot.y, 2);
    setTimeout(() => {{
      const btns = queryAllDeep("button");
      for (const b of btns) {{
        if (hudEl && hudEl.contains(b)) continue;
        if (!isVisible(b) || b.disabled) continue;
        const t = (b.textContent || b.getAttribute("aria-label") || b.title || "").toLowerCase();
        if (chosen.meta.keys.some((k) => t.includes(k))) {{
          b.click();
          stats.buildingsBuilt++;
          reportEvent("Gebaut: " + chosen.meta.name + " (" + chosen.spot.zone + ")");
          return;
        }}
      }}
    }}, 170);
  }}

  // -------------------------------------------------------------------
  // FIX #1: SMARTE ZIELBEWERTUNG (NEUTRAL > SCHWACHER GEGNER > MITTEL; KEIN MEER; STARKER GEGNER GEMIEDEN!)
  // -------------------------------------------------------------------
  function scheduleAttackOutcomeCheck(cv, tx, ty, bucketKey) {{
    if (!bucketKey) return;
    setTimeout(() => {{
      const afterRgb = sampleCanvasRgb(cv, tx, ty);
      if (!afterRgb) return;
      const now = Date.now();
      const rec = enemyResistance.get(bucketKey) || {{ fails: 0, cooldownUntil: 0, weakUntil: 0 }};
      if (isOwnRgb(afterRgb)) {{
        // Durchbruch! Schwache Front -> weiter pushen!
        rec.fails = 0;
        rec.cooldownUntil = 0;
        rec.weakUntil = now + 18000;
      }} else {{
        // Gegner haelt stand -> Widerstand merken & ggf. ausweichen!
        rec.fails += 1;
        if (rec.fails >= 2) {{
          rec.cooldownUntil = now + 28000;
          rec.fails = 0;
        }}
      }}
      enemyResistance.set(bucketKey, rec);
    }}, 1350);
  }}

  function tickExpansion(strat, cv, frame) {{
    if (!cfg.auto_control) return;
    const now = Date.now();
    if (now - lastExpandAt < strat.expandMs) return;
    if (!cv || !homeRgb || !homeAnchor) return;
    const r = cv.getBoundingClientRect();

    // Starte Strahlen vom Schwerpunkt + bis zu 2 zufaelligen weiteren Punkten deines Reichs (fuer grosse Laender!)
    const origins = [homeAnchor];
    if (ownPoints.length >= 4) {{
      origins.push(ownPoints[Math.floor(Math.random() * ownPoints.length)]);
      origins.push(ownPoints[Math.floor(Math.random() * ownPoints.length)]);
    }}

    let bestCandidate = null;
    const aggressive = (cfg.strategy === "militaer" || cfg.strategy === "grossmacht");
    const peaceful = (cfg.strategy === "millionaer" || cfg.strategy === "drehkreuz");

    for (const orig of origins) {{
      const rays = (orig === homeAnchor) ? 16 : 8;
      const baseAngle = Math.random() * Math.PI * 2;
      for (let ray = 0; ray < rays; ray++) {{
        const ang = baseAngle + (ray / rays) * Math.PI * 2;
        for (let dist = 16; dist <= 240; dist += 14) {{
          const tx = orig.x + Math.cos(ang) * dist;
          const ty = orig.y + Math.sin(ang) * dist;
          if (tx < r.left + 24 || tx > r.right - 24 || ty < r.top + 24 || ty > r.bottom - 24) break;
          const rgb = sampleCanvasRgb(cv, tx, ty, frame);
          if (!rgb) break;
          if (isOwnRgb(rgb)) continue;

          // Wasser strikt ueberspringen (keine sinnlosen Land-Klicks ins Meer!)
          if (isWaterRgb(rgb)) break;

          // 8px tiefer ins Ziel pruefen, um nicht nur auf der schwarzen Grenzlinie zu messen
          const deepX = tx + Math.cos(ang) * 8;
          const deepY = ty + Math.sin(ang) * 8;
          const deepRgb = sampleCanvasRgb(cv, deepX, deepY, frame) || rgb;
          if (isWaterRgb(deepRgb) || isOwnRgb(deepRgb)) break;

          let score = 0;
          let kind = "Gegner";
          let bucket = "";

          if (isNeutralTerrainRgb(deepRgb, cv, deepX, deepY, frame)) {{
            // Neutrales/freies Land -> sicherste und billigste Expansion!
            score = 88 - (dist * 0.08);
            kind = "Freies Land";
          }} else {{
            bucket = colorBucketKey(deepRgb);
            const span = estimateTargetClusterSpan(cv, deepX, deepY, deepRgb, frame);
            const rec = enemyResistance.get(bucket);

            if (span < 35) {{
              score = aggressive ? 76 : (peaceful ? 42 : 60);
              kind = "Schwacher Gegner";
            }} else if (span < 72) {{
              score = aggressive ? 48 : (peaceful ? 8 : 28);
              kind = "Mittlerer Gegner";
            }} else {{
              // Riesige Grossmacht -> meiden! Nur im Militaer-Modus bei hohem Truppenanteil angreifen
              score = (cfg.strategy === "militaer" && (cfg.troop_ratio || 80) >= 80) ? 12 : -55;
              kind = "Starker Gegner";
            }}

            if (rec) {{
              if (rec.weakUntil > now) score += 28;
              if (rec.cooldownUntil > now) score -= 75;
            }}
            score -= (dist * 0.06);
          }}

          // Kleine zufaellige Streuung gegen starre Endlosschleifen
          score += (Math.random() * 8) - 4;
          if (!bestCandidate || score > bestCandidate.score) {{
            bestCandidate = {{ x: deepX, y: deepY, score, kind, bucket }};
          }}
          break;
        }}
      }}
    }}

    // Nur angreifen wenn ein sinnvolles Ziel gefunden wurde (Score > -10 verhindert Selbstmord-Angriffe!)
    if (bestCandidate && bestCandidate.score > -10) {{
      lastExpandAt = now;
      dispatchCanvasClick(cv, bestCandidate.x, bestCandidate.y, 0);
      stats.expansions++;
      stats.lastAction = "Angriff: " + bestCandidate.kind + " (" + strat.label + ")";
      if (bestCandidate.bucket) {{
        scheduleAttackOutcomeCheck(cv, bestCandidate.x, bestCandidate.y, bestCandidate.bucket);
      }}
      updateHud();
    }}
  }}

  function switchStrategyLive(sk) {{
    if (!STRATEGIES[sk]) return;
    const st = STRATEGIES[sk];
    markInGameOverride({{
      strategy: sk,
      troop_ratio: st.troopRatio,
      attack_ratio: st.attackRatio,
      max_allies: st.maxAllies,
      alliance_mode: st.defaultAllyMode
    }}, "Umentschieden -> " + st.label);
  }}

  function buildHud() {{
    if (hudEl) return;
    hudEl = document.createElement("div");
    hudEl.id = "pix-full-self-front-hud";
    hudEl.style.cssText = [
      "position:fixed", "top:14px", "right:14px", "z-index:2147483647",
      "width:310px", "background:rgba(15,8,30,0.94)", "color:#f7f2ff",
      "border:2px solid #22d3ee", "border-radius:12px", "padding:10px 12px",
      "font-family:'Segoe UI',system-ui,sans-serif", "font-size:12px",
      "box-shadow:0 10px 30px rgba(0,0,0,0.68)", "user-select:none"
    ].join(";");

    hudEl.innerHTML = `
      <div id="pix-fsf-drag" style="display:flex;justify-content:space-between;align-items:center;cursor:move;margin-bottom:6px;">
        <strong style="color:#22d3ee;font-size:13px;">⚔ FULL SELF FRONT</strong>
        <span id="pix-fsf-bridge" style="font-size:10px;color:#ffbe3b;">○ Lokal</span>
      </div>
      <div style="display:flex;gap:4px;margin-bottom:6px;">
        <button id="pix-fsf-toggle" style="flex:1;padding:6px;border:none;border-radius:6px;font-weight:700;cursor:pointer;background:#38e58d;color:#05190f;">AKTIV [F9]</button>
        <button id="pix-fsf-cal" style="padding:6px 8px;border:none;border-radius:6px;font-weight:700;cursor:pointer;background:#2a164d;color:#f7f2ff;" title="Eigenes Land neu einmessen">🎯 Anker</button>
      </div>
      <div id="pix-fsf-strats" style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:4px;margin-bottom:6px;">
        <button data-s="grossmacht" style="padding:4px 2px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;">Grossmacht</button>
        <button data-s="militaer" style="padding:4px 2px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;">Militaer</button>
        <button data-s="millionaer" style="padding:4px 2px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;">Millionaer</button>
        <button data-s="drehkreuz" style="padding:4px 2px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;">Drehkreuz</button>
        <button data-s="ausgeglichen" style="padding:4px 2px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;">Ausgegl.</button>
        <button data-s="du_entscheidest" style="padding:4px 2px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;">Du entsche.</button>
      </div>
      <div id="pix-fsf-decide" style="background:#1a0d33;border:1px solid #8b3dff;border-radius:7px;padding:6px;margin-bottom:6px;">
        <div style="font-size:10px;font-weight:700;color:#c084fc;margin-bottom:4px;">LIVE UMENTSCHEIDEN (IM SPIEL):</div>
        <div style="display:flex;gap:4px;margin-bottom:4px;">
          <button id="pix-fsf-allymode" style="flex:1;padding:4px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;background:#2a164d;color:#22d3ee;">Allianz: KI</button>
          <button id="pix-fsf-trp-minus" style="padding:4px 7px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;background:#2a164d;color:#f7f2ff;">-10%</button>
          <button id="pix-fsf-trp-plus" style="padding:4px 7px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;background:#2a164d;color:#f7f2ff;">+10%</button>
        </div>
        <div style="display:flex;gap:4px;">
          <button id="pix-fsf-ctl-btn" style="flex:1;padding:4px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;background:#16382b;color:#38e58d;">Front: AN</button>
          <button id="pix-fsf-bld-btn" style="flex:1;padding:4px;border:none;border-radius:5px;font-weight:700;cursor:pointer;font-size:10px;background:#16382b;color:#ffbe3b;">Bau: AN</button>
        </div>
      </div>
      <div id="pix-fsf-stats" style="background:#110820;border-radius:6px;padding:6px;font-size:11px;line-height:1.45;color:#d6c8f5;"></div>
      <div id="pix-fsf-log" style="margin-top:5px;font-size:10px;color:#22d3ee;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;"></div>
    `;
    document.body.appendChild(hudEl);

    const dragBar = hudEl.querySelector("#pix-fsf-drag");
    let dragOffX = 0, dragOffY = 0, dragging = false;
    dragBar.addEventListener("mousedown", (e) => {{
      dragging = true;
      const r = hudEl.getBoundingClientRect();
      dragOffX = e.clientX - r.left;
      dragOffY = e.clientY - r.top;
    }});
    window.addEventListener("mousemove", (e) => {{
      if (!dragging) return;
      hudEl.style.left = Math.max(4, e.clientX - dragOffX) + "px";
      hudEl.style.top = Math.max(4, e.clientY - dragOffY) + "px";
      hudEl.style.right = "auto";
    }});
    window.addEventListener("mouseup", () => {{ dragging = false; }});

    hudEl.querySelector("#pix-fsf-toggle").addEventListener("click", () => {{
      const next = !cfg.enabled;
      markInGameOverride({{ enabled: next }}, next ? "Full Self Front GESTARTET" : "Full Self Front PAUSIERT");
    }});
    hudEl.querySelector("#pix-fsf-cal").addEventListener("click", () => {{
      homeAnchor = null;
      homeRgb = null;
      ownPoints = [];
      coastPoints = [];
      enemyBorderPoints = [];
      enemyResistance.clear();
      anchorStatus = "Bitte 1x Land klicken";
      reportEvent("Klicke 1x auf dein eigenes Land zum Einmessen!");
    }});
    hudEl.querySelectorAll("#pix-fsf-strats button").forEach((b) => {{
      b.addEventListener("click", () => switchStrategyLive(b.getAttribute("data-s")));
    }});
    hudEl.querySelector("#pix-fsf-allymode").addEventListener("click", () => {{
      const cur = cfg.alliance_mode || "ai";
      const next = ALLY_MODE_ORDER[(ALLY_MODE_ORDER.indexOf(cur) + 1) % ALLY_MODE_ORDER.length];
      markInGameOverride({{ alliance_mode: next }}, "Allianz-Regel -> " + (ALLY_MODE_LABELS[next] || next));
    }});
    hudEl.querySelector("#pix-fsf-trp-minus").addEventListener("click", () => {{
      const next = Math.max(15, (cfg.troop_ratio || 50) - 10);
      lastSliderAt = 0;
      markInGameOverride({{ troop_ratio: next }}, "Truppen-Anteil -> " + next + "%");
    }});
    hudEl.querySelector("#pix-fsf-trp-plus").addEventListener("click", () => {{
      const next = Math.min(95, (cfg.troop_ratio || 50) + 10);
      lastSliderAt = 0;
      markInGameOverride({{ troop_ratio: next }}, "Truppen-Anteil -> " + next + "%");
    }});
    hudEl.querySelector("#pix-fsf-ctl-btn").addEventListener("click", () => {{
      const next = !cfg.auto_control;
      markInGameOverride({{ auto_control: next }}, "Auto-Front -> " + (next ? "AN" : "AUS"));
    }});
    hudEl.querySelector("#pix-fsf-bld-btn").addEventListener("click", () => {{
      const next = !cfg.auto_build;
      markInGameOverride({{ auto_build: next }}, "Auto-Bau -> " + (next ? "AN" : "AUS"));
    }});

    window.__PIX_FSF_HUD_TOGGLE__ = (show) => {{
      hudEl.style.display = show ? "block" : "none";
    }};
    updateHud();
  }}

  function updateHud() {{
    if (!hudEl) return;
    const strat = STRATEGIES[cfg.strategy] || STRATEGIES.ausgeglichen;
    const tBtn = hudEl.querySelector("#pix-fsf-toggle");
    tBtn.textContent = cfg.enabled ? "AKTIV [F9]" : "PAUSIERT [F9]";
    tBtn.style.background = cfg.enabled ? "#38e58d" : "#ff5c77";
    tBtn.style.color = cfg.enabled ? "#05190f" : "#ffffff";

    const bLbl = hudEl.querySelector("#pix-fsf-bridge");
    bLbl.textContent = stats.bridgeConnected ? "● Launcher LIVE" : "○ Eigenstaendig";
    bLbl.style.color = stats.bridgeConnected ? "#38e58d" : "#ffbe3b";

    hudEl.querySelectorAll("#pix-fsf-strats button").forEach((b) => {{
      const sk = b.getAttribute("data-s");
      const active = sk === cfg.strategy;
      b.style.background = active ? STRATEGIES[sk].color : "#1d0f36";
      b.style.color = active ? "#070312" : "#a896cc";
    }});

    const am = cfg.alliance_mode || strat.defaultAllyMode || "ai";
    const amBtn = hudEl.querySelector("#pix-fsf-allymode");
    if (amBtn) amBtn.textContent = "Allianz: " + (ALLY_MODE_LABELS[am] || am);

    const ctlBtn = hudEl.querySelector("#pix-fsf-ctl-btn");
    if (ctlBtn) {{
      ctlBtn.textContent = "Front: " + (cfg.auto_control ? "AN" : "AUS");
      ctlBtn.style.background = cfg.auto_control ? "#16382b" : "#2a164d";
      ctlBtn.style.color = cfg.auto_control ? "#38e58d" : "#a896cc";
    }}
    const bldBtn = hudEl.querySelector("#pix-fsf-bld-btn");
    if (bldBtn) {{
      bldBtn.textContent = "Bau: " + (cfg.auto_build ? "AN" : "AUS");
      bldBtn.style.background = cfg.auto_build ? "#3b2c0a" : "#2a164d";
      bldBtn.style.color = cfg.auto_build ? "#ffbe3b" : "#a896cc";
    }}

    const decBox = hudEl.querySelector("#pix-fsf-decide");
    if (decBox) {{
      decBox.style.borderColor = (cfg.strategy === "du_entscheidest") ? "#c084fc" : "#3a2166";
    }}

    const winPct = computeLiveWinChance(strat);
    const winCol = winPct >= 70 ? "#38e58d" : (winPct >= 48 ? "#ffbe3b" : "#ff5c77");
    hudEl.querySelector("#pix-fsf-stats").innerHTML =
      "Profil: <b style='color:" + strat.color + "'>" + strat.label + "</b> (" + (cfg.troop_ratio || strat.troopRatio) + "% Truppen)<br>" +
      "Gewinnchance: <b style='color:" + winCol + "'>~" + winPct + "%</b> <span style='color:#8f7cb5'>(Profil ~" + (strat.baseWinChance || 65) + "%)</span><br>" +
      "Allianzen: ✔" + stats.alliesAccepted + " | ⏸" + stats.alliesIgnored + " | ✖" + stats.alliesRejected + " | ✉" + stats.alliesSent + "<br>" +
      "Gebaut: <b>" + stats.buildingsBuilt + "</b> • Angriffe: <b>" + stats.expansions + "</b><br>" +
      "Anker: <span style='color:#38e58d'>" + anchorStatus + "</span> • Kueste: <b>" + (coastPoints.length > 0 ? "✔" : "—") + "</b>";
    hudEl.querySelector("#pix-fsf-log").textContent = stats.lastAction;
  }}

  window.addEventListener("keydown", (e) => {{
    if (e.key === "F9") {{
      const next = !cfg.enabled;
      markInGameOverride({{ enabled: next }}, next ? "Full Self Front AKTIV (F9)" : "Full Self Front PAUSIERT (F9)");
    }} else if (e.altKey && e.key >= "1" && e.key <= "6") {{
      const sk = STRAT_ORDER[parseInt(e.key, 10) - 1];
      if (sk) switchStrategyLive(sk);
    }}
  }});

  function applyLauncherSyncData(newCfg, cmds) {{
    if (newCfg && typeof newCfg === "object") {{
      const incomingRev = Number(newCfg.cfg_rev || 0);
      // Nur uebernehmen wenn im Launcher wirklich etwas geaendert wurde UND kein lokaler Override ansteht!
      if (!pendingOverride && incomingRev > lastSeenLauncherRev) {{
        lastSeenLauncherRev = incomingRev;
        cfg = Object.assign(cfg, newCfg);
      }}
    }}
    if (Array.isArray(cmds)) {{
      for (const cmd of cmds) {{
        if (cmd.action === "calibrate") {{
          homeAnchor = null;
          homeRgb = null;
          ownPoints = [];
          coastPoints = [];
          enemyBorderPoints = [];
          enemyResistance.clear();
          anchorStatus = "Bitte 1x Land klicken";
          stats.lastAction = "Anker zurueckgesetzt - 1x eigenes Land klicken";
        }} else if (cmd.action === "force_build") {{
          lastBuildAt = 0;
        }} else if (cmd.action === "force_ally") {{
          lastSendAllyAt = 0;
        }}
      }}
    }}
    updateHud();
  }}

  // Direkter Steam-Electron CDP Hook (2-Wege: nimmt Launcher-Aenderungen an UND meldet In-Game-Umentscheidungen zurueck!)
  window.__PIX_FSF_SYNC__ = function(newCfg, cmds) {{
    stats.bridgeConnected = true;
    applyLauncherSyncData(newCfg, cmds);
    if (!hudEl && document.body) buildHud();
    return JSON.stringify(buildStatePayload("", true));
  }};

  async function syncWithLauncher() {{
    const res = await bridgeRequest("GET", "/api/openfront/config");
    if (res && res.ok && res.config) {{
      stats.bridgeConnected = true;
      applyLauncherSyncData(res.config, res.commands);
      await bridgeRequest("POST", "/api/openfront/state", buildStatePayload("", true));
    }} else if (!window.__PIX_FSF_STEAM_MODE__) {{
      stats.bridgeConnected = false;
    }}
    updateHud();
  }}

  function aiTick() {{
    if (!document.body) return;
    if (!hudEl) buildHud();
    readHudResources();
    if (!cfg.enabled) {{
      updateHud();
      return;
    }}
    const strat = STRATEGIES[cfg.strategy] || STRATEGIES.ausgeglichen;
    const cv = findGameCanvas();
    const frame = cv ? captureFrameReader(cv) : null;
    if (cv && homeRgb) {{
      ensureTerritoryMap(cv, frame, false);
    }}
    syncSlidersToStrategy(strat);
    processIncomingAlliances(strat);
    trySendOwnAlliance(strat);
    tryAutoBuild(strat, cv, frame);
    tickExpansion(strat, cv, frame);
  }}

  setInterval(aiTick, 450);
  setInterval(syncWithLauncher, 1400);
  setTimeout(() => {{
    buildHud();
    syncWithLauncher();
  }}, 700);
}})();
"""
    return header + body


def generate_openfront_extension_files(cfg: dict, bridge_port: int = ROBLOX_BRIDGE_PORT) -> dict:
    """Erzeugt alle Dateien fuer eine fertige Chrome/Edge Manifest-V3 Erweiterung (null CORS/Mixed-Content-Probleme!)."""
    manifest = {
        "manifest_version": 3,
        "name": "Pix Client - OpenFront Full Self Front",
        "version": "1.0.0",
        "description": "Automatische OpenFront.io Steuerung (Allianzen, Bauen, Grossmacht/Millionaer/Drehkreuz/Ausgeglichen) verbunden mit Pix Client Launcher.",
        "host_permissions": [
            "http://127.0.0.1/*",
            "https://openfront.io/*",
            "https://*.openfront.io/*"
        ],
        "background": {
            "service_worker": "background.js"
        },
        "content_scripts": [
            {
                "matches": ["https://openfront.io/*", "https://*.openfront.io/*"],
                "js": ["full_self_front.js"],
                "run_at": "document_idle"
            }
        ]
    }
    background_js = """chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (!msg || msg.type !== "PIX_OF_BRIDGE") return false;
  fetch(msg.url, {
    method: msg.method || "GET",
    headers: msg.payload ? { "Content-Type": "application/json" } : undefined,
    body: msg.payload ? JSON.stringify(msg.payload) : undefined
  })
    .then((r) => r.ok ? r.json() : null)
    .then((data) => sendResponse({ ok: !!data, data }))
    .catch(() => sendResponse({ ok: false, data: null }));
  return true;
});
"""
    content_js = generate_openfront_js(cfg, bridge_port=bridge_port, as_userscript=False)
    readme_txt = (
        "PIX CLIENT - OPENFRONT FULL SELF FRONT (CHROME / EDGE ERWEITERUNG)\n"
        "===================================================================\n\n"
        "1. Oeffne in Chrome 'chrome://extensions' (oder in Edge 'edge://extensions').\n"
        "2. Schalte oben rechts den 'Entwicklermodus' (Developer Mode) EIN.\n"
        "3. Klicke auf 'Entpackte Erweiterung laden' und waehle diesen Ordner aus.\n"
        "4. Oeffne https://openfront.io - das Full Self Front HUD erscheint sofort oben rechts\n"
        "   und synchronisiert live mit deinem Pix Client Launcher (Strategie, Allianzen & Bauen)!\n"
    )
    return {
        "manifest.json": json.dumps(manifest, indent=2),
        "background.js": background_js,
        "full_self_front.js": content_js,
        "ANLEITUNG.txt": readme_txt,
    }


# ==============================================================================
# OPENFRONT STEAM SUPPORT (APPID 3560670 — ELECTRON AUTO-ERKENNUNG + PURE-PYTHON CDP)
# ==============================================================================
OPENFRONT_STEAM_APPID = "3560670"
OPENFRONT_CDP_PORT = 9222


def find_steam_root_dirs():
    """Findet alle Steam-Bibliotheksordner ueber Windows-Registry + libraryfolders.vdf."""
    roots = []
    if sys.platform != "win32":
        return roots
    if winreg is not None:
        for hive, sub in (
            (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam"),
        ):
            try:
                with winreg.OpenKey(hive, sub) as k:
                    val, _ = winreg.QueryValueEx(k, "SteamPath")
                    p = Path(str(val).replace("/", "\\"))
                    if p.exists() and p not in roots:
                        roots.append(p)
            except Exception:
                pass
    for fallback in (
        Path(r"C:\Program Files (x86)\Steam"),
        Path(r"C:\Program Files\Steam"),
        Path(r"D:\SteamLibrary"),
        Path(r"E:\SteamLibrary"),
    ):
        if fallback.exists() and fallback not in roots:
            roots.append(fallback)

    expanded = list(roots)
    for base in list(roots):
        vdf = base / "steamapps" / "libraryfolders.vdf"
        if not vdf.exists():
            continue
        try:
            txt = vdf.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r'"path"\s+"([^"]+)"', txt):
                lib_path = Path(m.group(1).replace("\\\\", "\\"))
                if lib_path.exists() and lib_path not in expanded:
                    expanded.append(lib_path)
        except Exception:
            pass
    return expanded


def find_openfront_steam_exe():
    """Sucht die installierte Steam-Version von OpenFront (AppID 3560670)."""
    for lib in find_steam_root_dirs():
        steamapps = lib / "steamapps"
        manifest = steamapps / f"appmanifest_{OPENFRONT_STEAM_APPID}.acf"
        install_dirs = []
        if manifest.exists():
            try:
                txt = manifest.read_text(encoding="utf-8", errors="ignore")
                m = re.search(r'"installdir"\s+"([^"]+)"', txt)
                if m:
                    install_dirs.append(steamapps / "common" / m.group(1))
            except Exception:
                pass
        for cand_name in ("OpenFront", "OpenFront.io", "OpenFront Steam"):
            cand_dir = steamapps / "common" / cand_name
            if cand_dir not in install_dirs:
                install_dirs.append(cand_dir)

        for d in install_dirs:
            if not d.exists():
                continue
            for exact in ("OpenFront.exe", "openfront.exe", "OpenFrontIO.exe"):
                p = d / exact
                if p.exists():
                    return p
            exes = [
                p for p in d.glob("*.exe")
                if not any(bad in p.name.lower() for bad in ("unins", "crash", "helper", "update", "setup"))
            ]
            if exes:
                exes.sort(key=lambda p: p.stat().st_size, reverse=True)
                return exes[0]
    return None


def detect_openfront_steam_running() -> bool:
    """Prueft leise, ob OpenFront (Steam Electron) aktuell laeuft."""
    if sys.platform != "win32":
        return False
    try:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        res = subprocess.run(
            ["tasklist", "/FO", "CSV", "/NH"],
            capture_output=True, text=True, timeout=3, creationflags=flags
        )
        return "openfront" in (res.stdout or "").lower()
    except Exception:
        return False


def _ws_recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise EOFError("WebSocket geschlossen")
        buf.extend(chunk)
    return bytes(buf)


def _ws_send_text(sock: socket.socket, text: str):
    payload = text.encode("utf-8")
    mask_key = os.urandom(4)
    header = bytearray([0x81])
    plen = len(payload)
    if plen < 126:
        header.append(0x80 | plen)
    elif plen < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack("!H", plen))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack("!Q", plen))
    header.extend(mask_key)
    masked = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
    sock.sendall(bytes(header) + masked)


def _ws_recv_frame(sock: socket.socket):
    first2 = _ws_recv_exact(sock, 2)
    b1, b2 = first2[0], first2[1]
    opcode = b1 & 0x0F
    masked = bool(b2 & 0x80)
    plen = b2 & 0x7F
    if plen == 126:
        plen = struct.unpack("!H", _ws_recv_exact(sock, 2))[0]
    elif plen == 127:
        plen = struct.unpack("!Q", _ws_recv_exact(sock, 8))[0]
    mask_key = _ws_recv_exact(sock, 4) if masked else None
    payload = _ws_recv_exact(sock, plen) if plen > 0 else b""
    if mask_key:
        payload = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
    return opcode, payload


def cdp_find_openfront_ws(ports=(OPENFRONT_CDP_PORT, OPENFRONT_CDP_PORT + 1, OPENFRONT_CDP_PORT + 2)):
    """Sucht auf localhost:9222..9224 das laufende OpenFront Steam Electron-Fenster (Chrome DevTools Protocol)."""
    for port in ports:
        try:
            url = f"http://127.0.0.1:{port}/json"
            with urllib.request.urlopen(url, timeout=0.9) as resp:
                targets = json.loads(resp.read().decode("utf-8", errors="ignore"))
            if not isinstance(targets, list):
                continue
            pages = [t for t in targets if isinstance(t, dict) and t.get("type") == "page" and t.get("webSocketDebuggerUrl")]
            for t in pages:
                meta = (str(t.get("url", "")) + " " + str(t.get("title", ""))).lower()
                if "openfront" in meta and "devtools://" not in meta:
                    return t["webSocketDebuggerUrl"], port
            for t in pages:
                u = str(t.get("url", "")).lower()
                if not u.startswith("devtools://") and not u.startswith("chrome-extension://"):
                    return t["webSocketDebuggerUrl"], port
        except Exception:
            continue
    return None, 0


def cdp_eval_js(ws_url: str, expression: str, timeout: float = 3.0):
    """
    Reiner Python RFC-6455 WebSocket-Client fuer Chrome DevTools Protocol (Runtime.evaluate).
    Kein externes Paket noetig — funktioniert direkt mit der OpenFront Steam Electron App!
    """
    parsed = urllib.parse.urlparse(ws_url)
    host = parsed.hostname or "127.0.0.1"
    port = parsed.port or OPENFRONT_CDP_PORT
    path = parsed.path or "/"
    if parsed.query:
        path += "?" + parsed.query

    sock = socket.create_connection((host, port), timeout=timeout)
    try:
        sock.settimeout(timeout)
        ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {ws_key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        sock.sendall(req.encode("ascii"))

        hdr = bytearray()
        while b"\r\n\r\n" not in hdr:
            ch = sock.recv(1024)
            if not ch:
                raise EOFError("CDP Handshake fehlgeschlagen")
            hdr.extend(ch)
            if len(hdr) > 16384:
                raise ValueError("CDP Header zu gross")
        if b"101" not in hdr.split(b"\r\n", 1)[0]:
            raise RuntimeError("Kein WebSocket 101 Upgrade")

        msg = json.dumps({
            "id": 1,
            "method": "Runtime.evaluate",
            "params": {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": False,
            },
        })
        _ws_send_text(sock, msg)

        deadline = time.time() + timeout
        while time.time() < deadline:
            opcode, payload = _ws_recv_frame(sock)
            if opcode == 0x8:
                break
            if opcode == 0x9:
                continue
            if opcode in (0x1, 0x0):
                try:
                    obj = json.loads(payload.decode("utf-8", errors="ignore"))
                except Exception:
                    continue
                if obj.get("id") == 1:
                    res = obj.get("result", {}).get("result", {})
                    return True, res.get("value")
        return False, None
    finally:
        try:
            sock.close()
        except Exception:
            pass

def init_windows_hidpi_and_appid():
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PixClient.Launcher.NextGen.6")
    except Exception:
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def resource_path(rel_path: str) -> Path:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base) / rel_path
    return Path(__file__).resolve().parent / rel_path


def get_default_mc_dir() -> Path:
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA", "")
        if appdata:
            return Path(appdata) / ".minecraft"
    elif sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "minecraft"
    return Path.home() / ".minecraft"


def get_launcher_data_dir() -> Path:
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or str(Path.home())
        base = Path(local) / "PixClientLauncher"
    else:
        base = Path.home() / ".pixclient_launcher"
    base.mkdir(parents=True, exist_ok=True)
    return base


def detect_mc_username(mc_dir: Path) -> str:
    acc_file = mc_dir / "launcher_accounts.json"
    if not acc_file.exists():
        return ""
    try:
        data = json.loads(acc_file.read_text(encoding="utf-8"))
        accounts = data.get("accounts", {})
        active_id = data.get("activeAccountLocalId", "")
        if active_id and active_id in accounts:
            prof = accounts[active_id].get("minecraftProfile") or {}
            if prof.get("name"):
                return str(prof["name"])
        for acc in accounts.values():
            prof = acc.get("minecraftProfile") or {}
            if prof.get("name"):
                return str(prof["name"])
    except Exception:
        pass
    return ""


def http_get_bytes(url: str, timeout: int = 12) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def http_get_json(url: str, timeout: int = 12):
    return json.loads(http_get_bytes(url, timeout=timeout).decode("utf-8"))


def hex_lerp(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return f"#{int(r1 + (r2 - r1) * t):02x}{int(g1 + (g2 - g1) * t):02x}{int(b1 + (b2 - b1) * t):02x}"


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def inspect_pix_jar_bytes(jar_bytes: bytes, fallback_name: str = ""):
    """Liest fabric.mod.json direkt aus einer .jar, um exakt Version (1.8/2.0/2.1/2.2/2.3) & MC (1.21.11/26.2/26.3) zu bestimmen."""
    try:
        with zipfile.ZipFile(io.BytesIO(jar_bytes), "r") as zf:
            if "fabric.mod.json" not in zf.namelist():
                return None
            meta = json.loads(zf.read("fabric.mod.json").decode("utf-8", errors="ignore"))
            mod_id = str(meta.get("id", "")).lower()
            if mod_id not in ("pixhack", "pixclient"):
                return None
            ver = str(meta.get("version", "")).strip()
            mc_dep = str((meta.get("depends") or {}).get("minecraft", ""))
            name_str = str(meta.get("name", "")) + " " + fallback_name

            mc = ""
            for cand in ("26.3", "26.2", "1.21.11"):
                if cand in mc_dep or cand in name_str:
                    mc = cand
                    break
            if not mc:
                mc = "26.3" if mod_id == "pixclient" else "26.2"

            if ver.startswith("1.8"):
                return "v1.8-1.21.11"
            if ver.startswith("2.0"):
                return "v2.0-1.21.11" if mc == "1.21.11" else "v2.0-26.2"
            if ver.startswith("2.1"):
                return "v2.1-26.2"
            if ver.startswith("2.2"):
                return "v2.2-26.3" if (mc == "26.3" or mod_id == "pixclient") else "v2.2-26.2"
            if ver.startswith("2.3"):
                return "v2.3-26.3"
    except Exception:
        return None
    return None


# ==============================================================================
# ECHTE 3D SOFTWARE-RENDER-ENGINE FUER MINECRAFT SKINS
# ==============================================================================
def make_default_neon_skin():
    skin = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(skin)
    d.rectangle((0, 0, 31, 15), fill=(26, 13, 48, 255))
    d.rectangle((8, 0, 23, 7), fill=(36, 16, 66, 255))
    d.rectangle((9, 11, 10, 12), fill=(240, 80, 255, 255))
    d.rectangle((13, 11, 14, 12), fill=(240, 80, 255, 255))
    d.rectangle((40, 8, 47, 8), fill=(184, 77, 255, 255))
    d.rectangle((40, 15, 47, 15), fill=(184, 77, 255, 255))
    d.rectangle((40, 8, 40, 15), fill=(184, 77, 255, 255))
    d.rectangle((47, 8, 47, 15), fill=(184, 77, 255, 255))
    d.rectangle((16, 16, 39, 31), fill=(30, 14, 56, 255))
    d.rectangle((22, 22, 25, 27), fill=(184, 77, 255, 255))
    d.rectangle((23, 23, 24, 26), fill=(34, 211, 238, 255))
    d.rectangle((40, 16, 55, 31), fill=(24, 11, 46, 255))
    d.rectangle((44, 28, 47, 29), fill=(184, 77, 255, 255))
    d.rectangle((32, 48, 47, 63), fill=(24, 11, 46, 255))
    d.rectangle((36, 60, 39, 61), fill=(184, 77, 255, 255))
    d.rectangle((0, 16, 15, 31), fill=(20, 9, 38, 255))
    d.rectangle((4, 29, 7, 30), fill=(140, 55, 220, 255))
    d.rectangle((16, 48, 31, 63), fill=(20, 9, 38, 255))
    d.rectangle((20, 61, 23, 62), fill=(140, 55, 220, 255))
    return skin


def _find_perspective_coeffs(dst_quad, src_quad):
    A = []
    B = []
    for (x, y), (u, v) in zip(dst_quad, src_quad):
        A.append([x, y, 1.0, 0.0, 0.0, 0.0, -u * x, -u * y])
        B.append(u)
        A.append([0.0, 0.0, 0.0, x, y, 1.0, -v * x, -v * y])
        B.append(v)
    n = 8
    for i in range(n):
        max_row = max(range(i, n), key=lambda r: abs(A[r][i]))
        if abs(A[max_row][i]) < 1e-10:
            return None
        A[i], A[max_row] = A[max_row], A[i]
        B[i], B[max_row] = B[max_row], B[i]
        piv = A[i][i]
        for j in range(i, n):
            A[i][j] /= piv
        B[i] /= piv
        for r in range(n):
            if r != i:
                f = A[r][i]
                if f != 0.0:
                    for j in range(i, n):
                        A[r][j] -= f * A[i][j]
                    B[r] -= f * B[i]
    return tuple(B)


def _rot_x(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c)


def _rot_y(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c)


def _rot_z(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])


def _v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _v_norm(a):
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-9 else (0.0, 0.0, 1.0)


def _extract_box_uvs(skin, u: int, v: int, w: int, h: int, d: int, flip_x: bool = False):
    def crop_face(x0, y0, fw, fh, fx=False):
        im = skin.crop((x0, y0, x0 + fw, y0 + fh)).convert("RGBA")
        if fx:
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        return im

    faces = {
        "front":  crop_face(u + d,         v + d, w, h, flip_x),
        "back":   crop_face(u + d + w + d, v + d, w, h, flip_x),
        "right":  crop_face(u,             v + d, d, h, flip_x),
        "left":   crop_face(u + d + w,     v + d, d, h, flip_x),
        "top":    crop_face(u + d,         v,     w, d, flip_x),
        "bottom": crop_face(u + d + w,     v,     w, d, flip_x),
    }
    if flip_x:
        faces["left"], faces["right"] = faces["right"], faces["left"]
    return faces


def _make_cuboid_mesh(size, offset, face_textures, inflate: float = 0.0):
    hw = size[0] * 0.5 + inflate
    hh = size[1] * 0.5 + inflate
    hd = size[2] * 0.5 + inflate
    ox, oy, oz = offset

    v000 = (ox - hw, oy - hh, oz - hd)
    v100 = (ox + hw, oy - hh, oz - hd)
    v110 = (ox + hw, oy + hh, oz - hd)
    v010 = (ox - hw, oy + hh, oz - hd)
    v001 = (ox - hw, oy - hh, oz + hd)
    v101 = (ox + hw, oy - hh, oz + hd)
    v111 = (ox + hw, oy + hh, oz + hd)
    v011 = (ox - hw, oy + hh, oz + hd)

    quads = [
        ("front",  [v011, v111, v101, v001]),
        ("back",   [v110, v010, v000, v100]),
        ("right",  [v010, v011, v001, v000]),
        ("left",   [v111, v110, v100, v101]),
        ("top",    [v010, v110, v111, v011]),
        ("bottom", [v001, v101, v100, v000]),
    ]
    out = []
    for fname, verts in quads:
        tex = face_textures.get(fname)
        if tex is None or tex.getbbox() is None:
            continue
        out.append((verts, tex, inflate > 0.0))
    return out


def make_enemy_crimson_skin():
    """Bedrohlicher 64x64 Cyber-Gegner-Skin (Obsidian & gluehendes Karmesinrot) fuer den 3D Boss-Kampf."""
    skin = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(skin)
    # Kopf dunkel-obsidian + rote gluehende Augen & Visier
    d.rectangle((0, 0, 31, 15), fill=(24, 14, 22, 255))
    d.rectangle((8, 0, 23, 7), fill=(36, 16, 28, 255))
    d.rectangle((8, 8, 15, 15), fill=(32, 18, 28, 255))
    d.rectangle((9, 11, 10, 12), fill=(255, 50, 75, 255))
    d.rectangle((13, 11, 14, 12), fill=(255, 50, 75, 255))
    d.rectangle((10, 14, 13, 14), fill=(190, 35, 55, 255))
    # Roter Helm-Rand auf Hat-Layer
    d.rectangle((40, 8, 47, 9), fill=(220, 38, 68, 255))
    d.rectangle((40, 8, 40, 15), fill=(165, 24, 48, 255))
    d.rectangle((47, 8, 47, 15), fill=(165, 24, 48, 255))
    # Ruestungs-Torso mit rotem Energie-Kern
    d.rectangle((16, 16, 39, 31), fill=(28, 16, 26, 255))
    d.rectangle((21, 21, 26, 28), fill=(160, 22, 46, 255))
    d.rectangle((22, 22, 25, 27), fill=(255, 72, 96, 255))
    # Arme mit roten Schulter- & Handgelenk-Ringen
    d.rectangle((40, 16, 55, 31), fill=(26, 14, 24, 255))
    d.rectangle((44, 20, 47, 21), fill=(210, 35, 65, 255))
    d.rectangle((44, 28, 47, 29), fill=(255, 65, 90, 255))
    d.rectangle((32, 48, 47, 63), fill=(26, 14, 24, 255))
    d.rectangle((36, 52, 39, 53), fill=(210, 35, 65, 255))
    d.rectangle((36, 60, 39, 61), fill=(255, 65, 90, 255))
    # Beine + Stiefel
    d.rectangle((0, 16, 15, 31), fill=(20, 11, 20, 255))
    d.rectangle((4, 29, 7, 31), fill=(185, 32, 58, 255))
    d.rectangle((16, 48, 31, 63), fill=(20, 11, 20, 255))
    d.rectangle((20, 61, 23, 63), fill=(185, 32, 58, 255))
    return skin


def _make_3d_sword_mesh(theme: str = "hero"):
    def solid_tex(w, h, color, hi=None):
        im = Image.new("RGBA", (w, h), color)
        if hi:
            px = im.load()
            for y in range(h):
                for x in range(w):
                    if (x + y) % 2 == 0:
                        px[x, y] = hi
        return im

    if theme == "enemy":
        blade_main = solid_tex(2, 11, (225, 42, 68, 255), (255, 118, 128, 255))
        blade_edge = solid_tex(1, 11, (168, 18, 42, 255), (255, 72, 92, 255))
        guard_tex = solid_tex(5, 2, (255, 175, 42, 255), (255, 224, 115, 255))
        handle_tex = solid_tex(2, 4, (58, 30, 34, 255), (82, 42, 48, 255))
        pommel_tex = solid_tex(2, 2, (255, 70, 95, 255), (255, 165, 175, 255))
    else:
        blade_main = solid_tex(2, 11, (182, 82, 255, 255), (232, 156, 255, 255))
        blade_edge = solid_tex(1, 11, (132, 46, 222, 255), (206, 110, 255, 255))
        guard_tex = solid_tex(5, 2, (42, 224, 140, 255), (105, 255, 185, 255))
        handle_tex = solid_tex(2, 4, (86, 54, 38, 255), (112, 72, 52, 255))
        pommel_tex = solid_tex(2, 2, (34, 211, 238, 255), (130, 245, 255, 255))

    def all_faces(f_tex, s_tex=None):
        s = s_tex or f_tex
        return {"front": f_tex, "back": f_tex, "left": s, "right": s, "top": s, "bottom": s}

    meshes = []
    meshes.extend(_make_cuboid_mesh((1.3, 1.3, 4.2), (0.0, -9.6, 0.2), all_faces(handle_tex)))
    meshes.extend(_make_cuboid_mesh((1.8, 1.8, 1.4), (0.0, -9.6, -2.2), all_faces(pommel_tex)))
    meshes.extend(_make_cuboid_mesh((1.6, 5.2, 1.5), (0.0, -9.4, 2.8), all_faces(guard_tex)))
    meshes.extend(_make_cuboid_mesh((1.0, 2.2, 11.2), (0.0, -9.0, 9.0), all_faces(blade_main, blade_edge)))
    meshes.extend(_make_cuboid_mesh((0.8, 1.4, 2.2), (0.0, -8.9, 15.2), all_faces(blade_edge)))
    return meshes


class MinecraftSkin3DRenderer:
    def __init__(self, skin_img, sword_theme: str = "hero"):
        self.skin = skin_img.convert("RGBA")
        if self.skin.width != 64 or self.skin.height not in (32, 64):
            self.skin = self.skin.resize((64, 64 if self.skin.height >= 48 else 32), Image.Resampling.NEAREST)
        self.is_modern = self.skin.height >= 64
        self.is_slim = False
        if self.is_modern:
            try:
                if self.skin.getpixel((54, 20))[3] == 0:
                    self.is_slim = True
            except Exception:
                pass
        self.arm_w = 3 if self.is_slim else 4
        self.sword_theme = sword_theme
        self._build_parts()

    def _build_parts(self):
        s = self.skin
        aw = self.arm_w

        self.head_mesh = _make_cuboid_mesh((8, 8, 8), (0, 4, 0), _extract_box_uvs(s, 0, 0, 8, 8, 8), 0.0)
        if self.is_modern:
            self.head_mesh += _make_cuboid_mesh((8, 8, 8), (0, 4, 0), _extract_box_uvs(s, 32, 0, 8, 8, 8), 0.52)

        self.body_mesh = _make_cuboid_mesh((8, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 16, 8, 12, 4), 0.0)
        if self.is_modern:
            self.body_mesh += _make_cuboid_mesh((8, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 32, 8, 12, 4), 0.32)

        self.rarm_mesh = _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 16, aw, 12, 4), 0.0)
        if self.is_modern:
            self.rarm_mesh += _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 32, aw, 12, 4), 0.30)

        if self.is_modern:
            self.larm_mesh = _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 32, 48, aw, 12, 4), 0.0)
            self.larm_mesh += _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 48, 48, aw, 12, 4), 0.30)
        else:
            self.larm_mesh = _make_cuboid_mesh((4, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 16, 4, 12, 4, flip_x=True), 0.0)

        self.rleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 16, 4, 12, 4), 0.0)
        if self.is_modern:
            self.rleg_mesh += _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 32, 4, 12, 4), 0.28)

        if self.is_modern:
            self.lleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 48, 4, 12, 4), 0.0)
            self.lleg_mesh += _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 48, 4, 12, 4), 0.28)
        else:
            self.lleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 16, 4, 12, 4, flip_x=True), 0.0)

        self.sword_mesh = _make_3d_sword_mesh(self.sword_theme)

    def render_frame(
        self,
        pose: str,
        t: float,
        width: int,
        height: int,
        cam_yaw_deg: float,
        cam_pitch_deg: float,
        red_flash: bool = False,
        fall_tilt_deg: float = 0.0,
    ):
        s = math.sin(t)
        c_val = math.cos(t)

        head_rot = (s * 4.0, math.sin(t * 0.5) * 14.0, 0.0)
        body_rot = (0.0, 0.0, 0.0)
        rarm_rot = (s * 7.0, 0.0, -4.0 - s * 2.0)
        larm_rot = (-s * 7.0, 0.0, 4.0 + s * 2.0)
        rleg_rot = (0.0, 0.0, 0.0)
        lleg_rot = (0.0, 0.0, 0.0)
        hip_offset = (0.0, 0.0, 0.0)
        show_sword = False

        if pose == "marching":
            head_rot = (3.0 + s * 3.0, c_val * 7.0, 0.0)
            body_rot = (5.0, s * 4.5, 0.0)
            rarm_rot = (-s * 48.0, 0.0, -5.0)
            larm_rot = (s * 48.0, 0.0, 5.0)
            rleg_rot = (s * 44.0, 0.0, 0.0)
            lleg_rot = (-s * 44.0, 0.0, 0.0)
            hip_offset = (0.0, abs(s) * 1.4, 0.0)
        elif pose == "lunging":
            swing = s + 0.35 * math.sin(2.0 * t)
            head_rot = (-5.0, -14.0 + s * 6.0, 0.0)
            body_rot = (10.0, -16.0 + swing * 10.0, 0.0)
            rarm_rot = (58.0 + swing * 48.0, -12.0 + swing * 18.0, -10.0)
            larm_rot = (-28.0 - s * 10.0, 12.0, 16.0)
            rleg_rot = (26.0, 0.0, -3.0)
            lleg_rot = (-26.0, 0.0, 3.0)
            hip_offset = (0.0, -0.7 + abs(s) * 0.9, 1.0)
            show_sword = True
        elif pose == "hurt":
            # Zurueckgeschleudert bei Treffer
            head_rot = (-22.0, 12.0, -8.0)
            body_rot = (-18.0, 8.0, 0.0)
            rarm_rot = (32.0, 0.0, -36.0)
            larm_rot = (26.0, 0.0, 36.0)
            rleg_rot = (-24.0, 0.0, -6.0)
            lleg_rot = (16.0, 0.0, 6.0)
            hip_offset = (0.0, 1.5, -2.5)
            show_sword = True
        elif pose == "victory":
            # Heroische Sieger-Pose: Arme & Schwert triumphierend nach oben!
            head_rot = (-8.0 + s * 4.0, math.sin(t * 0.6) * 14.0, 0.0)
            body_rot = (-4.0, 0.0, 0.0)
            rarm_rot = (142.0 + s * 14.0, -10.0, -18.0)
            larm_rot = (128.0 - s * 12.0, 10.0, 22.0)
            rleg_rot = (6.0, 0.0, -4.0)
            lleg_rot = (-6.0, 0.0, 4.0)
            hip_offset = (0.0, abs(s) * 1.8, 0.0)
            show_sword = True
        elif pose == "crouching":
            head_rot = (-8.0 + s * 2.5, math.sin(t * 0.5) * 12.0, 0.0)
            body_rot = (28.0, 0.0, 0.0)
            rarm_rot = (24.0 + s * 5.0, 0.0, -6.0)
            larm_rot = (24.0 - s * 5.0, 0.0, 6.0)
            rleg_rot = (-12.0, 0.0, 0.0)
            lleg_rot = (-12.0, 0.0, 0.0)
            hip_offset = (0.0, -2.5, -2.5)
        elif pose == "head":
            head_rot = (s * 9.0, 0.0, 0.0)

        arm_x = 4.0 + self.arm_w * 0.5
        sh_world = (0.0, 9.8, 3.2) if pose == "crouching" else (hip_offset[0], 12.0 + hip_offset[1], hip_offset[2])

        parts_to_draw = []
        if pose == "head":
            parts_to_draw.append((self.head_mesh, (0.0, -4.0, 0.0), head_rot))
        else:
            parts_to_draw.append((self.head_mesh, sh_world, head_rot))
            parts_to_draw.append((self.body_mesh, sh_world, body_rot))
            rarm_pos = (sh_world[0] - arm_x, sh_world[1] - 2.0, sh_world[2])
            larm_pos = (sh_world[0] + arm_x, sh_world[1] - 2.0, sh_world[2])
            parts_to_draw.append((self.rarm_mesh, rarm_pos, rarm_rot))
            if show_sword:
                parts_to_draw.append((self.sword_mesh, rarm_pos, rarm_rot))
            parts_to_draw.append((self.larm_mesh, larm_pos, larm_rot))
            parts_to_draw.append((self.rleg_mesh, (hip_offset[0] - 2.0, hip_offset[1], hip_offset[2]), rleg_rot))
            parts_to_draw.append((self.lleg_mesh, (hip_offset[0] + 2.0, hip_offset[1], hip_offset[2]), lleg_rot))

        yaw_r = math.radians(cam_yaw_deg)
        pitch_r = math.radians(cam_pitch_deg)
        tilt_r = math.radians(fall_tilt_deg)
        cam_dist = 30.0 if pose == "head" else 56.0
        focal = (width / 260.0) * (280.0 if pose == "head" else 315.0)
        center_y_world = 0.0 if pose == "head" else 3.2
        light_dir = _v_norm((0.35, 0.65, 0.75))

        render_list = []
        for mesh, pos, rot_deg in parts_to_draw:
            rx, ry, rz = math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])
            for verts, tex, is_overlay in mesh:
                cam_verts = []
                for p in verts:
                    q = _rot_z(p, rz)
                    q = _rot_x(q, rx)
                    q = _rot_y(q, ry)
                    q = (q[0] + pos[0], q[1] + pos[1] - center_y_world, q[2] + pos[2])
                    if abs(fall_tilt_deg) > 0.1:
                        # Minecraft-Todes-Kippung um die Fuesse (y = -15)
                        q = (q[0], q[1] + 14.0, q[2])
                        q = _rot_z(q, tilt_r)
                        q = (q[0], q[1] - 14.0, q[2])
                    q = _rot_y(q, yaw_r)
                    q = _rot_x(q, pitch_r)
                    cam_verts.append(q)

                e1 = _v_sub(cam_verts[1], cam_verts[0])
                e2 = _v_sub(cam_verts[3], cam_verts[0])
                normal = _v_cross(e2, e1)

                proj = []
                z_sum = 0.0
                behind = False
                for cv in cam_verts:
                    zc = cam_dist - cv[2]
                    if zc < 2.0:
                        behind = True
                        break
                    sx = width * 0.5 + (cv[0] * focal) / zc
                    sy = height * 0.52 - (cv[1] * focal) / zc
                    proj.append((sx, sy))
                    z_sum += cv[2]
                if behind:
                    continue

                s_cross = (proj[1][0] - proj[0][0]) * (proj[3][1] - proj[0][1]) - (proj[1][1] - proj[0][1]) * (proj[3][0] - proj[0][0])
                if s_cross <= 0.5:
                    continue

                ndotl = max(0.0, _v_dot(_v_norm(normal), light_dir))
                shade = 0.60 + 0.44 * ndotl
                avg_z = z_sum * 0.25 + (0.20 if is_overlay else 0.0)
                render_list.append((avg_z, proj, tex, shade))

        render_list.sort(key=lambda item: item[0])
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))

        for _z, proj, tex, shade in render_list:
            xs = [p[0] for p in proj]
            ys = [p[1] for p in proj]
            min_x = max(0, int(math.floor(min(xs))) - 1)
            max_x = min(width, int(math.ceil(max(xs))) + 1)
            min_y = max(0, int(math.floor(min(ys))) - 1)
            max_y = min(height, int(math.ceil(max(ys))) + 1)
            bw, bh = max_x - min_x, max_y - min_y
            if bw <= 1 or bh <= 1:
                continue

            local_dst = [(p[0] - min_x, p[1] - min_y) for p in proj]
            tw, th = tex.size
            src_quad = [(0.0, 0.0), (float(tw), 0.0), (float(tw), float(th)), (0.0, float(th))]
            coeffs = _find_perspective_coeffs(local_dst, src_quad)
            if coeffs is None:
                continue

            shaded_tex = ImageEnhance.Brightness(tex).enhance(shade) if abs(shade - 1.0) > 0.04 else tex
            warped = shaded_tex.transform((bw, bh), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.NEAREST)
            mask = Image.new("L", (bw, bh), 0)
            ImageDraw.Draw(mask).polygon(local_dst, fill=255)
            r, g, b, a = warped.split()
            final_a = ImageChops.multiply(a, mask)
            warped = Image.merge("RGBA", (r, g, b, final_a))
            canvas.alpha_composite(warped, (min_x, min_y))

        if red_flash:
            # Echter Minecraft-Schadens-Rotstich (nur auf sichtbare Pixel)
            r, g, b, a = canvas.split()
            red_layer = Image.new("RGBA", (width, height), (255, 38, 56, 130))
            rl_r, rl_g, rl_b, rl_a = red_layer.split()
            red_layer = Image.merge("RGBA", (rl_r, rl_g, rl_b, ImageChops.multiply(rl_a, a)))
            canvas = Image.alpha_composite(canvas, red_layer)

        return canvas

# ==============================================================================
# ERSTEINRICHTUNG: EXAKTER MINECRAFT-NAME (EINMALIG BEIM ALLERERSTEN START)
# ==============================================================================
class FirstRunSetupOverlay:
    """
    Erscheint einmalig beim ersten Start von Pix Client v1:
    Fragt den exakten Minecraft-Namen ab, damit 3D-Skin & Client-Daten geladen werden koennen,
    und startet danach sofort die 30-Sekunden Epic-Startanimation.
    """
    def __init__(self, app, on_confirmed):
        self.app = app
        self.root = app.root
        self.on_confirmed = on_confirmed
        self.active = False
        self.overlay_frame = None
        self.bg_canvas = None
        self.phase = 0.0
        self.stars = []
        self.err_var = tk.StringVar(value="")

    def start(self):
        if self.active:
            return
        self.active = True
        self.phase = 0.0
        self.stars = [
            {
                "x": random.uniform(20, 1180),
                "y": random.uniform(20, 690),
                "vy": random.uniform(12.0, 34.0),
                "s": random.choice([2, 3, 4]),
                "col": random.choice([ACCENT, MAGENTA, CYAN, "#ffffff"]),
            }
            for _ in range(36)
        ]

        self.overlay_frame = tk.Frame(self.root, bg="#060210")
        self.overlay_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.overlay_frame.lift()

        self.bg_canvas = tk.Canvas(self.overlay_frame, bg="#060210", highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1.0, relheight=1.0)

        # Zentrierte Neon-Setup-Karte
        card = tk.Frame(
            self.overlay_frame, bg="#130826",
            highlightbackground=MAGENTA, highlightthickness=2
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=540)

        top_bar = tk.Frame(card, bg="#1c0d38", height=6)
        top_bar.pack(fill="x")
        tk.Frame(top_bar, bg=CYAN, height=2).pack(fill="x", side="bottom")

        body = tk.Frame(card, bg="#130826")
        body.pack(fill="both", expand=True, padx=32, pady=24)

        if self.app.logo_card_photo:
            tk.Label(body, image=self.app.logo_card_photo, bg="#130826").pack(pady=(0, 10))

        tk.Label(
            body, text=f"WILLKOMMEN BEI PIX CLIENT {APP_VERSION}",
            bg="#130826", fg="#ffffff", font=("Segoe UI", 16, "bold")
        ).pack()
        tk.Label(
            body, text="ERSTEINRICHTUNG  •  EINMALIGE ANMELDUNG",
            bg="#130826", fg=CYAN, font=("Segoe UI", 8, "bold")
        ).pack(pady=(2, 12))

        tk.Label(
            body,
            text="Gib einmalig deinen exakten Minecraft-Namen an (Gross-/Kleinschreibung beachten),\ndamit dein echter 3D-Skin und alle Client-Daten direkt geladen werden koennen:",
            bg="#130826", fg=MUTED, font=("Segoe UI", 9), justify="center"
        ).pack(pady=(0, 14))

        # Eingabefeld mit Neon-Rahmen
        entry_wrap = tk.Frame(body, bg=ACCENT, padx=2, pady=2)
        entry_wrap.pack(fill="x", pady=(0, 6))
        self.name_var = tk.StringVar(value=self.app.player_name_var.get().strip())
        if self.name_var.get() == "Steve":
            self.name_var.set("")
        self.entry = tk.Entry(
            entry_wrap, textvariable=self.name_var,
            bg="#0b0418", fg="#ffffff", insertbackground=CYAN,
            relief="flat", font=("Segoe UI", 13, "bold"), justify="center"
        )
        self.entry.pack(fill="x", ipady=9)
        self.entry.focus_set()
        self.entry.bind("<Return>", lambda _e: self._submit())

        tk.Label(
            body, textvariable=self.err_var,
            bg="#130826", fg=RED, font=("Segoe UI", 8, "bold")
        ).pack(pady=(2, 10))

        btn = tk.Button(
            body,
            text="▶  BESTAETIGEN & 30s STARTANIMATION LADEN",
            command=self._submit,
            bg=GREEN, fg="#06190f", activebackground="#59ffb0", activeforeground="#06190f",
            font=("Segoe UI", 11, "bold"), relief="flat", cursor="hand2", pady=12
        )
        btn.pack(fill="x")

        tk.Label(
            body,
            text="Tipp: Du kannst deinen Namen & die 30s Startanimation spaeter jederzeit in den Einstellungen aendern.",
            bg="#130826", fg="#7e6aa6", font=("Segoe UI", 8)
        ).pack(pady=(12, 0))

        self._tick_bg()

    def _tick_bg(self):
        if not self.active or self.bg_canvas is None:
            return
        try:
            c = self.bg_canvas
            w = max(600, c.winfo_width())
            h = max(400, c.winfo_height())
            cx, cy = w // 2, h // 2
            self.phase = (self.phase + 0.05) % (math.pi * 200.0)
            c.delete("all")

            pulse = 0.5 + 0.5 * math.sin(self.phase)
            c.create_oval(cx - 420, cy - 260, cx + 420, cy + 260, fill=hex_lerp("#110524", "#1f0a42", pulse), outline="")
            c.create_oval(cx - 290, cy - 200, cx + 290, cy + 200, fill=hex_lerp("#1a0836", "#2f0e63", pulse), outline="")

            for st in self.stars:
                st["y"] -= st["vy"] * 0.04
                if st["y"] < -8:
                    st["y"] = float(h + 8)
                    st["x"] = random.uniform(12, w - 12)
                s = st["s"]
                c.create_rectangle(st["x"] - s, st["y"] - s, st["x"] + s, st["y"] + s, fill=st["col"], outline="")
        except Exception:
            pass
        if self.active:
            self.root.after(40, self._tick_bg)

    def _submit(self):
        name = self.name_var.get().strip()
        if len(name) < 3 or len(name) > 16 or not all(ch.isalnum() or ch == "_" for ch in name):
            self.err_var.set("Bitte gib einen gueltigen Minecraft-Namen ein (3–16 Zeichen: Buchstaben, Zahlen, _).")
            return
        self.close()
        self.on_confirmed(name)

    def close(self):
        self.active = False
        if self.overlay_frame is not None:
            try:
                self.overlay_frame.destroy()
            except Exception:
                pass
            self.overlay_frame = None
            self.bg_canvas = None


# ==============================================================================
# 30-SEKUNDEN EPIC CINEMATIC STARTANIMATION (6 AKTE INKL. 3D BOSS-PVP-KAMPF!)
# ==============================================================================
class CinematicIntroOverlay:
    """
    30.0-Sekunden Epic Startanimation fuer Pix Client v1:
      Akt 1 (0.0s - 3.5s)  : Hyperspace Warp, 3D Synthwave-Gitter, Cyber-Hexagone & Plasma-Reaktor-Aufladung
      Akt 2 (3.5s - 7.5s)  : Supernova-Impact + Camera-Shake + echtes Neon-Logo Pop-In + Dual-Laser-Scan + PIX CLIENT v1
      Akt 3 (7.5s - 13.5s) : Live 3D-Skin Holo-Teleport & 3-Posen-Show (Laufen -> Kampf -> 360° Stehend) + Feature-Karten
      Akt 4 (13.5s - 17.5s): 6-Versionen-Matrix (v1.8 bis v2.2 26.3) + 18-Balken Neon-Equalizer + 3D-Held
      Akt 5 (17.5s - 27.5s): 3D PVP BOSS-KAMPF! Dein Skin kaempft gegen SHADOW_BOSS (Combos, Crits, Hit-Flash, K.O. & SIEG!)
      Akt 6 (27.5s - 30.0s): Hyper-Ignition "WILLKOMMEN, <Name>!" + Cyber-Shutter-Reveal direkt in den Launcher
    """
    DURATION_30S = 30.0
    DURATION_6S = 6.0

    def __init__(self, app):
        self.app = app
        self.root = app.root
        self.active = False
        self.mode = "30s"
        self.duration = self.DURATION_30S
        self.start_t = 0.0
        self.overlay_frame = None
        self.canvas = None
        self.stars = []
        self.orbs = []
        self.death_sparks = []
        self.confetti = []
        self.logo_frames = []
        self.skin_photo_ref = None
        self.enemy_photo_ref = None
        self.enemy_renderer = MinecraftSkin3DRenderer(make_enemy_crimson_skin(), sword_theme="enemy") if HAS_PIL else None
        self._prepare_logo_zoom_frames()

    def _prepare_logo_zoom_frames(self):
        if not HAS_PIL:
            return
        p = resource_path("assets/intro_art.png")
        if not p.exists():
            return
        try:
            base = Image.open(p).convert("RGBA")
            self.logo_frames = []
            for i in range(14):
                sc = 0.24 + (i / 13.0) * 0.76
                sz = max(32, int(236 * sc))
                im = base.resize((sz, sz), Image.Resampling.LANCZOS)
                self.logo_frames.append(ImageTk.PhotoImage(im))
        except Exception:
            self.logo_frames = []

    def start(self, mode: str = "30s"):
        if self.active:
            return
        self.mode = "6s" if mode == "6s" else "30s"
        self.duration = self.DURATION_6S if self.mode == "6s" else self.DURATION_30S
        self.active = True
        self.start_t = time.perf_counter()

        self.stars = []
        for _ in range(72):
            ang = random.uniform(0.0, math.pi * 2.0)
            self.stars.append({
                "ang": ang,
                "dist": random.uniform(0.03, 1.0),
                "speed": random.uniform(0.45, 1.45),
                "col": random.choice(["#ffffff", MAGENTA, CYAN, ACCENT, "#d8a8ff"]),
                "w": random.choice([1, 2]),
            })

        self.orbs = []
        for i in range(16):
            self.orbs.append({
                "ang": (i / 16.0) * math.pi * 2.0,
                "col": CYAN if i % 2 == 0 else MAGENTA,
                "size": random.choice([5, 7, 9]),
            })

        # Vorgenerierte K.O.-Explosion & XP-Orbs fuer Akt 5 (deterministisch reproduzierbar)
        self.death_sparks = []
        for i in range(38):
            ang = (i / 38.0) * math.pi * 2.0 + random.uniform(-0.15, 0.15)
            spd = random.uniform(80.0, 290.0)
            is_xp = (i % 4 == 0)
            self.death_sparks.append({
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd - random.uniform(25.0, 95.0),
                "size": random.choice([4, 6, 8]) if not is_xp else 5,
                "col": GREEN if is_xp else random.choice([RED, "#ff8899", MAGENTA, "#ffffff", GOLD]),
                "is_xp": is_xp,
            })

        self.confetti = []
        for _ in range(44):
            self.confetti.append({
                "x_frac": random.uniform(0.08, 0.92),
                "y0": random.uniform(-160.0, 60.0),
                "vy": random.uniform(90.0, 210.0),
                "sway": random.uniform(18.0, 52.0),
                "phase": random.uniform(0.0, math.pi * 2.0),
                "size": random.choice([4, 5, 7]),
                "col": random.choice([GOLD, GREEN, CYAN, MAGENTA, "#ffffff"]),
            })

        # Sicherer Frame-Container (vermeidet Tkinter Canvas.lift() Bug!)
        self.overlay_frame = tk.Frame(self.root, bg="#060210")
        self.overlay_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.overlay_frame.lift()

        self.canvas = tk.Canvas(self.overlay_frame, bg="#060210", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Double-Button-1>", self._on_skip_event)
        self.root.bind("<Escape>", self._on_skip_event)
        try:
            self.root.update_idletasks()
        except Exception:
            pass
        self._tick()

    def _on_skip_event(self, _e):
        min_wait = 0.8 if self.mode == "6s" else 1.5
        if self.active and (time.perf_counter() - self.start_t) >= min_wait:
            self.finish()

    def finish(self):
        if not self.active:
            return
        self.active = False
        try:
            self.root.unbind("<Escape>")
        except Exception:
            pass
        if self.canvas is not None:
            try:
                self.canvas.destroy()
            except Exception:
                pass
            self.canvas = None
        if self.overlay_frame is not None:
            try:
                self.overlay_frame.destroy()
            except Exception:
                pass
            self.overlay_frame = None
        self.app.on_intro_finished()

    def _tick(self):
        if not self.active or self.canvas is None:
            return
        elapsed = time.perf_counter() - self.start_t
        if elapsed >= self.duration:
            self.finish()
            return

        try:
            self._render(elapsed)
        except Exception:
            self.finish()
            return

        if self.active and self.canvas is not None:
            self.root.after(28, self._tick)

    def _draw_synthwave_backdrop(self, c, w: int, h: int, cx: int, cy: int, t: float, warp_mul: float, battle_tint: bool = False):
        horizon_y = int(h * 0.68)
        pulse = 0.5 + 0.5 * math.sin(t * 3.4)

        if battle_tint:
            glow_out = hex_lerp("#1b061e", "#360a2e", pulse)
            glow_in = hex_lerp("#2b0926", "#4d1038", pulse)
            line_col = hex_lerp(MAGENTA, RED, 0.45)
        else:
            glow_out = hex_lerp("#120526", "#250b4f", pulse)
            glow_in = hex_lerp("#1d083d", "#3d107d", pulse)
            line_col = ACCENT

        c.create_oval(cx - 480, horizon_y - 180, cx + 480, horizon_y + 200, fill=glow_out, outline="")
        c.create_oval(cx - 300, horizon_y - 125, cx + 300, horizon_y + 135, fill=glow_in, outline="")

        c.create_line(0, horizon_y, w, horizon_y, fill=line_col, width=2)
        for i in range(-12, 13):
            bx = cx + i * int(w * 0.11)
            tx = cx + i * 24
            c.create_line(tx, horizon_y, bx, h, fill="#38134f" if battle_tint else "#321261", width=1)
        scroll = (t * (1.2 if t < 3.5 else 0.75)) % 1.0
        for row in range(1, 11):
            depth = ((row - scroll) / 10.0) ** 1.85
            gy = int(horizon_y + depth * (h - horizon_y))
            if horizon_y < gy < h:
                c.create_line(0, gy, w, gy, fill=hex_lerp("#220b42", "#9e2e70" if battle_tint else "#7932d6", depth), width=1)

        for st in self.stars:
            st["dist"] += st["speed"] * warp_mul * 0.024
            if st["dist"] > 1.28:
                st["dist"] = 0.025
                st["ang"] = random.uniform(0.0, math.pi * 2.0)
            d1 = st["dist"]
            d0 = max(0.01, d1 - (0.12 if warp_mul > 1.2 else 0.028))
            rad_max = max(w, h) * 0.66
            x0 = cx + math.cos(st["ang"]) * d0 * rad_max
            y0 = (cy - 30) + math.sin(st["ang"]) * d0 * rad_max * 0.70
            x1 = cx + math.cos(st["ang"]) * d1 * rad_max
            y1 = (cy - 30) + math.sin(st["ang"]) * d1 * rad_max * 0.70
            c.create_line(x0, y0, x1, y1, fill=st["col"], width=st["w"])

    def _draw_wire_hexagon(self, c, cx: int, cy: int, radius: float, rot_rad: float, color: str, width: int = 2):
        pts = []
        for i in range(6):
            a = rot_rad + i * (math.pi / 3.0)
            pts.extend([cx + math.cos(a) * radius, cy + math.sin(a) * radius])
        c.create_polygon(pts, fill="", outline=color, width=width)

    def _draw_hp_bar(self, c, x1: int, y1: int, bar_w: int, name: str, hp: float, max_hp: float, bar_col: str, align_right: bool = False):
        bar_h = 18
        ratio = max(0.0, min(1.0, hp / max(1.0, max_hp)))
        c.create_rectangle(x1, y1, x1 + bar_w, y1 + bar_h, fill="#120722", outline=bar_col, width=2)
        fw = int((bar_w - 4) * ratio)
        if fw > 1:
            if align_right:
                c.create_rectangle(x1 + bar_w - 2 - fw, y1 + 2, x1 + bar_w - 2, y1 + bar_h - 2, fill=bar_col, outline="")
            else:
                c.create_rectangle(x1 + 2, y1 + 2, x1 + 2 + fw, y1 + bar_h - 2, fill=bar_col, outline="")
        hp_txt = f"{int(round(hp))}/{int(max_hp)} ❤"
        if align_right:
            c.create_text(x1 + bar_w, y1 - 12, text=name, fill="#ffffff", font=("Segoe UI", 11, "bold"), anchor="e")
            c.create_text(x1, y1 - 12, text=hp_txt, fill=bar_col, font=("Segoe UI", 10, "bold"), anchor="w")
        else:
            c.create_text(x1, y1 - 12, text=name, fill="#ffffff", font=("Segoe UI", 11, "bold"), anchor="w")
            c.create_text(x1 + bar_w, y1 - 12, text=hp_txt, fill=bar_col, font=("Segoe UI", 10, "bold"), anchor="e")

    def _draw_progress_hud(self, c, w: int, h: int, cx: int, t: float, status_text: str = ""):
        target_dur = 5.20 if self.mode == "6s" else 28.0
        prog = min(1.0, t / target_dur)
        bar_w = min(660, w - 120)
        bx1 = cx - bar_w // 2
        by1 = h - 54
        bx2 = cx + bar_w // 2
        by2 = h - 42

        c.create_rectangle(bx1, by1, bx2, by2, fill="#140826", outline="#5a26a3", width=1)
        fill_w = int((bar_w - 4) * prog)
        if fill_w > 2:
            c.create_rectangle(bx1 + 2, by1 + 2, bx1 + 2 + fill_w, by2 - 2, fill=hex_lerp(ACCENT, GREEN, prog), outline="")
            c.create_oval(bx1 + fill_w - 4, by1 - 2, bx1 + fill_w + 8, by2 + 2, fill="#ffffff", outline=CYAN, width=1)

        # Clean: NUR die Prozentzahl ueber dem Ladebalken (kein Akt-Text, keine Sekunden!)
        pct = int(prog * 100)
        c.create_text(cx, by1 - 14, text=f"{pct}%", fill=GREEN if pct >= 95 else "#eef4ff", font=("Segoe UI", 11, "bold"))

        min_skip = 0.8 if self.mode == "6s" else 1.5
        if t >= min_skip:
            c.create_text(w - 18, h - 16, text="ESC oder Doppelklick zum Ueberspringen", fill="#735c9e", font=("Segoe UI", 8), anchor="e")
        c.create_text(18, h - 16, text=f"PIX CLIENT {APP_VERSION.upper()}  •  THE NEXT GENERATION", fill="#5f4787", font=("Segoe UI", 8, "bold"), anchor="w")

    def _render_6s_intro(self, c, w: int, h: int, cx: int, cy: int, t: float, pname: str):
        """Schnelles 6-Sekunden Cyber-Intro ab dem 2. Start (mit sauberer Prozentanzeige)."""
        if t >= 5.25:
            open_p = ease_in_out_cubic((t - 5.25) / 0.75)
            if open_p >= 0.94:
                self.finish()
                return
            shutter_h = int((h * 0.52) * (1.0 - open_p))
            c.configure(bg=hex_lerp("#070312", "#170930", open_p))
            r_glow = int(65 + open_p * max(w, h) * 0.72)
            c.create_oval(cx - r_glow, cy - r_glow // 2, cx + r_glow, cy + r_glow // 2, outline=hex_lerp(MAGENTA, CYAN, open_p), width=4)
            c.create_oval(cx - int(r_glow * 0.6), cy - int(r_glow * 0.3), cx + int(r_glow * 0.6), cy + int(r_glow * 0.3), outline="#ffffff", width=2)
            c.create_rectangle(0, 0, w, shutter_h, fill="#080314", outline="")
            c.create_line(0, shutter_h, w, shutter_h, fill=MAGENTA, width=3)
            c.create_rectangle(0, h - shutter_h, w, h, fill="#080314", outline="")
            c.create_line(0, h - shutter_h, w, h - shutter_h, fill=CYAN, width=3)
            c.create_text(cx, cy, text=f"WILLKOMMEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 26, "bold"))
            return

        c.configure(bg="#060210")
        self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=1.8 if t < 1.4 else 0.48)

        if t < 1.4:
            p1 = t / 1.4
            core_r = int(14 + p1 * 58 + math.sin(t * 22.0) * 5)
            c.create_oval(cx - core_r * 2, cy - core_r * 2, cx + core_r * 2, cy + core_r * 2, outline=ACCENT, width=2)
            c.create_oval(cx - core_r, cy - core_r, cx + core_r, cy + core_r, fill=hex_lerp("#3d1280", MAGENTA, p1), outline="#ffffff", width=2)
            orbit_r = (1.0 - ease_in_out_cubic(p1)) * 310.0 + 20.0
            for orb in self.orbs:
                ang = orb["ang"] + t * (3.2 + p1 * 4.0)
                ox = cx + math.cos(ang) * orbit_r
                oy = cy + math.sin(ang) * orbit_r * 0.65
                s = orb["size"]
                c.create_line(cx, cy, ox, oy, fill="#4c1b8f", width=1)
                c.create_rectangle(ox - s, oy - s, ox + s, oy + s, fill=orb["col"], outline="#ffffff", width=1)
            c.create_text(cx, cy + 165, text=f"STARTE PIX CLIENT {APP_VERSION.upper()}...", fill=CYAN, font=("Segoe UI", 12, "bold"))
        else:
            since_hit = t - 1.4
            if since_hit < 0.7:
                fp = since_hit / 0.7
                fr = int(40 + fp * max(w, h) * 0.72)
                c.create_oval(cx - fr, cy - fr, cx + fr, cy + fr, outline=hex_lerp("#ffffff", MAGENTA, fp), width=max(1, int(8 * (1.0 - fp))))
                fr2 = int(20 + fp * max(w, h) * 0.52)
                c.create_oval(cx - fr2, cy - fr2, cx + fr2, cy + fr2, outline=hex_lerp(CYAN, "#220a44", fp), width=max(1, int(5 * (1.0 - fp))))

            split_p = ease_in_out_cubic((t - 3.15) / 0.75) if t >= 3.15 else 0.0
            logo_cx = int(cx - split_p * 195)
            logo_cy = int(cy - 68)

            for r_rad, spd, col in ((146, 1.8, MAGENTA), (164, -1.3, CYAN)):
                ang_deg = (t * spd * 60.0) % 360.0
                c.create_arc(logo_cx - r_rad, logo_cy - r_rad, logo_cx + r_rad, logo_cy + r_rad, start=ang_deg, extent=110, style="arc", outline=col, width=3)
                c.create_arc(logo_cx - r_rad, logo_cy - r_rad, logo_cx + r_rad, logo_cy + r_rad, start=ang_deg + 180, extent=90, style="arc", outline=ACCENT, width=2)

            if self.logo_frames:
                pop_p = min(1.0, since_hit / 0.45)
                idx = min(len(self.logo_frames) - 1, int(pop_p * (len(self.logo_frames) - 1)))
                c.create_image(logo_cx, logo_cy, image=self.logo_frames[idx])

            if 0.4 <= since_hit <= 1.35:
                sp = (since_hit - 0.4) / 0.95
                ly = int((logo_cy - 118) + sp * 236)
                c.create_line(logo_cx - 122, ly, logo_cx + 122, ly, fill=CYAN, width=3)
                c.create_line(logo_cx - 118, ly, logo_cx + 118, ly, fill="#ffffff", width=1)

            title_y = logo_cy + 148
            c.create_text(logo_cx + 2, title_y + 2, text=f"PIX CLIENT {APP_VERSION}", fill="#541299", font=("Segoe UI", 34, "bold"))
            c.create_text(logo_cx, title_y, text=f"PIX CLIENT {APP_VERSION}", fill="#ffffff", font=("Segoe UI", 34, "bold"))
            if since_hit >= 0.35:
                c.create_text(logo_cx, title_y + 34, text=f"THE NEXT GENERATION  •  v1.8 – v2.3", fill=CYAN, font=("Segoe UI", 11, "bold"))

            if split_p > 0.08:
                skin_cx = int(cx + 225)
                skin_cy = int(cy - 30)
                prx = int(95 * split_p)
                pry = int(22 * split_p)
                c.create_oval(skin_cx - prx, skin_cy + 110 - pry, skin_cx + prx, skin_cy + 110 + pry, outline=CYAN, width=2)
                c.create_oval(skin_cx - int(prx * 0.65), skin_cy + 110 - int(pry * 0.65), skin_cx + int(prx * 0.65), skin_cy + 110 + int(pry * 0.65), fill="#170933", outline=MAGENTA, width=2)

                if HAS_PIL and self.app.renderer_3d is not None:
                    spin_yaw = -160.0 + split_p * 135.0 + (t - 3.15) * 45.0
                    fr = self.app.renderer_3d.render_frame(
                        pose="lunging",
                        t=t * 5.2,
                        width=250,
                        height=260,
                        cam_yaw_deg=spin_yaw,
                        cam_pitch_deg=11.0,
                    )
                    self.skin_photo_ref = ImageTk.PhotoImage(fr)
                    c.create_image(skin_cx, skin_cy, image=self.skin_photo_ref)

                nw = max(100, min(230, len(pname) * 9 + 30))
                c.create_rectangle(skin_cx - nw // 2, skin_cy - 146, skin_cx + nw // 2, skin_cy - 122, fill="#15082b", outline=MAGENTA, width=1)
                c.create_text(skin_cx, skin_cy - 134, text=pname, fill="#ffffff", font=("Segoe UI", 10, "bold"))

                checks = [
                    (3.40, "✔  TRUE 3D SKIN ENGINE", GREEN),
                    (3.90, "✔  FABRIC LOADER & API", CYAN),
                    (4.40, "✔  ANTI-TIMER-KICK & PROFI PVP", MAGENTA),
                ]
                by = title_y + 68
                for threshold, label, col in checks:
                    if t >= threshold:
                        c.create_rectangle(logo_cx - 155, by - 12, logo_cx + 155, by + 12, fill="#160a2c", outline=col, width=1)
                        c.create_text(logo_cx, by, text=label, fill=col, font=("Segoe UI", 9, "bold"))
                    by += 30

        self._draw_progress_hud(c, w, h, cx, t)

    def _render_battle_act(self, c, w: int, h: int, cx: int, cy: int, t: float, s5: float, pname: str):
        """
        Akt 5 (10.0 Sekunden: t = 17.5s -> 27.5s):
        Dein echter 3D-Skin kaempft in einer Neon-Arena gegen SHADOW_BOSS und gewinnt!
        """
        victory_phase = s5 >= 7.2
        self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.55 if not victory_phase else 0.8, battle_tint=(not victory_phase))

        # Camera-Shake bei Treffern!
        shake_x = 0
        shake_y = 0
        for hit_t, mag in ((1.65, 11), (2.45, 9), (3.45, 8), (4.65, 13), (5.55, 16)):
            dt_h = s5 - hit_t
            if 0.0 <= dt_h < 0.35:
                decay = 1.0 - (dt_h / 0.35)
                shake_x += int(math.sin(dt_h * 75.0) * mag * decay)
                shake_y += int(math.cos(dt_h * 62.0) * (mag * 0.6) * decay)

        arena_y = cy + 124 + shake_y
        # Leuchtender Kampf-Ring am Boden
        ring_col = GREEN if victory_phase else (GOLD if s5 >= 5.5 else MAGENTA)
        c.create_oval(cx - 340 + shake_x, arena_y - 46, cx + 340 + shake_x, arena_y + 46, fill="#110524", outline=ring_col, width=3)
        c.create_oval(cx - 250 + shake_x, arena_y - 30, cx + 250 + shake_x, arena_y + 30, outline=CYAN if victory_phase else RED, width=2)

        # HP-Verlauf (glatt interpoliert an den Treffer-Zeitpunkten)
        hero_hp = 20.0
        if s5 >= 3.45:
            hero_hp = 17.0
        if s5 >= 7.2:
            hero_hp = 20.0  # Auto-Heal / Sieg-Regeneration!

        enemy_hp = 20.0
        if s5 >= 5.55:
            enemy_hp = 0.0
        elif s5 >= 4.65:
            enemy_hp = 6.0
        elif s5 >= 2.45:
            enemy_hp = 12.0
        elif s5 >= 1.65:
            enemy_hp = 16.0

        # Oben: Kampf-HUD (2 HP-Balken + VS-Emblem)
        hud_y = 58
        bar_w = min(310, int(w * 0.28))
        self._draw_hp_bar(c, cx - bar_w - 64, hud_y, bar_w, f"★ {pname}", hero_hp, 20.0, GREEN if hero_hp > 10 else GOLD, align_right=False)
        self._draw_hp_bar(c, cx + 64, hud_y, bar_w, "SHADOW_BOSS", enemy_hp, 20.0, RED, align_right=True)

        # Mittiges VS / SIEG Badge
        badge_bg = "#133022" if victory_phase else "#2c0b24"
        badge_ol = GREEN if victory_phase else GOLD
        c.create_oval(cx - 32, hud_y - 18, cx + 32, hud_y + 32, fill=badge_bg, outline=badge_ol, width=2)
        c.create_text(cx, hud_y + 7, text="WIN!" if victory_phase else "VS", fill=GREEN if victory_phase else GOLD, font=("Segoe UI", 14, "bold"))

        # Berechne Positionen, Posen, Hit-Flash & Sprung fuer Hero & Enemy
        hero_x = float(cx - 145)
        hero_y = float(cy - 10)
        hero_pose = "lunging"
        hero_yaw = 58.0
        hero_flash = False

        enemy_x = float(cx + 145)
        enemy_y = float(cy - 10)
        enemy_pose = "lunging"
        enemy_yaw = -58.0
        enemy_flash = False
        enemy_tilt = 0.0
        enemy_visible = True

        banner_text = ""
        banner_col = CYAN
        popups = []

        if s5 < 1.4:
            # Intro-Anlauf aufeinander zu
            p = ease_in_out_cubic(s5 / 1.4)
            hero_x = (cx - 410) + p * 265
            enemy_x = (cx + 410) - p * 265
            hero_pose = "marching"
            enemy_pose = "marching"
            banner_text = "⚠  GEGNER ENTDECKT — PROFI SELF-FIGHTING AKTIVIERT!"
            banner_col = RED
        elif s5 < 3.0:
            # Hero landet erste 2 Schwert-Treffer!
            dash = math.sin(min(1.0, (s5 - 1.4) / 0.5) * math.pi) * 48.0
            hero_x = (cx - 140) + dash
            hero_pose = "lunging"
            if 1.65 <= s5 < 2.05:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 140) + ((s5 - 1.65) / 0.4) * 55
                popups.append((enemy_x, enemy_y - 110 - (s5 - 1.65) * 90, "-4.0 HIT!", CYAN))
            elif 2.45 <= s5 < 2.85:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 150) + ((s5 - 2.45) / 0.4) * 60
                popups.append((enemy_x, enemy_y - 110 - (s5 - 2.45) * 90, "-4.0 COMBO!", MAGENTA))
            else:
                enemy_x = cx + 145
                enemy_pose = "lunging"
            banner_text = "⚡  PROFI COMBO-LOCK  •  W-TAP SPRINT-RESET"
            banner_col = CYAN
        elif s5 < 4.2:
            # Gegner-Konter (kurzer Treffer auf Hero), dann sofort Konter-Vorbereitung!
            p_c = (s5 - 3.0) / 1.2
            enemy_x = (cx + 145) - math.sin(min(1.0, p_c * 1.6) * math.pi) * 55
            enemy_pose = "lunging"
            if 3.45 <= s5 < 3.80:
                hero_flash = True
                hero_pose = "hurt"
                hero_x = (cx - 145) - ((s5 - 3.45) / 0.35) * 38
                popups.append((hero_x, hero_y - 110 - (s5 - 3.45) * 80, "-3.0", RED))
            else:
                hero_x = cx - 145
                hero_pose = "lunging"
            banner_text = "🛡  COUNTER-STRAFE & CRIT-CHAIN VORBEREITET!"
            banner_col = GOLD
        elif s5 < 6.0:
            # EPIK CRIT-SPRUNG & FINISHER K.O.!
            sub = s5 - 4.2
            # Hero macht 2 hohe Crit-Spruenge Richtung Gegner
            jump1 = math.sin(min(1.0, sub / 0.85) * math.pi) * 74.0 if sub < 0.85 else 0.0
            jump2 = math.sin(min(1.0, max(0.0, sub - 0.85) / 0.85) * math.pi) * 92.0 if sub >= 0.85 else 0.0
            hero_y = (cy - 10) - max(jump1, jump2)
            hero_x = (cx - 145) + min(1.0, sub / 1.4) * 90
            hero_pose = "lunging"

            if 4.65 <= s5 < 5.15:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 145) + ((s5 - 4.65) / 0.5) * 65
                popups.append((enemy_x, enemy_y - 115 - (s5 - 4.65) * 100, "-6.0 CRIT!!", GOLD))
            elif s5 >= 5.55:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 165) + ((s5 - 5.55) / 0.45) * 85
                enemy_y = (cy - 10) - math.sin(min(1.0, (s5 - 5.55) / 0.45) * math.pi) * 40
                popups.append((enemy_x, enemy_y - 125 - (s5 - 5.55) * 110, "★ -6.0 K.O.!! ★", GREEN))
            else:
                enemy_x = cx + 150
                enemy_pose = "hurt" if s5 >= 4.65 else "lunging"

            # Elektrische Crit-Slash-Boegen beim Finisher!
            if 4.60 <= s5 <= 5.95:
                sl = ((s5 * 290.0) % 130.0) - 55.0
                c.create_arc(enemy_x - 120, enemy_y - 110, enemy_x + 120, enemy_y + 110, start=sl, extent=68, style="arc", outline=GOLD, width=5)
                c.create_arc(enemy_x - 100, enemy_y - 95, enemy_x + 100, enemy_y + 95, start=sl + 18, extent=55, style="arc", outline=CYAN, width=3)
            banner_text = "💥  PROFI FALL-CRIT FINISHER!"
            banner_col = GOLD
        elif s5 < 7.2:
            # Minecraft Death-Tilt + Explosion in rote/violette Pixel & gruene XP-Orbs!
            dp = (s5 - 6.0) / 1.2
            hero_x = (cx - 55) + dp * 55  # Hero gleitet langsam in die Mitte
            hero_pose = "victory"
            hero_yaw = 58.0 - dp * 78.0
            if dp < 0.62:
                enemy_x = cx + 235
                enemy_pose = "hurt"
                enemy_flash = True
                enemy_tilt = -(dp / 0.62) * 88.0
            else:
                enemy_visible = False

            # Explosions-Funken & fliegende XP-Orbs ab dp >= 0.35
            if dp >= 0.25:
                ep = (dp - 0.25) / 0.75
                ex0, ey0 = cx + 235, cy + 10
                for spk in self.death_sparks:
                    if spk["is_xp"]:
                        # Gruene XP-Orbs fliegen direkt zum Hero!
                        px = ex0 + (hero_x - ex0) * ease_in_out_cubic(ep) + spk["vx"] * 0.18 * math.sin(ep * math.pi)
                        py = ey0 + (hero_y - ey0) * ease_in_out_cubic(ep) + spk["vy"] * 0.18 * math.sin(ep * math.pi)
                        s = spk["size"]
                        c.create_oval(px - s, py - s, px + s, py + s, fill=GREEN, outline="#ffffff", width=1)
                    else:
                        px = ex0 + spk["vx"] * ep
                        py = ey0 + spk["vy"] * ep + 190.0 * (ep * ep)
                        s = max(2, int(spk["size"] * (1.0 - ep * 0.6)))
                        c.create_rectangle(px - s, py - s, px + s, py + s, fill=spk["col"], outline="")
            banner_text = "☠  SHADOW_BOSS BESIEGT!"
            banner_col = GREEN
        else:
            # 7.2s -> 10.0s: TRIUMPHALER SIEG! Hero im Zentrum in Victory-Pose + Konfetti + Gold-Portal!
            vp = s5 - 7.2
            enemy_visible = False
            hero_x = float(cx)
            hero_y = float(cy - 8)
            hero_pose = "victory"
            hero_yaw = -20.0 + math.sin(vp * 2.2) * 35.0

            # Strahlende Sieges-Ringe hinter dem Hero
            for rr, col in ((135, GOLD), (162, GREEN), (190, CYAN)):
                ang = (t * 85.0) % 360.0
                c.create_arc(cx - rr, cy - rr, cx + rr, cy + rr, start=ang, extent=110, style="arc", outline=col, width=3)
                c.create_arc(cx - rr, cy - rr, cx + rr, cy + rr, start=ang + 180, extent=90, style="arc", outline=MAGENTA, width=2)

            # Fallendes Neon-Konfetti
            for cf in self.confetti:
                cy_cf = (cf["y0"] + vp * cf["vy"]) % (h + 40) - 20
                cx_cf = cf["x_frac"] * w + math.sin(vp * 3.5 + cf["phase"]) * cf["sway"]
                sz = cf["size"]
                c.create_rectangle(cx_cf - sz, cy_cf - sz // 2, cx_cf + sz, cy_cf + sz // 2, fill=cf["col"], outline="")

            banner_text = f"★  SIEG!  {pname.upper()} GEWINNT DAS DUELL!  ★"
            banner_col = GREEN

        # Schatten unter den beiden Figuren
        c.create_oval(hero_x - 42 + shake_x, arena_y - 10, hero_x + 42 + shake_x, arena_y + 10, fill="#06020e", outline="")
        if enemy_visible:
            c.create_oval(enemy_x - 42 + shake_x, arena_y - 10, enemy_x + 42 + shake_x, arena_y + 10, fill="#06020e", outline="")

        # Echte 3D-Renders beider Kaempfer!
        if HAS_PIL and self.app.renderer_3d is not None:
            h_img = self.app.renderer_3d.render_frame(
                pose=hero_pose,
                t=t * (6.2 if hero_pose == "lunging" else 4.2),
                width=235,
                height=245,
                cam_yaw_deg=hero_yaw,
                cam_pitch_deg=10.0,
                red_flash=hero_flash,
            )
            self.skin_photo_ref = ImageTk.PhotoImage(h_img)
            c.create_image(int(hero_x) + shake_x, int(hero_y) + shake_y, image=self.skin_photo_ref)

        if enemy_visible and HAS_PIL and self.enemy_renderer is not None:
            e_img = self.enemy_renderer.render_frame(
                pose=enemy_pose,
                t=t * 5.4 + 1.2,
                width=235,
                height=245,
                cam_yaw_deg=enemy_yaw,
                cam_pitch_deg=10.0,
                red_flash=enemy_flash,
                fall_tilt_deg=enemy_tilt,
            )
            self.enemy_photo_ref = ImageTk.PhotoImage(e_img)
            c.create_image(int(enemy_x) + shake_x, int(enemy_y) + shake_y, image=self.enemy_photo_ref)

        # Schwebende Schadens-Popups (-4.0 HIT!, -6.0 CRIT!!, K.O.!!)
        for px, py, ptxt, pcol in popups:
            c.create_text(int(px) + 2, int(py) + 2, text=ptxt, fill="#1a0414", font=("Segoe UI", 16, "bold"))
            c.create_text(int(px), int(py), text=ptxt, fill=pcol, font=("Segoe UI", 16, "bold"))

        # Grosses Kampf-/Sieges-Banner unten ueber der Progress-Leiste
        if banner_text:
            by = arena_y + 62
            bw = min(680, w - 80)
            c.create_rectangle(cx - bw // 2, by - 18, cx + bw // 2, by + 18, fill="#120624", outline=banner_col, width=2)
            c.create_text(cx, by, text=banner_text, fill=banner_col, font=("Segoe UI", 13 if victory_phase else 11, "bold"))

        hud_msg = "AKT 5/5  •  SIEG! DU HAST DEN BOSS BESIEGT!" if victory_phase else "AKT 5/5  •  3D PVP BOSS-KAMPF: DEIN SKIN vs. SHADOW_BOSS"
        self._draw_progress_hud(c, w, h, cx, t, hud_msg)

    def _render(self, t: float):
        c = self.canvas
        w = max(720, c.winfo_width())
        h = max(460, c.winfo_height())
        cx, cy = w // 2, h // 2
        pname = self.app.player_name_var.get().strip() or "Spieler"
        c.delete("all")

        if self.mode == "6s":
            self._render_6s_intro(c, w, h, cx, cy, t, pname)
            return

        # ==============================================================
        # AKT 6 (27.5s -> 30.0s): HYPER-IGNITION & CYBER-SHUTTER REVEAL
        # ==============================================================
        if t >= 27.5:
            sub = t - 27.5
            if sub < 1.3:
                p6 = sub / 1.3
                self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=1.9)
                r1 = int(50 + p6 * max(w, h) * 0.65)
                r2 = int(20 + p6 * max(w, h) * 0.45)
                c.create_oval(cx - r1, cy - r1 // 2, cx + r1, cy + r1 // 2, outline=hex_lerp(MAGENTA, CYAN, p6), width=4)
                c.create_oval(cx - r2, cy - r2 // 2, cx + r2, cy + r2 // 2, outline="#ffffff", width=2)
                c.create_text(cx + 3, cy - 22 + 3, text=f"WILLKOMMEN, {pname.upper()}!", fill="#4c118f", font=("Segoe UI", 30, "bold"))
                c.create_text(cx, cy - 22, text=f"WILLKOMMEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 30, "bold"))
                c.create_text(cx, cy + 28, text=f"PIX CLIENT {APP_VERSION.upper()}  •  CHAMPION BEREIT ZUM SPIELEN", fill=GREEN, font=("Segoe UI", 12, "bold"))
                self._draw_progress_hud(c, w, h, cx, t, "STARTE PIX CLIENT OBERFLAECHE...")
            else:
                open_p = ease_in_out_cubic((sub - 1.3) / 1.2)
                if open_p >= 0.94:
                    self.finish()
                    return
                shutter_h = int((h * 0.52) * (1.0 - open_p))
                c.configure(bg=hex_lerp("#070312", "#170930", open_p))
                rg = int(80 + open_p * max(w, h) * 0.72)
                c.create_oval(cx - rg, cy - rg // 2, cx + rg, cy + rg // 2, outline=hex_lerp(CYAN, GREEN, open_p), width=4)
                c.create_rectangle(0, 0, w, shutter_h, fill="#080314", outline="")
                c.create_line(0, shutter_h, w, shutter_h, fill=MAGENTA, width=3)
                c.create_rectangle(0, h - shutter_h, w, h, fill="#080314", outline="")
                c.create_line(0, h - shutter_h, w, h - shutter_h, fill=CYAN, width=3)
                c.create_text(cx, cy, text=f"WILLKOMMEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 26, "bold"))
            return

        c.configure(bg="#060210")

        # ==============================================================
        # AKT 1 (0.0s -> 3.5s): DEEP SPACE WARP & PLASMA-REAKTOR-AUFLADUNG
        # ==============================================================
        if t < 3.5:
            p1 = t / 3.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=1.5 + p1 * 1.4)

            hex_r1 = 230.0 - ease_in_out_cubic(p1) * 115.0
            hex_r2 = 175.0 - ease_in_out_cubic(p1) * 85.0
            self._draw_wire_hexagon(c, cx, cy - 20, hex_r1, t * 0.9, ACCENT, width=2)
            self._draw_wire_hexagon(c, cx, cy - 20, hex_r2, -t * 1.3, CYAN, width=2)

            core_r = int(16 + p1 * 64 + math.sin(t * 24.0) * 5)
            c.create_oval(cx - core_r * 2, cy - 20 - core_r * 2, cx + core_r * 2, cy - 20 + core_r * 2, outline=MAGENTA, width=2)
            c.create_oval(cx - core_r, cy - 20 - core_r, cx + core_r, cy - 20 + core_r, fill=hex_lerp("#3d1280", MAGENTA, p1), outline="#ffffff", width=2)

            orbit_r = (1.0 - ease_in_out_cubic(p1)) * 340.0 + 22.0
            for orb in self.orbs:
                ang = orb["ang"] + t * (2.6 + p1 * 4.5)
                ox = cx + math.cos(ang) * orbit_r
                oy = (cy - 20) + math.sin(ang) * orbit_r * 0.62
                s = orb["size"]
                c.create_line(cx, cy - 20, ox, oy, fill="#4e1d91", width=1)
                c.create_rectangle(ox - s, oy - s, ox + s, oy + s, fill=orb["col"], outline="#ffffff", width=1)

            full_msg = f"VERIFIZIERE SPIELER-ACCOUNT: {pname}" if t >= 1.5 else "INITIALISIERE PIX CLIENT CORE..."
            chars = max(1, int(((t % 1.5) / 1.1) * len(full_msg))) if t < 2.8 else len(full_msg)
            c.create_text(cx, cy + 165, text=full_msg[:chars] + ("_" if int(t * 8) % 2 == 0 else ""), fill=CYAN, font=("Segoe UI", 13, "bold"))
            self._draw_progress_hud(c, w, h, cx, t, "AKT 1/5  •  HYPERSPACE REAKTOR-ZUENDUNG...")
            return

        # ==============================================================
        # AKT 2 (3.5s -> 7.5s): SUPERNOVA IMPACT + NEON LOGO + LASER-SCAN
        # ==============================================================
        if t < 7.5:
            s2 = t - 3.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.55)

            shake_x = int(math.sin(s2 * 65.0) * 10 * max(0.0, 1.0 - s2 / 0.45))
            shake_y = int(math.cos(s2 * 52.0) * 7 * max(0.0, 1.0 - s2 / 0.45))
            lcx = cx + shake_x
            lcy = (cy - 68) + shake_y

            if s2 < 1.0:
                fp = s2 / 1.0
                for mult, col, wd in ((0.85, "#ffffff", 8), (0.65, MAGENTA, 6), (0.45, CYAN, 4)):
                    fr = int(30 + fp * max(w, h) * mult)
                    c.create_oval(lcx - fr, lcy - fr, lcx + fr, lcy + fr, outline=hex_lerp(col, "#180633", fp), width=max(1, int(wd * (1.0 - fp))))

            for r_rad, spd, col in ((146, 1.9, MAGENTA), (166, -1.4, CYAN), (186, 0.9, ACCENT)):
                ang_deg = (t * spd * 60.0) % 360.0
                c.create_arc(lcx - r_rad, lcy - r_rad, lcx + r_rad, lcy + r_rad, start=ang_deg, extent=110, style="arc", outline=col, width=3)
                c.create_arc(lcx - r_rad, lcy - r_rad, lcx + r_rad, lcy + r_rad, start=ang_deg + 180, extent=85, style="arc", outline=col, width=2)

            if self.logo_frames:
                pop_p = min(1.0, s2 / 0.55)
                idx = min(len(self.logo_frames) - 1, int(pop_p * (len(self.logo_frames) - 1)))
                c.create_image(lcx, lcy, image=self.logo_frames[idx])

            if 0.7 <= s2 <= 3.3:
                if s2 <= 2.0:
                    sp = (s2 - 0.7) / 1.3
                    lcol = CYAN
                else:
                    sp = 1.0 - ((s2 - 2.0) / 1.3)
                    lcol = MAGENTA
                ly = int((lcy - 118) + sp * 236)
                c.create_line(lcx - 130, ly, lcx + 130, ly, fill=lcol, width=4)
                c.create_line(lcx - 124, ly, lcx + 124, ly, fill="#ffffff", width=1)

            ty = lcy + 154
            c.create_text(lcx + 3, ty + 3, text=f"PIX CLIENT {APP_VERSION}", fill="#4f1296", font=("Segoe UI", 36, "bold"))
            c.create_text(lcx, ty, text=f"PIX CLIENT {APP_VERSION}", fill="#ffffff", font=("Segoe UI", 36, "bold"))
            if s2 >= 0.55:
                c.create_text(lcx, ty + 38, text="THE NEXT GENERATION  •  ALL-IN-ONE MINECRAFT ENGINE", fill=CYAN, font=("Segoe UI", 11, "bold"))
            if s2 >= 1.4:
                c.create_rectangle(lcx - 140, ty + 56, lcx + 140, ty + 82, fill="#15082c", outline=MAGENTA, width=1)
                c.create_text(lcx, ty + 69, text=f"ANGEMELDET ALS: {pname}", fill="#f5e6ff", font=("Segoe UI", 10, "bold"))

            self._draw_progress_hud(c, w, h, cx, t, "AKT 2/5  •  SCANNED PIX CLIENT ENGINE & ARTWORK...")
            return

        # ==============================================================
        # AKT 3 (7.5s -> 13.5s): LIVE 3D SKIN HOLOGRAM SHOWCASE (3 POSEN!)
        # ==============================================================
        if t < 13.5:
            s3 = t - 7.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.38)

            split_p = ease_in_out_cubic(min(1.0, s3 / 0.85))
            left_x = int(cx - split_p * 235)
            right_x = int(cx + 225)
            logo_y = int(cy - 125)

            if self.logo_frames:
                logo_idx = min(len(self.logo_frames) - 1, 8)
                c.create_image(left_x, logo_y, image=self.logo_frames[logo_idx])
            c.create_text(left_x, logo_y + 112, text=f"PIX CLIENT {APP_VERSION}", fill="#ffffff", font=("Segoe UI", 22, "bold"))
            c.create_text(left_x, logo_y + 136, text="NEXT-GEN FEATURE SUITE", fill=CYAN, font=("Segoe UI", 9, "bold"))

            features = [
                (0.7, "✦  PROFI SELF-FIGHTING & 1v1 COMBO-LOCK", MAGENTA),
                (1.5, "✦  SQUAD-HUNT 360° (2–5+ SPIELER)", CYAN),
                (2.3, "✦  ANTI-TIMER-KICK & FPS-BOOST ENGINE", GREEN),
                (3.1, "✦  FABRIC LOADER & API FEST INTEGRIERT", GOLD),
            ]
            fy = logo_y + 168
            for delay, label, col in features:
                if s3 >= delay:
                    slide = ease_in_out_cubic(min(1.0, (s3 - delay) / 0.45))
                    fx = int(left_x - (1.0 - slide) * 140)
                    c.create_rectangle(fx - 195, fy - 14, fx + 195, fy + 14, fill="#160a2e", outline=col, width=1)
                    c.create_rectangle(fx - 195, fy - 14, fx - 189, fy + 14, fill=col, outline="")
                    c.create_text(fx + 4, fy, text=label, fill="#f3e8ff", font=("Segoe UI", 9, "bold"))
                fy += 36

            skin_cy = int(cy - 22)
            ped_y = skin_cy + 126

            if s3 < 1.15:
                bp = s3 / 1.15
                bw = int(80 * (1.0 - abs(bp - 0.5) * 1.4))
                c.create_rectangle(right_x - bw, 0, right_x + bw, ped_y, fill="#220c4a", outline="")
                c.create_line(right_x - bw, 0, right_x - bw, ped_y, fill=CYAN, width=2)
                c.create_line(right_x + bw, 0, right_x + bw, ped_y, fill=MAGENTA, width=2)

            prx = int(112 * split_p)
            pry = int(26 * split_p)
            c.create_oval(right_x - prx, ped_y - pry, right_x + prx, ped_y + pry, outline=CYAN, width=2)
            c.create_oval(right_x - int(prx * 0.68), ped_y - int(pry * 0.68), right_x + int(prx * 0.68), ped_y + int(pry * 0.68), fill="#180936", outline=MAGENTA, width=2)
            for off in (0.0, math.pi):
                a = t * 2.2 + off
                ox = right_x + math.cos(a) * prx
                oy = ped_y + math.sin(a) * pry
                c.create_oval(ox - 5, oy - 5, ox + 5, oy + 5, fill="#ffffff", outline=MAGENTA, width=1)

            if s3 < 2.1:
                cur_pose = "marching"
                pose_badge = "3D SHOWCASE: LAUFEN & MOVEMENT"
                pose_col = CYAN
                spin_yaw = -110.0 + (s3 / 2.1) * 85.0
                pose_speed = 5.6
            elif s3 < 4.2:
                cur_pose = "lunging"
                pose_badge = "3D SHOWCASE: PROFI KAMPF-MODUS"
                pose_col = MAGENTA
                spin_yaw = -32.0 + math.sin((s3 - 2.1) * 1.6) * 26.0
                pose_speed = 6.2
                sl_ang = ((s3 * 220.0) % 120.0) - 40.0
                c.create_arc(right_x - 138, skin_cy - 110, right_x + 138, skin_cy + 110, start=sl_ang, extent=55, style="arc", outline=MAGENTA, width=4)
                c.create_arc(right_x - 122, skin_cy - 96, right_x + 122, skin_cy + 96, start=sl_ang + 15, extent=45, style="arc", outline=CYAN, width=2)
            else:
                cur_pose = "default"
                pose_badge = f"3D SKIN GELADEN: {pname}"
                pose_col = GREEN
                spin_yaw = -20.0 + (s3 - 4.2) * 195.0
                pose_speed = 2.5

            if HAS_PIL and self.app.renderer_3d is not None:
                fr = self.app.renderer_3d.render_frame(
                    pose=cur_pose,
                    t=t * pose_speed,
                    width=280,
                    height=290,
                    cam_yaw_deg=spin_yaw,
                    cam_pitch_deg=10.0,
                )
                self.skin_photo_ref = ImageTk.PhotoImage(fr)
                c.create_image(right_x, skin_cy, image=self.skin_photo_ref)

            nw = max(110, min(250, len(pname) * 9 + 34))
            c.create_rectangle(right_x - nw // 2, skin_cy - 166, right_x + nw // 2, skin_cy - 140, fill="#15082c", outline=MAGENTA, width=2)
            c.create_text(right_x, skin_cy - 153, text=pname, fill="#ffffff", font=("Segoe UI", 11, "bold"))

            c.create_rectangle(right_x - 145, ped_y + 34, right_x + 145, ped_y + 58, fill="#130726", outline=pose_col, width=1)
            c.create_text(right_x, ped_y + 46, text=pose_badge, fill=pose_col, font=("Segoe UI", 9, "bold"))

            self._draw_progress_hud(c, w, h, cx, t, f"AKT 3/5  •  {pose_badge}...")
            return

        # ==============================================================
        # AKT 4 (13.5s -> 17.5s): 6-VERSIONEN-MATRIX + NEON EQUALIZER + 3D HELD
        # ==============================================================
        if t < 17.5:
            s4 = t - 13.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.55)

            left_x = int(cx - 210)
            right_x = int(cx + 235)

            c.create_text(left_x, cy - 208, text="ALL-IN-ONE VERSION MATRIX", fill="#ffffff", font=("Segoe UI", 18, "bold"))
            c.create_text(left_x, cy - 184, text="VON PIXHACK v1.8 BIS PIX CLIENT v2.3 GHOST (26.3)", fill=CYAN, font=("Segoe UI", 9, "bold"))

            vy = cy - 152
            for idx, v in enumerate(VERSIONS):
                unlock_t = idx * 0.44
                ready = s4 >= unlock_t
                border_c = v["accent"] if ready else "#2c164f"
                bg_c = "#1b0d38" if ready else "#100622"
                c.create_rectangle(left_x - 220, vy - 15, left_x + 220, vy + 15, fill=bg_c, outline=border_c, width=2 if ready else 1)
                c.create_rectangle(left_x - 220, vy - 15, left_x - 213, vy + 15, fill=border_c, outline="")
                c.create_text(left_x - 200, vy, text=v["label"], fill="#ffffff" if ready else "#634f85", font=("Segoe UI", 9, "bold"), anchor="w")
                c.create_text(left_x + 76, vy, text=f"MC {v['mc']}", fill=v["accent"] if ready else "#513e70", font=("Segoe UI", 8, "bold"), anchor="w")
                status_mark = "✔ BEREIT" if ready else "•••"
                c.create_text(left_x + 208, vy, text=status_mark, fill=GREEN if ready else "#4b3969", font=("Segoe UI", 8, "bold"), anchor="e")
                vy += 38

            eq_y = cy + 148
            bar_count = 18
            total_eq_w = 410
            step_x = total_eq_w / bar_count
            eq_x0 = left_x - total_eq_w // 2
            for bi in range(bar_count):
                amp = 0.25 + 0.75 * abs(math.sin(t * 6.5 + bi * 0.55) * math.cos(t * 2.8 - bi * 0.25))
                bh = int(8 + amp * 34)
                bx = int(eq_x0 + bi * step_x)
                col = hex_lerp(ACCENT, CYAN, bi / max(1, bar_count - 1))
                c.create_rectangle(bx, eq_y - bh, bx + int(step_x - 6), eq_y, fill=col, outline="")

            skin_cy = int(cy - 18)
            ped_y = skin_cy + 126
            c.create_oval(right_x - 108, ped_y - 25, right_x + 108, ped_y + 25, outline=GREEN, width=2)
            c.create_oval(right_x - 74, ped_y - 16, right_x + 74, ped_y + 16, fill="#160830", outline=MAGENTA, width=2)
            if HAS_PIL and self.app.renderer_3d is not None:
                fr = self.app.renderer_3d.render_frame(
                    pose="lunging",
                    t=t * 4.5,
                    width=275,
                    height=285,
                    cam_yaw_deg=-26.0 + math.sin(s4 * 1.4) * 24.0,
                    cam_pitch_deg=10.0,
                )
                self.skin_photo_ref = ImageTk.PhotoImage(fr)
                c.create_image(right_x, skin_cy, image=self.skin_photo_ref)

            nw = max(110, min(250, len(pname) * 9 + 34))
            c.create_rectangle(right_x - nw // 2, skin_cy - 164, right_x + nw // 2, skin_cy - 138, fill="#15082c", outline=GREEN, width=2)
            c.create_text(right_x, skin_cy - 151, text=f"★ {pname}", fill="#ffffff", font=("Segoe UI", 11, "bold"))

            self._draw_progress_hud(c, w, h, cx, t, "AKT 4/5  •  VERIFIZIERE ALLE 6 PIX CLIENT VERSIONEN...")
            return

        # ==============================================================
        # AKT 5 (17.5s -> 27.5s): 3D PVP BOSS-KAMPF (DEIN SKIN GEWINNT!)
        # ==============================================================
        self._render_battle_act(c, w, h, cx, cy, t, t - 17.5, pname)


# ==============================================================================
# 3-SEKUNDEN CYBER SCHLIESS-ANIMATION (IN DEN EINSTELLUNGEN ABSCHALTBAR)
# ==============================================================================
class CinematicCloseOverlay:
    """
    3.0-Sekunden Cyber Power-Down Schliess-Animation beim Beenden von Pix Client v1:
      0.0s - 1.1s : Neon-Shutters fahren hinein, Energie-Partikel ziehen ins Zentrum, Logo + Ringe fahren herunter
      1.1s - 2.2s : Plasma-Kern komprimiert sich, "AUF WIEDERSEHEN, <Name>!" + Power-Down Balken (100% -> 0%)
      2.2s - 3.0s : Cyber-CRT Horizontal-Collapse zu leuchtender Linie -> Blitzpunkt -> Fenster schliesst sauber
    """
    DURATION = 3.0

    def __init__(self, app, on_done):
        self.app = app
        self.root = app.root
        self.on_done = on_done
        self.active = False
        self.start_t = 0.0
        self.overlay_frame = None
        self.canvas = None
        self.sparks = []
        self.logo_photo = None
        self._load_logo()

    def _load_logo(self):
        if not HAS_PIL:
            return
        p = resource_path("assets/intro_art.png")
        if not p.exists():
            return
        try:
            im = Image.open(p).convert("RGBA").resize((160, 160), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(im)
        except Exception:
            self.logo_photo = None

    def start(self):
        if self.active:
            return
        self.active = True
        self.start_t = time.perf_counter()

        self.sparks = [
            {
                "ang": (i / 36.0) * math.pi * 2.0 + random.uniform(-0.1, 0.1),
                "dist": random.uniform(0.35, 1.05),
                "size": random.choice([3, 4, 5]),
                "col": random.choice([CYAN, MAGENTA, ACCENT, "#ffffff"]),
            }
            for i in range(36)
        ]

        self.overlay_frame = tk.Frame(self.root, bg="#060210")
        self.overlay_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.overlay_frame.lift()

        self.canvas = tk.Canvas(self.overlay_frame, bg="#060210", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Button-1>", self._skip_now)
        self.root.bind("<Escape>", self._skip_now)
        try:
            self.root.update_idletasks()
        except Exception:
            pass
        self._tick()

    def _skip_now(self, _e=None):
        if self.active:
            self.finish()

    def finish(self):
        if not self.active:
            return
        self.active = False
        try:
            self.root.unbind("<Escape>")
        except Exception:
            pass
        if self.on_done:
            self.on_done()

    def _tick(self):
        if not self.active or self.canvas is None:
            return
        elapsed = time.perf_counter() - self.start_t
        if elapsed >= self.DURATION:
            self.finish()
            return
        try:
            self._render(elapsed)
        except Exception:
            self.finish()
            return
        if self.active and self.canvas is not None:
            self.root.after(26, self._tick)

    def _render(self, t: float):
        c = self.canvas
        w = max(600, c.winfo_width())
        h = max(400, c.winfo_height())
        cx, cy = w // 2, h // 2
        pname = self.app.player_name_var.get().strip() or "Spieler"
        c.delete("all")

        # Phase 3 (2.2s -> 3.0s): CRT Cyber-Collapse zu einer einzigen leuchtenden Linie -> Lichtpunkt
        if t >= 2.2:
            p3 = min(1.0, (t - 2.2) / 0.8)
            c.configure(bg="#030108")
            if p3 < 0.55:
                # Vertikales Zusammenziehen in eine scharfe Neon-Linie
                sub = p3 / 0.55
                band_h = max(2, int((h * 0.42) * (1.0 - ease_in_out_cubic(sub))))
                c.create_rectangle(0, cy - band_h, w, cy + band_h, fill=hex_lerp("#160730", MAGENTA, sub * 0.7), outline="")
                c.create_line(0, cy - band_h, w, cy - band_h, fill=CYAN, width=2)
                c.create_line(0, cy + band_h, w, cy + band_h, fill=MAGENTA, width=2)
                c.create_line(0, cy, w, cy, fill="#ffffff", width=max(1, int(3 * sub)))
            else:
                # Horizontales Zusammenziehen in den zentralen Blitzpunkt
                sub = (p3 - 0.55) / 0.45
                line_half = max(0, int((w * 0.5) * (1.0 - ease_in_out_cubic(sub))))
                if line_half > 2:
                    c.create_line(cx - line_half, cy, cx + line_half, cy, fill=CYAN, width=5)
                    c.create_line(cx - line_half, cy, cx + line_half, cy, fill="#ffffff", width=2)
                dot_r = max(1, int(18 * (1.0 - sub)))
                c.create_oval(cx - dot_r * 2, cy - dot_r * 2, cx + dot_r * 2, cy + dot_r * 2, outline=MAGENTA, width=2)
                c.create_oval(cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r, fill="#ffffff", outline=CYAN, width=2)
            return

        # Phase 1 & 2 (0.0s -> 2.2s): Cyber Power-Down
        p = t / 2.2
        c.configure(bg="#060210")

        # Abdunkelnder Hintergrund-Glow
        r_bg = int(340 * (1.0 - p * 0.55))
        c.create_oval(cx - r_bg, cy - r_bg // 2, cx + r_bg, cy + r_bg // 2, fill=hex_lerp("#210945", "#0c041a", p), outline="")

        # Partikel werden ins Zentrum gesaugt
        rad_max = max(w, h) * 0.55
        pull = 1.0 - ease_in_out_cubic(p)
        for sp in self.sparks:
            ang = sp["ang"] - t * 2.2
            d = sp["dist"] * pull * rad_max
            px = cx + math.cos(ang) * d
            py = cy + math.sin(ang) * d * 0.65
            s = max(1, int(sp["size"] * (0.4 + 0.6 * pull)))
            c.create_rectangle(px - s, py - s, px + s, py + s, fill=sp["col"], outline="")

        # Gegenlaeufige Ringe fahren zusammen
        for base_r, spd, col in ((130, -2.5, MAGENTA), (156, 2.0, CYAN)):
            rr = max(18, int(base_r * (1.0 - p * 0.45)))
            ang = (t * spd * 90.0) % 360.0
            c.create_arc(cx - rr, cy - 35 - rr, cx + rr, cy - 35 + rr, start=ang, extent=115, style="arc", outline=col, width=3)
            c.create_arc(cx - rr, cy - 35 - rr, cx + rr, cy - 35 + rr, start=ang + 180, extent=95, style="arc", outline=ACCENT, width=2)

        if self.logo_photo and t < 1.85:
            c.create_image(cx, cy - 35, image=self.logo_photo)
        else:
            cr = max(10, int(44 * (1.0 - (t - 1.85) / 0.35))) if t >= 1.85 else 36
            c.create_oval(cx - cr, cy - 35 - cr, cx + cr, cy - 35 + cr, fill=MAGENTA, outline="#ffffff", width=2)

        # Cyber-Shutters fahren sanft von oben & unten ein
        sh_h = int((h * 0.14) * ease_in_out_cubic(min(1.0, t / 0.9)))
        c.create_rectangle(0, 0, w, sh_h, fill="#090416", outline="")
        c.create_line(0, sh_h, w, sh_h, fill=MAGENTA, width=2)
        c.create_rectangle(0, h - sh_h, w, h, fill="#090416", outline="")
        c.create_line(0, h - sh_h, w, h - sh_h, fill=CYAN, width=2)

        # Text & Power-Down Balken (100% -> 0%)
        c.create_text(cx + 2, cy + 90 + 2, text=f"AUF WIEDERSEHEN, {pname.upper()}!", fill="#471080", font=("Segoe UI", 22, "bold"))
        c.create_text(cx, cy + 90, text=f"AUF WIEDERSEHEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 22, "bold"))
        c.create_text(cx, cy + 124, text="PIX CLIENT FAEHRT HERUNTER...", fill=CYAN, font=("Segoe UI", 9, "bold"))

        bar_w = min(460, w - 160)
        bx1 = cx - bar_w // 2
        by1 = cy + 148
        bx2 = cx + bar_w // 2
        by2 = cy + 158
        rem = max(0.0, 1.0 - p)
        c.create_rectangle(bx1, by1, bx2, by2, fill="#140826", outline="#5a26a3", width=1)
        fw = int((bar_w - 4) * rem)
        if fw > 2:
            c.create_rectangle(bx1 + 2, by1 + 2, bx1 + 2 + fw, by2 - 2, fill=hex_lerp(RED, CYAN, rem), outline="")
        c.create_text(cx, by2 + 16, text="Klick / ESC zum sofortigen Schliessen", fill="#735c9e", font=("Segoe UI", 8))


# ==============================================================================
# PIX CLIENT IN-GAME OVERLAY PANEL (SCHWEBT DIREKT UEBER ROBLOX — KEIN STUDIO NOETIG!)
# ==============================================================================
class PixInGameOverlay:
    """
    Rahmenloses, halbtransparentes Always-on-Top In-Game Panel direkt ueber dem Roblox-Fenster.
    Jederzeit im Spiel per Hotkey (Rechte Shift / F4) ein- & ausblendbar!
    Steuert Anti-AFK [F7], Auto-Jump [F8], Auto-Clicker [F6], FPS-Limit & Client-Only Fly+ESP Skript.
    """
    def __init__(self, app):
        self.app = app
        self.root = app.root
        self.win = None
        self.visible = False
        self._drag_x = 0
        self._drag_y = 0

    def _build(self):
        if self.win is not None:
            try:
                if self.win.winfo_exists():
                    return
            except Exception:
                pass
        w = tk.Toplevel(self.root)
        w.overrideredirect(True)
        w.attributes("-topmost", True)
        try:
            w.attributes("-alpha", 0.93)
        except Exception:
            pass
        w.configure(bg=BORDER)
        w.geometry("330x355+28+70")
        self.win = w

        inner = tk.Frame(w, bg=PANEL)
        inner.pack(fill="both", expand=True, padx=2, pady=2)

        # Verschiebbare Titelleiste
        head = tk.Frame(inner, bg=SUB_CARD, cursor="fleur")
        head.pack(fill="x")
        title_lbl = tk.Label(head, text="PIX CLIENT  •  IN-GAME PANEL", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 9, "bold"), padx=10, pady=7)
        title_lbl.pack(side="left")
        tk.Button(
            head, text="—", command=self.hide, bg=CARD, fg=MUTED,
            relief="flat", font=("Segoe UI", 9, "bold"), cursor="hand2", padx=8, pady=2
        ).pack(side="right", padx=5, pady=4)

        for drag_w in (head, title_lbl):
            drag_w.bind("<ButtonPress-1>", self._start_drag)
            drag_w.bind("<B1-Motion>", self._on_drag)

        body = tk.Frame(inner, bg=PANEL)
        body.pack(fill="both", expand=True, padx=10, pady=8)

        self.ov_status_lbl = tk.Label(body, text="○ Warte auf Roblox...", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), anchor="w", padx=8, pady=5)
        self.ov_status_lbl.pack(fill="x", pady=(0, 8))

        # Live Toggle Buttons (laufen direkt ueber das Spiel — kein Roblox Studio noetig!)
        self.btn_afk = tk.Button(
            body, text="Anti-AFK [F7]: AUS", command=self.app.toggle_rbx_antiafk,
            bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=7
        )
        self.btn_afk.pack(fill="x", pady=3)

        self.btn_jump = tk.Button(
            body, text="Auto-Jump [F8]: AUS", command=self.app.toggle_rbx_autojump,
            bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=7
        )
        self.btn_jump.pack(fill="x", pady=3)

        self.btn_click = tk.Button(
            body, text="Auto-Clicker [F6]: AUS", command=self.app.toggle_rbx_autoclick,
            bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=7
        )
        self.btn_click.pack(fill="x", pady=3)

        # CPS Schnellwahl
        cps_row = tk.Frame(body, bg=PANEL)
        cps_row.pack(fill="x", pady=(4, 6))
        tk.Label(cps_row, text="Clicker CPS:", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left")
        for cval in (6, 10, 15, 20):
            tk.Radiobutton(
                cps_row, text=str(cval), variable=self.app.rbx_cps_var, value=cval, command=self.app.save_config,
                bg=PANEL, fg=GOLD, selectcolor=INPUT_BG, activebackground=PANEL, activeforeground=GOLD,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(side="left", padx=4)

        tk.Frame(body, bg=BORDER_DIM, height=1).pack(fill="x", pady=4)

        tk.Button(
            body, text="📋 Client-Only Fly+ESP Skript kopieren", command=self.app.copy_roblox_standalone_script,
            bg=ACCENT, fg="#ffffff", font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=7
        ).pack(fill="x", pady=3)

        row_foot = tk.Frame(body, bg=PANEL)
        row_foot.pack(fill="x", pady=(4, 0))
        row_foot.grid_columnconfigure(0, weight=1)
        row_foot.grid_columnconfigure(1, weight=1)

        tk.Button(
            row_foot, text="FPS 240 setzen", command=lambda: (self.app.roblox_fps_var.set(240), self.app.apply_roblox_fps()),
            bg=CARD, fg=GOLD, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=6
        ).grid(row=0, column=0, sticky="ew", padx=(0, 3))

        tk.Button(
            row_foot, text="Hauptfenster", command=self.app.restore_from_background,
            bg=CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=6
        ).grid(row=0, column=1, sticky="ew", padx=(3, 0))

        tk.Label(
            body, text="Toggle im Spiel: [Rechte Shift]  •  Ziehen zum Verschieben",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 7)
        ).pack(side="bottom", pady=(6, 0))

        self.refresh()

    def _start_drag(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def _on_drag(self, event):
        if self.win is None:
            return
        nx = self.win.winfo_x() + (event.x - self._drag_x)
        ny = self.win.winfo_y() + (event.y - self._drag_y)
        self.win.geometry(f"+{nx}+{ny}")

    def show(self):
        self._build()
        self.visible = True
        try:
            self.win.deiconify()
            self.win.attributes("-topmost", True)
            self.win.lift()
        except Exception:
            pass
        self.refresh()

    def hide(self):
        self.visible = False
        if self.win is not None:
            try:
                self.win.withdraw()
            except Exception:
                pass

    def toggle(self):
        if self.visible:
            self.hide()
        else:
            self.show()

    def refresh(self):
        if self.win is None:
            return
        try:
            if not self.win.winfo_exists():
                return
            st = self.app.rbx_live_state
            if st.get("bridge_connected"):
                self.ov_status_lbl.configure(text="● ROBLOX BRIDGE LIVE", fg=GREEN)
            elif st.get("player_running") and st.get("in_game"):
                pid = st.get("place_id", "")
                self.ov_status_lbl.configure(text=f"● ROBLOX IM SPIEL {f'({pid})' if pid else ''}", fg=GREEN)
            elif st.get("player_running"):
                self.ov_status_lbl.configure(text="● ROBLOX PLAYER OFFEN", fg=CYAN)
            elif st.get("studio_running"):
                self.ov_status_lbl.configure(text="● ROBLOX STUDIO OFFEN", fg=CYAN)
            else:
                self.ov_status_lbl.configure(text="○ Warte auf Roblox...", fg=MUTED)

            afk = self.app.rbx_antiafk_var.get()
            jmp = self.app.rbx_autojump_var.get()
            clk = self.app.rbx_autoclick_var.get()
            cps = int(self.app.rbx_cps_var.get())
            self.btn_afk.configure(text=f"Anti-AFK [F7]: {'AN' if afk else 'AUS'}", bg="#18593a" if afk else CARD, fg=GREEN if afk else TEXT)
            self.btn_jump.configure(text=f"Auto-Jump [F8]: {'AN' if jmp else 'AUS'}", bg="#18593a" if jmp else CARD, fg=GREEN if jmp else TEXT)
            self.btn_click.configure(text=f"Auto-Clicker [F6] ({cps} CPS): {'AN' if clk else 'AUS'}", bg="#6b1d35" if clk else CARD, fg=GOLD if clk else TEXT)
        except Exception:
            pass

    def destroy(self):
        self.visible = False
        if self.win is not None:
            try:
                self.win.destroy()
            except Exception:
                pass
            self.win = None

class NeonPlayButton(tk.Canvas):
    def __init__(self, parent, text: str, command, height: int = 58):
        super().__init__(parent, height=height, bg=PANEL, highlightthickness=0, cursor="hand2")
        self.command = command
        self.btn_text = text
        self.hover = False
        self.pressed = False
        self.busy = False
        self.phase = 0.0
        self.progress = 0.0

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_text(self, text: str):
        self.btn_text = text
        self.redraw()

    def set_busy(self, busy: bool, text: str = None, progress: float = 0.0):
        self.busy = busy
        if text is not None:
            self.btn_text = text
        self.progress = max(0.0, min(1.0, progress))
        self.configure(cursor="watch" if busy else "hand2")
        self.redraw()

    def _on_enter(self, _e):
        self.hover = True
        self.redraw()

    def _on_leave(self, _e):
        self.hover = False
        self.pressed = False
        self.redraw()

    def _on_press(self, _e):
        if not self.busy:
            self.pressed = True
            self.redraw()

    def _on_release(self, _e):
        was_pressed = self.pressed
        self.pressed = False
        self.redraw()
        if was_pressed and not self.busy and self.command:
            self.command()

    def tick(self, dt: float):
        self.phase = (self.phase + dt * 2.5) % (math.pi * 2.0)
        self.redraw()

    def redraw(self):
        w = max(20, self.winfo_width())
        h = max(20, self.winfo_height())
        self.delete("all")

        pulse = 0.5 + 0.5 * math.sin(self.phase)
        if self.busy:
            fill = hex_lerp("#5e24b8", "#9c3dff", pulse)
            outline = "#e0b3ff"
            txt_col = "#ffffff"
        elif self.pressed:
            fill = "#1ea866"
            outline = "#ffffff"
            txt_col = "#06190f"
        elif self.hover:
            fill = hex_lerp("#2ae386", "#64ffb5", 0.35 + 0.45 * pulse)
            outline = "#d8ffee"
            txt_col = "#06190f"
        else:
            fill = hex_lerp("#20c472", "#38e58d", pulse)
            outline = hex_lerp("#7333cc", "#85ffc4", 0.45 + 0.4 * pulse)
            txt_col = "#06190f"

        self._round_rect(2, 2, w - 2, h - 2, 14, fill=fill, outline=outline, width=2)

        sweep_x = int(((self.phase / (math.pi * 2.0)) * (w + 150)) - 75)
        self.create_polygon(
            sweep_x, 4,
            sweep_x + 42, 4,
            sweep_x + 14, h - 4,
            sweep_x - 28, h - 4,
            fill=hex_lerp(fill, "#ffffff", 0.28 if self.hover else 0.14),
            outline="",
        )

        if self.busy and self.progress > 0.0:
            pw = int((w - 16) * self.progress)
            self.create_rectangle(8, h - 8, 8 + pw, h - 4, fill="#38e58d", outline="")

        self.create_text(w // 2, h // 2, text=self.btn_text, fill=txt_col, font=("Segoe UI", 12, "bold"))

    def _round_rect(self, x1, y1, x2, y2, r, **kwargs):
        pts = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.create_polygon(pts, smooth=True, **kwargs)


class PixClientLauncherApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"{APP_TITLE} {APP_VERSION} — The Next Generation")
        self.root.geometry("1200x710")
        self.root.minsize(1040, 640)
        self.root.configure(bg=BG)

        self._icon_refs = []
        self._set_crisp_window_icons()

        self.data_dir = get_launcher_data_dir()
        self.vault_dir = self.data_dir / "jars"
        self.fabric_cache_dir = self.data_dir / "fabric_cache"
        self.skin_cache_dir = self.data_dir / "raw_skins"
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.fabric_cache_dir.mkdir(parents=True, exist_ok=True)
        self.skin_cache_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = self.data_dir / "config.json"

        self.config = self.load_config()
        saved_theme = self.config.get("theme", "neon")
        if saved_theme not in THEMES:
            saved_theme = "neon"
        apply_global_theme(saved_theme)
        self.root.configure(bg=BG)

        self.selected_id = self.config.get("selected_version", VERSIONS[-1]["id"])
        if not any(v["id"] == self.selected_id for v in VERSIONS):
            self.selected_id = VERSIONS[-1]["id"]

        self.main_shell = None
        self.version_buttons = {}
        self.pose_buttons = {}
        self.highlight_labels = []
        self.pkg_col_widgets = {}
        self.of_strat_cards = {}

        self.theme_var = tk.StringVar(value=saved_theme)
        self.ram_var = tk.IntVar(value=int(self.config.get("ram_gb", 4)))
        self.fps_boost_var = tk.BooleanVar(value=bool(self.config.get("fps_boost", True)))
        self.auto_minimize_var = tk.BooleanVar(value=bool(self.config.get("auto_minimize", False)))
        self.auto_rotate_3d_var = tk.BooleanVar(value=bool(self.config.get("auto_rotate_3d", True)))
        self.close_anim_var = tk.BooleanVar(value=bool(self.config.get("close_anim", True)))
        self.close_overlay = None
        self._closing = False

        # Tab-Steuerung (Minecraft | Roblox) + Roblox Client/Admin-Konfiguration
        self.active_tab = self.config.get("active_tab", "minecraft")
        if self.active_tab not in ("minecraft", "roblox", "openfront"):
            self.active_tab = "minecraft"
        self.roblox_admins_var = tk.StringVar(value=self.config.get("roblox_admins", self.config.get("player_name", "") or "DeinRobloxName"))
        self.roblox_fly_key_var = tk.StringVar(value=self.config.get("roblox_fly_key", "F"))
        self.roblox_panel_key_var = tk.StringVar(value=self.config.get("roblox_panel_key", "RightShift"))
        self.roblox_fly_speed_var = tk.IntVar(value=int(self.config.get("roblox_fly_speed", 65)))
        self.roblox_noclip_var = tk.BooleanVar(value=bool(self.config.get("roblox_noclip", True)))
        self.roblox_fps_var = tk.IntVar(value=int(self.config.get("roblox_fps", 240)))
        self.run_in_bg_var = tk.BooleanVar(value=bool(self.config.get("run_in_background", True)))

        self.rbx_target_var = tk.StringVar(value="")
        self.rbx_reason_var = tk.StringVar(value="")
        self.window_hidden_to_tray = False
        self.tray_icon = None
        self.tray_thread = None

        # Live Roblox Erkennung + 2-Wege HTTP-Bridge starten
        # OpenFront "Full Self Front" Einstellungen
        self.of_enabled_var = tk.BooleanVar(value=bool(self.config.get("of_enabled", False)))
        saved_of_strat = self.config.get("of_strategy", "ausgeglichen")
        if saved_of_strat not in OPENFRONT_STRATEGIES:
            saved_of_strat = "ausgeglichen"
        self.of_strategy_var = tk.StringVar(value=saved_of_strat)
        saved_am = self.config.get("of_alliance_mode", OPENFRONT_STRATEGIES[saved_of_strat].get("alliance_mode", "ai"))
        if saved_am not in ("ai", "manual", "accept", "ignore", "reject"):
            saved_am = "ai"
        self.of_ally_mode_var = tk.StringVar(value=saved_am)
        self.of_auto_control_var = tk.BooleanVar(value=bool(self.config.get("of_auto_control", True)))
        self.of_auto_ally_decide_var = tk.BooleanVar(value=bool(self.config.get("of_auto_ally_decide", True)))
        self.of_auto_ally_send_var = tk.BooleanVar(value=bool(self.config.get("of_auto_ally_send", True)))
        self.of_max_allies_var = tk.IntVar(value=int(self.config.get("of_max_allies", OPENFRONT_STRATEGIES[saved_of_strat]["max_allies"])))
        self.of_auto_build_var = tk.BooleanVar(value=bool(self.config.get("of_auto_build", True)))
        self.of_build_city_var = tk.BooleanVar(value=bool(self.config.get("of_build_city", True)))
        self.of_build_port_var = tk.BooleanVar(value=bool(self.config.get("of_build_port", True)))
        self.of_build_factory_var = tk.BooleanVar(value=bool(self.config.get("of_build_factory", True)))
        self.of_build_defense_var = tk.BooleanVar(value=bool(self.config.get("of_build_defense", True)))
        self.of_build_sam_var = tk.BooleanVar(value=bool(self.config.get("of_build_sam", True)))
        self.of_build_silo_var = tk.BooleanVar(value=bool(self.config.get("of_build_silo", True)))
        self.of_troop_ratio_var = tk.IntVar(value=int(self.config.get("of_troop_ratio", OPENFRONT_STRATEGIES[saved_of_strat]["troop_ratio"])))
        self.of_attack_ratio_var = tk.IntVar(value=int(self.config.get("of_attack_ratio", OPENFRONT_STRATEGIES[saved_of_strat]["attack_ratio"])))
        self.of_strat_cards = {}

        self.roblox_bridge = RobloxBridgeServer(ROBLOX_BRIDGE_PORT)
        self.roblox_bridge.start()
        self._push_openfront_config_to_bridge()
        self.rbx_live_state = {
            "player_running": False,
            "studio_running": False,
            "in_game": False,
            "place_id": "",
            "bridge_connected": False,
            "players": [],
            "last_ack": "",
        }
        self.rbx_antiafk_var = tk.BooleanVar(value=False)
        self.rbx_autojump_var = tk.BooleanVar(value=False)
        self.rbx_autoclick_var = tk.BooleanVar(value=False)
        self.rbx_cps_var = tk.IntVar(value=int(self.config.get("rbx_cps", 12)))
        self.ingame_overlay = PixInGameOverlay(self)

        self.of_steam_state = {
            "installed": False,
            "exe_path": "",
            "running": False,
            "cdp_connected": False,
            "cdp_port": 0,
        }
        self._rbx_monitor_stop = threading.Event()
        threading.Thread(target=self._roblox_monitor_worker, daemon=True, name="PixRobloxMonitor").start()
        threading.Thread(target=self._global_hotkey_and_macro_worker, daemon=True, name="PixGlobalMacros").start()
        threading.Thread(target=self._openfront_steam_worker, daemon=True, name="PixOpenFrontSteamCDP").start()
        self.mc_dir_var = tk.StringVar(value=self.config.get("mc_dir", str(get_default_mc_dir())))
        self.custom_launcher_var = tk.StringVar(value=self.config.get("custom_launcher", ""))
        self.anim_enabled_var = tk.BooleanVar(value=bool(self.config.get("animations", True)))
        saved_intro_mode = self.config.get("intro_mode")
        if saved_intro_mode not in ("default", "always_30s", "none"):
            saved_intro_mode = "always_30s" if self.config.get("always_long_intro", False) else "default"
        self.intro_mode_var = tk.StringVar(value=saved_intro_mode)
        self.first_run_completed = bool(self.config.get("first_run_completed", False))

        default_player = self.config.get("player_name", "").strip()
        if not default_player:
            default_player = detect_mc_username(Path(self.mc_dir_var.get())) or "Steve"
        self.player_name_var = tk.StringVar(value=default_player)

        saved_pose = self.config.get("skin_pose", "default")
        if saved_pose not in {p[0] for p in SKIN_POSES}:
            saved_pose = "default"
        self.skin_pose_var = tk.StringVar(value=saved_pose)

        self.status_var = tk.StringVar(value="Bereit — waehle links deine Version und klicke auf START!")

        self.logo_small_photo = self._load_tk_image(resource_path("assets/logo_small.png"))
        self.logo_card_photo = self._load_tk_image(resource_path("assets/logo_card.png"))

        self.skin_pil_image = make_default_neon_skin() if HAS_PIL else None
        self.renderer_3d = MinecraftSkin3DRenderer(self.skin_pil_image) if HAS_PIL else None
        self.current_3d_photo = None

        self.skin_is_live = False
        self.skin_loading = False
        self.skin_status_note = ""
        self._skin_req_id = 0
        self._launching = False

        self.cam_yaw = -26.0
        self.cam_pitch = 10.0
        self.dragging_3d = False
        self.drag_last_x = 0
        self.drag_last_y = 0
        self.user_orbited = False

        self.window_focused = True
        self.anim_phase = 0.0
        self.pose_phase = 0.0
        self.last_anim_time = time.perf_counter()
        self.particles = self._init_particles(24)
        self.mouse_in_stage = False

        # Alte im Launcher eingegebene Codes automatisch entfernen (Lizenzen gelten nur ueber /code im Spiel!)
        self._purge_old_launcher_licenses()

        # Tiefen-Scan (liest fabric.mod.json auch in Unterordnern & ZIP-Artefakten!)
        self._import_local_jars(silent=True)

        self.build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close_requested)
        self.root.bind("<FocusIn>", lambda _e: setattr(self, "window_focused", True))
        self.root.bind("<FocusOut>", lambda _e: setattr(self, "window_focused", False))
        self.root.after(120, self._apply_win32_taskbar_icon)

        self.select_version(self.selected_id)

        self.intro = CinematicIntroOverlay(self)
        self.setup_overlay = None

        if not self.first_run_completed:
            # 1. Start: Einmalig exakten Minecraft-Namen abfragen -> dann 30s Epic-Startanimation!
            self.setup_overlay = FirstRunSetupOverlay(self, self._on_first_run_confirmed)
            self.root.after(40, self.setup_overlay.start)
        else:
            self.load_player_skin(force_refresh=False)
            mode = self.intro_mode_var.get()
            if self.anim_enabled_var.get() and mode != "none":
                if mode == "always_30s":
                    self.root.after(40, lambda: self.intro.start("30s"))
                else:
                    # Standard ab dem 2. Oeffnen: schnelles 6-Sekunden Intro!
                    self.root.after(40, lambda: self.intro.start("6s"))

        self._animation_loop()
        self.root.after(900, self._poll_roblox_live_ui)

    def _on_first_run_confirmed(self, exact_name: str):
        self.player_name_var.set(exact_name)
        self.first_run_completed = True
        self.save_config()
        # Sofort echten 3D-Skin im Hintergrund laden (waehrend des 30s Intros!)
        self.load_player_skin(force_refresh=True)
        self.set_status(f"Willkommen, {exact_name}! Dein 3D-Skin & Client werden geladen...", ok=True)
        if self.intro_mode_var.get() != "none":
            self.intro.start("30s")

    def on_intro_finished(self):
        self.draw_skin_stage()
        self.play_btn.redraw()

    def replay_intro(self):
        if hasattr(self, "intro") and not self.intro.active:
            self.intro.start("30s")

    # ------------------------------------------------------------------
    # SCHARFES WINDOWS TASKBAR & WINDOW ICON
    # ------------------------------------------------------------------
    def _set_crisp_window_icons(self):
        photos = []
        for sz in (256, 64, 48, 32, 16):
            p = resource_path(f"assets/icons/icon_{sz}.png")
            if p.exists():
                try:
                    photos.append(tk.PhotoImage(file=str(p)))
                except Exception:
                    pass
        if photos:
            self._icon_refs = photos
            try:
                self.root.iconphoto(True, *photos)
            except Exception:
                pass
        ico = resource_path("assets/pixclient.ico")
        if sys.platform == "win32" and ico.exists():
            try:
                self.root.iconbitmap(default=str(ico))
            except Exception:
                pass

    def _apply_win32_taskbar_icon(self):
        if sys.platform != "win32":
            return
        ico = resource_path("assets/pixclient.ico")
        if not ico.exists():
            return
        try:
            self.root.update_idletasks()
            user32 = ctypes.windll.user32
            hwnd = user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x0010
            WM_SETICON = 0x0080
            hicon_big = user32.LoadImageW(0, str(ico), IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
            hicon_small = user32.LoadImageW(0, str(ico), IMAGE_ICON, 24, 24, LR_LOADFROMFILE)
            if hicon_big:
                user32.SendMessageW(hwnd, WM_SETICON, 1, hicon_big)
            if hicon_small:
                user32.SendMessageW(hwnd, WM_SETICON, 0, hicon_small)
        except Exception:
            pass

    def _load_tk_image(self, path: Path):
        if not path.exists():
            return None
        try:
            if HAS_PIL:
                return ImageTk.PhotoImage(Image.open(path))
            return tk.PhotoImage(file=str(path))
        except Exception:
            return None

    # ------------------------------------------------------------------
    # CONFIG
    # ------------------------------------------------------------------
    def load_config(self) -> dict:
        if self.config_path.exists():
            try:
                return json.loads(self.config_path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {
            "selected_version": VERSIONS[-1]["id"],
            "mc_dir": str(get_default_mc_dir()),
            "theme": "neon",
            "ram_gb": 4,
            "fps_boost": True,
            "auto_minimize": False,
            "auto_rotate_3d": True,
            "close_anim": True,
            "custom_launcher": "",
            "player_name": "",
            "skin_pose": "default",
            "animations": True,
            "first_run_completed": False,
            "intro_mode": "default",
            "active_tab": "minecraft",
            "roblox_admins": "",
            "roblox_fly_key": "F",
            "roblox_panel_key": "RightShift",
            "roblox_fly_speed": 65,
            "roblox_noclip": True,
            "roblox_fps": 240,
            "run_in_background": True,
            "rbx_cps": 12,
            "of_enabled": False,
            "of_strategy": "ausgeglichen",
            "of_alliance_mode": "ai",
            "of_auto_control": True,
            "of_auto_ally_decide": True,
            "of_auto_ally_send": True,
            "of_max_allies": 3,
            "of_auto_build": True,
            "of_build_city": True,
            "of_build_port": True,
            "of_build_factory": True,
            "of_build_defense": True,
            "of_build_sam": True,
            "of_build_silo": True,
            "of_troop_ratio": 52,
            "of_attack_ratio": 26,
            "jars": {},
        }

    def save_config(self):
        self.config["selected_version"] = self.selected_id
        self.config["mc_dir"] = self.mc_dir_var.get().strip()
        self.config["theme"] = self.theme_var.get()
        self.config["ram_gb"] = int(self.ram_var.get())
        self.config["fps_boost"] = bool(self.fps_boost_var.get())
        self.config["auto_minimize"] = bool(self.auto_minimize_var.get())
        self.config["auto_rotate_3d"] = bool(self.auto_rotate_3d_var.get())
        self.config["close_anim"] = bool(self.close_anim_var.get())
        self.config["custom_launcher"] = self.custom_launcher_var.get().strip()
        self.config["player_name"] = self.player_name_var.get().strip()
        self.config["skin_pose"] = self.skin_pose_var.get()
        self.config["animations"] = bool(self.anim_enabled_var.get())
        self.config["first_run_completed"] = bool(self.first_run_completed)
        self.config["intro_mode"] = self.intro_mode_var.get()
        self.config["active_tab"] = self.active_tab
        self.config["roblox_admins"] = self.roblox_admins_var.get().strip()
        self.config["roblox_fly_key"] = self.roblox_fly_key_var.get()
        self.config["roblox_panel_key"] = self.roblox_panel_key_var.get()
        self.config["roblox_fly_speed"] = int(self.roblox_fly_speed_var.get())
        self.config["roblox_noclip"] = bool(self.roblox_noclip_var.get())
        self.config["roblox_fps"] = int(self.roblox_fps_var.get())
        self.config["run_in_background"] = bool(self.run_in_bg_var.get())
        self.config["rbx_cps"] = int(self.rbx_cps_var.get())
        self.config["of_enabled"] = bool(self.of_enabled_var.get())
        self.config["of_strategy"] = self.of_strategy_var.get()
        self.config["of_alliance_mode"] = self.of_ally_mode_var.get()
        self.config["of_auto_control"] = bool(self.of_auto_control_var.get())
        self.config["of_auto_ally_decide"] = bool(self.of_auto_ally_decide_var.get())
        self.config["of_auto_ally_send"] = bool(self.of_auto_ally_send_var.get())
        self.config["of_max_allies"] = int(self.of_max_allies_var.get())
        self.config["of_auto_build"] = bool(self.of_auto_build_var.get())
        self.config["of_build_city"] = bool(self.of_build_city_var.get())
        self.config["of_build_port"] = bool(self.of_build_port_var.get())
        self.config["of_build_factory"] = bool(self.of_build_factory_var.get())
        self.config["of_build_defense"] = bool(self.of_build_defense_var.get())
        self.config["of_build_sam"] = bool(self.of_build_sam_var.get())
        self.config["of_build_silo"] = bool(self.of_build_silo_var.get())
        self.config["of_troop_ratio"] = int(self.of_troop_ratio_var.get())
        self.config["of_attack_ratio"] = int(self.of_attack_ratio_var.get())
        self.config.pop("licenses", None)
        try:
            self.config_path.write_text(json.dumps(self.config, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def get_mc_dir(self) -> Path:
        return Path(self.mc_dir_var.get().strip() or str(get_default_mc_dir()))

    def get_version_info(self, vid: str) -> dict:
        for v in VERSIONS:
            if v["id"] == vid:
                return v
        return VERSIONS[-1]

    def set_status(self, msg: str, error: bool = False, ok: bool = False):
        self.status_var.set(msg)
        if hasattr(self, "status_lbl"):
            color = RED if error else (GREEN if ok else MUTED)
            self.status_lbl.configure(fg=color)

    # ------------------------------------------------------------------
    # UI AUFBAU (CLIPPING-FREI BEI JEDER WINDOWS-SKALIERUNG)
    # ------------------------------------------------------------------
    def rebuild_ui(self):
        """Baut die Oberflaeche sauber mit dem neu gewaehlten Theme neu auf (z. B. Dark Modus / Hell-Modus)."""
        apply_global_theme(self.theme_var.get())
        self.root.configure(bg=BG)
        if self.main_shell is not None:
            try:
                self.main_shell.destroy()
            except Exception:
                pass
            self.main_shell = None
        self.version_buttons = {}
        self.pose_buttons = {}
        self.highlight_labels = []
        self.pkg_col_widgets = {}
        self.build_ui()
        self.refresh_ui()
        self.draw_skin_stage()

    def build_ui(self):
        self.root.configure(bg=BG)
        shell = tk.Frame(self.root, bg=BG)
        shell.pack(fill="both", expand=True)
        self.main_shell = shell

        # 1. Header Bar
        header = tk.Frame(shell, bg=PANEL, height=76)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        top_btns = tk.Frame(header, bg=PANEL)
        top_btns.pack(side="right", padx=14, pady=18)
        self.make_btn(top_btns, "▶ 30s Intro", self.replay_intro, bg=CARD_HOVER, fg=CYAN).pack(side="left", padx=4)
        self.anim_btn = self.make_btn(top_btns, "Animationen: AN", self.toggle_animations, bg=CARD, fg=MAGENTA)
        self.anim_btn.pack(side="left", padx=4)
        self.make_btn(top_btns, "JARs suchen", lambda: self._import_local_jars(silent=False), bg=CARD, fg=GOLD).pack(side="left", padx=4)
        self.make_btn(top_btns, "🗕 Hintergrund", self.minimize_to_background, bg=CARD, fg=CYAN).pack(side="left", padx=4)
        self.make_btn(top_btns, "Einstellungen", self.open_settings_dialog, bg=CARD, fg=TEXT).pack(side="left", padx=4)

        brand_wrap = tk.Frame(header, bg=PANEL)
        brand_wrap.pack(side="left", padx=16, pady=10)
        if self.logo_small_photo:
            tk.Label(brand_wrap, image=self.logo_small_photo, bg=PANEL).pack(side="left", padx=(0, 12))

        title_col = tk.Frame(brand_wrap, bg=PANEL)
        title_col.pack(side="left")
        t_row = tk.Frame(title_col, bg=PANEL)
        t_row.pack(anchor="w")
        tk.Label(t_row, text="PIX", bg=PANEL, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(t_row, text=" CLIENT", bg=PANEL, fg=MAGENTA, font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(t_row, text=f"  {APP_VERSION}  •  Mods v1.8 – v2.3", bg=PANEL, fg=CYAN, font=("Segoe UI", 9, "bold")).pack(side="left", pady=(3, 0))
        tk.Label(title_col, text="THE NEXT GENERATION  •  TRUE 3D ENGINE", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(1, 0))

        tk.Frame(shell, bg=BORDER, height=2).pack(fill="x", side="top")

        # 1b. Game Tab Switcher Bar (Minecraft Client | Roblox Client)
        tab_bar = tk.Frame(shell, bg=SUB_CARD, height=40)
        tab_bar.pack(fill="x", side="top")
        tab_bar.pack_propagate(False)

        self.tab_buttons = {}
        tab_inner = tk.Frame(tab_bar, bg=SUB_CARD)
        tab_inner.pack(side="left", padx=14, pady=4)
        for tkey, tlabel in (
            ("minecraft", "⛏  MINECRAFT  (v1.8 – v2.3)"),
            ("roblox", "▣  ROBLOX  (FLY & PANEL)"),
            ("openfront", "⚔  OPENFRONT • FULL SELF FRONT"),
        ):
            tb = tk.Button(
                tab_inner, text=tlabel, command=lambda k=tkey: self.switch_game_tab(k),
                bg=CARD, fg=MUTED, activebackground=CARD_HOVER, activeforeground=TEXT,
                font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=14, pady=5
            )
            tb.pack(side="left", padx=(0, 8))
            self.tab_buttons[tkey] = tb

        self.header_rbx_badge = tk.Label(
            tab_bar, text="○ ROBLOX: NICHT GESTARTET",
            bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), padx=10, pady=3
        )
        self.header_rbx_badge.pack(side="right", padx=14, pady=6)

        tk.Frame(shell, bg=BORDER_DIM, height=1).pack(fill="x", side="top")

        # Container fuer beide Tabs (Minecraft & Roblox)
        self.tab_container = tk.Frame(shell, bg=BG)
        self.tab_container.pack(fill="both", expand=True)

        # --- TAB 1: MINECRAFT 3-Column Grid ---
        body = tk.Frame(self.tab_container, bg=BG)
        self.mc_tab_frame = body
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=0, minsize=250)
        body.grid_columnconfigure(1, weight=1, minsize=460)
        body.grid_columnconfigure(2, weight=0, minsize=320)

        # --- COLUMN 0: Version Switcher ---
        sidebar = tk.Frame(body, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        badge_box = tk.Frame(sidebar, bg=SUB_CARD, highlightbackground=BORDER, highlightthickness=1)
        badge_box.pack(side="bottom", fill="x", padx=9, pady=7)
        for feat in ("✔ Fabric + Clients eingebaut", "✔ Echte 3D Skin-Engine", "✔ v2.3 Ghost-Stealth & Anti-Spam"):
            tk.Label(badge_box, text=feat, bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), anchor="w").pack(fill="x", padx=9, pady=1)

        tk.Label(sidebar, text="VERSIONEN", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(8, 3))

        for v in VERSIONS:
            card_wrap = tk.Frame(sidebar, bg=CARD, cursor="hand2", highlightbackground=BORDER_DIM, highlightthickness=1)
            card_wrap.pack(fill="x", padx=9, pady=2)

            accent_bar = tk.Frame(card_wrap, bg=BORDER_DIM, width=4)
            accent_bar.pack(side="left", fill="y")

            inner = tk.Frame(card_wrap, bg=CARD)
            inner.pack(side="left", fill="both", expand=True)

            top_row = tk.Frame(inner, bg=CARD)
            top_row.pack(fill="x", padx=8, pady=(4, 1))
            lbl_name = tk.Label(top_row, text=v["label"], bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"))
            lbl_name.pack(side="left")
            lbl_mc = tk.Label(top_row, text=v["mc"], bg=SUB_CARD, fg=v["accent"], font=("Segoe UI", 7, "bold"), padx=5, pady=1)
            lbl_mc.pack(side="right")

            lbl_sub = tk.Label(inner, text="Bereit", bg=CARD, fg=MUTED, font=("Segoe UI", 7))
            lbl_sub.pack(anchor="w", padx=8, pady=(0, 4))

            for w in (card_wrap, accent_bar, inner, top_row, lbl_name, lbl_mc, lbl_sub):
                w.bind("<Button-1>", lambda _e, vid=v["id"]: self.select_version(vid))
                w.bind("<Enter>", lambda _e, vid=v["id"]: self._hover_version(vid, True))
                w.bind("<Leave>", lambda _e, vid=v["id"]: self._hover_version(vid, False))

            self.version_buttons[v["id"]] = (card_wrap, accent_bar, inner, top_row, lbl_name, lbl_mc, lbl_sub)

        # --- COLUMN 1: Hero Card + Status + PAKETE + 1-Click START ---
        center = tk.Frame(body, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        center.grid(row=0, column=1, sticky="nsew", padx=(0, 10))

        hero = tk.Frame(center, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        hero.pack(fill="x", padx=14, pady=(12, 8))

        if self.logo_card_photo:
            tk.Label(hero, image=self.logo_card_photo, bg=CARD).pack(side="left", padx=12, pady=10)

        hero_txt = tk.Frame(hero, bg=CARD)
        hero_txt.pack(side="left", fill="both", expand=True, padx=(4, 12), pady=8)

        self.det_mc_badge = tk.Label(hero_txt, text="", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), padx=9, pady=2)
        self.det_mc_badge.pack(anchor="w")

        self.det_title = tk.Label(hero_txt, text="", bg=CARD, fg=TEXT, font=("Segoe UI", 14, "bold"), anchor="w")
        self.det_title.pack(anchor="w", pady=(3, 0))

        self.det_desc = tk.Label(hero_txt, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8), justify="left", anchor="w")
        self.det_desc.pack(fill="x", pady=(3, 0))
        hero_txt.bind("<Configure>", lambda e: self.det_desc.configure(wraplength=max(180, e.width - 12)))

        chips_row = tk.Frame(center, bg=PANEL)
        chips_row.pack(fill="x", padx=14, pady=(0, 7))
        for _ in range(3):
            chip = tk.Label(
                chips_row, text="", bg=SUB_CARD, fg=TEXT,
                font=("Segoe UI", 8, "bold"), padx=8, pady=4,
                highlightbackground=BORDER, highlightthickness=1
            )
            chip.pack(side="left", expand=True, fill="x", padx=3)
            self.highlight_labels.append(chip)

        # Status & Lizenz Card
        info_card = tk.Frame(center, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        info_card.pack(fill="x", padx=14, pady=(0, 8))

        r_fab = tk.Frame(info_card, bg=CARD)
        r_fab.pack(fill="x", padx=12, pady=(8, 4))
        tk.Label(r_fab, text="Fabric Paket:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), width=12, anchor="w").pack(side="left")
        self.fabric_auto_lbl = tk.Label(r_fab, text="", bg=CARD, fg=GREEN, font=("Segoe UI", 8, "bold"), anchor="w")
        self.fabric_auto_lbl.pack(side="left", fill="x", expand=True)

        tk.Frame(info_card, bg=BORDER_DIM, height=1).pack(fill="x", padx=12)

        r_jar = tk.Frame(info_card, bg=CARD)
        r_jar.pack(fill="x", padx=12, pady=4)
        tk.Label(r_jar, text="Client-Datei:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), width=12, anchor="w").pack(side="left")
        self.make_btn(r_jar, "JAR / ZIP...", self.import_mod_jar, bg=CARD_HOVER, fg=TEXT).pack(side="right")
        self.jar_status_lbl = tk.Label(r_jar, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        self.jar_status_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        tk.Frame(info_card, bg=BORDER_DIM, height=1).pack(fill="x", padx=12)

        r_lic = tk.Frame(info_card, bg=CARD)
        r_lic.pack(fill="x", padx=12, pady=(4, 8))
        tk.Label(r_lic, text="Lizenz:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), width=12, anchor="w").pack(side="left")
        self.make_btn(r_lic, "Ordner", self.open_current_instance_dir, bg=SUB_CARD, fg=CYAN).pack(side="right")
        self.lic_status_lbl = tk.Label(r_lic, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        self.lic_status_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        # --- PAKETE CARD (Individualisiert pro Version + Shop-Link!) ---
        pkg_card = tk.Frame(center, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        pkg_card.pack(fill="both", expand=True, padx=14, pady=(0, 8))

        pkg_head = tk.Frame(pkg_card, bg=SUB_CARD)
        pkg_head.pack(fill="x")
        self.pkg_title_lbl = tk.Label(
            pkg_head, text="PAKETE", bg=SUB_CARD, fg=TEXT,
            font=("Segoe UI", 9, "bold"), padx=10, pady=5
        )
        self.pkg_title_lbl.pack(side="left")
        self.pkg_sub_lbl = tk.Label(
            pkg_head, text="Free • Premium • Ultra Pass", bg=SUB_CARD, fg=MUTED,
            font=("Segoe UI", 8, "bold"), padx=10, pady=5
        )
        self.pkg_sub_lbl.pack(side="right")

        pkg_grid = tk.Frame(pkg_card, bg=CARD)
        pkg_grid.pack(fill="both", expand=True, padx=8, pady=(6, 4))
        pkg_grid.grid_rowconfigure(0, weight=1)

        col_specs = [
            ("free", "FREE", GREEN),
            ("premium", "PREMIUM", GOLD),
            ("ultra", "ULTRA PASS", CYAN),
        ]
        for ci, (ckey, ctitle, ccol) in enumerate(col_specs):
            pkg_grid.grid_columnconfigure(ci, weight=1, uniform="pkgcol")
            col_frame = tk.Frame(pkg_grid, bg=SUB_CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
            col_frame.grid(row=0, column=ci, sticky="nsew", padx=3, pady=2)

            top_strip = tk.Frame(col_frame, bg=ccol, height=3)
            top_strip.pack(fill="x")

            hdr_lbl = tk.Label(col_frame, text=ctitle, bg=SUB_CARD, fg=ccol, font=("Segoe UI", 9, "bold"), anchor="w")
            hdr_lbl.pack(fill="x", padx=8, pady=(5, 2))

            body_lbl = tk.Label(
                col_frame, text="", bg=SUB_CARD, fg=TEXT,
                font=("Segoe UI", 8), justify="left", anchor="nw"
            )
            body_lbl.pack(fill="both", expand=True, padx=8, pady=(0, 6))
            col_frame.bind("<Configure>", lambda e, bl=body_lbl: bl.configure(wraplength=max(110, e.width - 18)))

            self.pkg_col_widgets[ckey] = (col_frame, top_strip, hdr_lbl, body_lbl, ccol)

        # Shop Footer inside PAKETE card
        shop_bar = tk.Frame(pkg_card, bg=SUB_CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        shop_bar.pack(fill="x", padx=8, pady=(2, 7))

        self.make_btn(shop_bar, "Shop oeffnen ↗", self.open_shop_url, bg=ACCENT, fg="#ffffff").pack(side="right", padx=6, pady=4)
        shop_txt = tk.Frame(shop_bar, bg=SUB_CARD)
        shop_txt.pack(side="left", fill="x", expand=True, padx=8, pady=4)
        tk.Label(shop_txt, text="Alle Lizenzen erwerben unter:", bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left")
        shop_link = tk.Label(
            shop_txt, text=f"  {SHOP_URL}", bg=SUB_CARD, fg=CYAN,
            font=("Segoe UI", 8, "bold underline"), cursor="hand2"
        )
        shop_link.pack(side="left")
        shop_link.bind("<Button-1>", lambda _e: self.open_shop_url())

        # Bottom 1-Click START Bar
        action_bar = tk.Frame(center, bg=PANEL)
        action_bar.pack(fill="x", side="bottom", padx=14, pady=(2, 12))

        self.play_btn = NeonPlayButton(action_bar, "▶  START", self.launch_selected, height=54)
        self.play_btn.pack(fill="x")

        self.hint_lbl = tk.Label(
            action_bar,
            text="Klicke auf START — Fabric Loader, Fabric API & dein Profil-Logo werden automatisch eingerichtet. Lizenzen loest du im Spiel per /code ein.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 8), justify="center"
        )
        self.hint_lbl.pack(fill="x", pady=(6, 0))
        action_bar.bind("<Configure>", lambda e: self.hint_lbl.configure(wraplength=max(220, e.width - 10)))

        # --- COLUMN 2: TRUE 3D Skin Viewport ---
        right_panel = tk.Frame(body, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        right_panel.grid(row=0, column=2, sticky="nsew")

        stage_head = tk.Frame(right_panel, bg=PANEL)
        stage_head.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(stage_head, text="ECHTER 3D SKIN", bg=PANEL, fg=MAGENTA, font=("Segoe UI", 9, "bold")).pack(side="left")
        self.skin_state_lbl = tk.Label(stage_head, text="LIVE 3D", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 7, "bold"), padx=7, pady=2)
        self.skin_state_lbl.pack(side="right")

        self.stage_w = 294
        self.stage_h = 370
        self.stage_canvas = tk.Canvas(
            right_panel, width=self.stage_w, height=self.stage_h,
            bg=STAGE_BG, highlightthickness=1, highlightbackground=BORDER, cursor="fleur"
        )
        self.stage_canvas.pack(padx=12, pady=4)
        self.stage_canvas.bind("<Enter>", lambda _e: setattr(self, "mouse_in_stage", True))
        self.stage_canvas.bind("<Leave>", self._on_stage_leave)
        self.stage_canvas.bind("<ButtonPress-1>", self._on_drag_start)
        self.stage_canvas.bind("<B1-Motion>", self._on_drag_move)
        self.stage_canvas.bind("<ButtonRelease-1>", self._on_drag_end)
        self.stage_canvas.bind("<Double-Button-1>", self._reset_3d_camera)

        pose_row = tk.Frame(right_panel, bg=PANEL)
        pose_row.pack(fill="x", padx=12, pady=(4, 6))
        for idx, (pose_key, pose_label) in enumerate(SKIN_POSES):
            pose_row.grid_columnconfigure(idx, weight=1, uniform="pose")
            pb = tk.Button(
                pose_row, text=pose_label, command=lambda p=pose_key: self.set_skin_pose(p),
                bg=CARD, fg=MUTED, font=("Segoe UI", 7, "bold"),
                relief="flat", cursor="hand2", padx=2, pady=5
            )
            pb.grid(row=0, column=idx, sticky="ew", padx=2)
            self.pose_buttons[pose_key] = pb

        name_box = tk.Frame(right_panel, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        name_box.pack(fill="x", padx=12, pady=(2, 10))
        tk.Label(name_box, text="Minecraft-Name (Ziehen = 360° Drehen):", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=9, pady=(6, 2))
        n_row = tk.Frame(name_box, bg=CARD)
        n_row.pack(fill="x", padx=8, pady=(0, 8))
        self.make_btn(n_row, "Laden", self.apply_player_name, bg=ACCENT, fg="#ffffff").pack(side="right", padx=(6, 0))
        name_entry = tk.Entry(
            n_row, textvariable=self.player_name_var, bg=INPUT_BG, fg=TEXT,
            insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold")
        )
        name_entry.pack(side="left", fill="x", expand=True, ipady=5)
        name_entry.bind("<Return>", lambda _e: self.apply_player_name())

        # --- TAB 2: ROBLOX CLIENT (FLY, ADMIN PANEL & CLIENT TOOLS) ---
        self.roblox_tab_frame = tk.Frame(self.tab_container, bg=BG)
        self._build_roblox_tab(self.roblox_tab_frame)

        # --- TAB 3: OPENFRONT • FULL SELF FRONT ---
        self.openfront_tab_frame = tk.Frame(self.tab_container, bg=BG)
        self._build_openfront_tab(self.openfront_tab_frame)

        # Aktiven Tab sichtbar schalten
        self.switch_game_tab(self.active_tab, save=False)

        status_bar = tk.Frame(shell, bg=SUB_CARD, height=28, highlightbackground=BORDER_DIM, highlightthickness=1)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)
        self.status_lbl = tk.Label(status_bar, textvariable=self.status_var, bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8))
        self.status_lbl.pack(side="left", padx=12)

    def switch_game_tab(self, tab_key: str, save: bool = True):
        if tab_key not in ("minecraft", "roblox", "openfront"):
            tab_key = "minecraft"
        self.active_tab = tab_key
        for fr in (self.mc_tab_frame, self.roblox_tab_frame, self.openfront_tab_frame):
            fr.pack_forget()
        if self.active_tab == "minecraft":
            self.mc_tab_frame.pack(fill="both", expand=True, padx=12, pady=10)
        elif self.active_tab == "roblox":
            self.roblox_tab_frame.pack(fill="both", expand=True, padx=12, pady=10)
            self._refresh_roblox_status()
        else:
            self.openfront_tab_frame.pack(fill="both", expand=True, padx=12, pady=10)
            self._refresh_openfront_ui()

        active_colors = {
            "minecraft": (ACCENT, "#ffffff"),
            "roblox": (CYAN, "#051922"),
            "openfront": (GREEN, "#06190f"),
        }
        for k, btn in self.tab_buttons.items():
            if k == self.active_tab:
                bg_c, fg_c = active_colors[k]
                btn.configure(bg=bg_c, fg=fg_c)
            else:
                btn.configure(bg=CARD, fg=MUTED)
        if save:
            self.save_config()

    def _build_roblox_tab(self, parent):
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1, uniform="rbxcol")
        parent.grid_columnconfigure(1, weight=1, uniform="rbxcol")

        # ================= LINKE SPALTE: LIVE-STATUS, KONFIG & START =================
        left = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        # Start-Buttons unten fest verankert
        launch_bar = tk.Frame(left, bg=PANEL)
        launch_bar.pack(fill="x", side="bottom", padx=14, pady=(4, 10))
        launch_bar.grid_columnconfigure(0, weight=1)
        launch_bar.grid_columnconfigure(1, weight=1)

        tk.Button(
            launch_bar, text="▶  ROBLOX PLAYER STARTEN", command=self.launch_roblox_player,
            bg=GREEN, fg="#06190f", activebackground="#59ffb0", activeforeground="#06190f",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=10
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5))

        tk.Button(
            launch_bar, text="⚙  ROBLOX STUDIO STARTEN", command=self.launch_roblox_studio,
            bg=CYAN, fg="#041924", activebackground="#67e8f9", activeforeground="#041924",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=10
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0))

        # Live-Erkennungs- & Verbindungs-Box
        live_card = tk.Frame(left, bg=CARD, highlightbackground=CYAN, highlightthickness=1)
        live_card.pack(fill="x", padx=14, pady=(10, 7))
        tk.Label(live_card, text="LIVE ROBLOX ERKENNUNG & BRIDGE-VERBINDUNG", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        lv_in = tk.Frame(live_card, bg=CARD)
        lv_in.pack(fill="x", padx=12, pady=7)
        self.rbx_live_lbl = tk.Label(lv_in, text="○ Nicht in Roblox — starte Roblox Player oder Studio", bg=CARD, fg=MUTED, font=("Segoe UI", 9, "bold"), anchor="w")
        self.rbx_live_lbl.pack(fill="x")
        self.rbx_bridge_lbl = tk.Label(
            lv_in, text=f"○ Live-Bridge bereit auf 127.0.0.1:{self.roblox_bridge.port} (wartet auf Roblox-Skript)",
            bg=CARD, fg=GOLD, font=("Segoe UI", 8, "bold"), anchor="w"
        )
        self.rbx_bridge_lbl.pack(fill="x", pady=(2, 0))
        self.rbx_status_lbl = tk.Label(lv_in, text="Pruefe lokale Installation...", bg=CARD, fg=MUTED, font=("Segoe UI", 7), anchor="w")
        self.rbx_status_lbl.pack(fill="x", pady=(2, 0))

        # Admin & Fly Konfiguration
        cfg = tk.Frame(left, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        cfg.pack(fill="both", expand=True, padx=14, pady=(0, 6))
        tk.Label(cfg, text="ADMIN, FLY & CLIENT KONFIGURATION", bg=SUB_CARD, fg=MAGENTA, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        c_in = tk.Frame(cfg, bg=CARD)
        c_in.pack(fill="both", expand=True, padx=12, pady=7)

        tk.Label(c_in, text="Admin-Namen (Roblox-Benutzernamen, mit Komma getrennt):", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        adm_e = tk.Entry(c_in, textvariable=self.roblox_admins_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold"))
        adm_e.pack(fill="x", ipady=4, pady=(2, 6))
        adm_e.bind("<FocusOut>", lambda _e: self.save_config())

        row_k = tk.Frame(c_in, bg=CARD)
        row_k.pack(fill="x", pady=(0, 3))
        tk.Label(row_k, text="Fly-Taste:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        for fk in ("F", "E", "G", "LeftAlt"):
            tk.Radiobutton(
                row_k, text=fk, variable=self.roblox_fly_key_var, value=fk, command=self.save_config,
                bg=CARD, fg=GREEN, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=GREEN,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(side="left", padx=3)

        row_p = tk.Frame(c_in, bg=CARD)
        row_p.pack(fill="x", pady=(0, 3))
        tk.Label(row_p, text="Admin-Panel:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        for pk in ("RightShift", "F4", "M", "P"):
            tk.Radiobutton(
                row_p, text=pk, variable=self.roblox_panel_key_var, value=pk, command=self.save_config,
                bg=CARD, fg=MAGENTA, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=MAGENTA,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(side="left", padx=3)

        row_s = tk.Frame(c_in, bg=CARD)
        row_s.pack(fill="x", pady=(0, 3))
        tk.Label(row_s, text="Flug-Tempo:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        for spd in (40, 65, 95, 140):
            tk.Radiobutton(
                row_s, text=f"{spd}", variable=self.roblox_fly_speed_var, value=spd, command=self.save_config,
                bg=CARD, fg=CYAN, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=CYAN,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(side="left", padx=4)

        tk.Checkbutton(
            c_in, text="Noclip beim Fliegen (durch Waende & Boeden fliegen)",
            variable=self.roblox_noclip_var, command=self.save_config,
            bg=CARD, fg=TEXT, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=TEXT,
            font=("Segoe UI", 8, "bold"), cursor="hand2"
        ).pack(anchor="w", pady=(1, 4))

        tk.Frame(c_in, bg=BORDER_DIM, height=1).pack(fill="x", pady=4)

        row_fps = tk.Frame(c_in, bg=CARD)
        row_fps.pack(fill="x", pady=(2, 0))
        tk.Label(row_fps, text="FPS-Limit:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        for fps_val, fps_lbl in ((60, "60"), (120, "120"), (240, "240"), (999, "Max")):
            tk.Radiobutton(
                row_fps, text=fps_lbl, variable=self.roblox_fps_var, value=fps_val, command=self.save_config,
                bg=CARD, fg=GOLD, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=GOLD,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(side="left", padx=3)
        self.make_btn(row_fps, "FPS setzen", self.apply_roblox_fps, bg=SUB_CARD, fg=GOLD).pack(side="right")

        # ================= RECHTE SPALTE: IN-GAME OVERLAY (OHNE SERVER!) + CLIENT-ONLY PANEL =================
        right = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        # 1. IN-GAME PIXCLIENT OVERLAY PANEL (FUNKTIONIERT DIREKT UEBER JEDEM ROBLOX-SPIEL — KEIN STUDIO!)
        ov_card = tk.Frame(right, bg=CARD, highlightbackground=GREEN, highlightthickness=1)
        ov_card.pack(fill="x", padx=14, pady=(10, 7))
        tk.Label(ov_card, text="IN-GAME PIXCLIENT PANEL (DIREKT UEBER ROBLOX — KEIN SERVER NOETIG!)", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        ov_in = tk.Frame(ov_card, bg=CARD)
        ov_in.pack(fill="x", padx=12, pady=8)

        tk.Button(
            ov_in, text="⚡  IN-GAME PANEL UEBER ROBLOX OEFFNEN  [Rechte Shift]",
            command=self.ingame_overlay.toggle,
            bg=GREEN, fg="#06190f", activebackground="#59ffb0", activeforeground="#06190f",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=9
        ).pack(fill="x", pady=(0, 6))

        # Live Toggle-Buttons direkt fuer jedes Roblox-Spiel
        m_grid = tk.Frame(ov_in, bg=CARD)
        m_grid.pack(fill="x", pady=(0, 4))
        for ci in range(3):
            m_grid.grid_columnconfigure(ci, weight=1, uniform="mcol")

        self.rbx_afk_btn = tk.Button(
            m_grid, text="Anti-AFK [F7]: AUS", command=self.toggle_rbx_antiafk,
            bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=7
        )
        self.rbx_afk_btn.grid(row=0, column=0, sticky="ew", padx=(0, 3))

        self.rbx_jump_btn = tk.Button(
            m_grid, text="Auto-Jump [F8]: AUS", command=self.toggle_rbx_autojump,
            bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=7
        )
        self.rbx_jump_btn.grid(row=0, column=1, sticky="ew", padx=3)

        self.rbx_click_btn = tk.Button(
            m_grid, text="Clicker [F6]: AUS", command=self.toggle_rbx_autoclick,
            bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=7
        )
        self.rbx_click_btn.grid(row=0, column=2, sticky="ew", padx=(3, 0))

        # 2. STANDALONE CLIENT-ONLY IN-GAME PANEL (FLY [F], NOCLIP, SPEED, JUMP, ESP — KEIN SERVER-SKRIPT!)
        cli_card = tk.Frame(right, bg=CARD, highlightbackground=CYAN, highlightthickness=1)
        cli_card.pack(fill="x", padx=14, pady=(0, 7))
        tk.Label(cli_card, text="CLIENT-ONLY IN-GAME PANEL (FLY [F], NOCLIP, SPEED, ESP — OHNE SERVER)", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        cl_in = tk.Frame(cli_card, bg=CARD)
        cl_in.pack(fill="x", padx=12, pady=8)

        cl_desc = tk.Label(
            cl_in,
            text="Benoetigt KEIN Server-Skript in ServerScriptService! Erstellt das Neon PixClient Panel direkt lokal im Spiel: Fly [F], Noclip, WalkSpeed (16-150), JumpPower, Infinite Jump, Spieler-ESP, Goto & Lokal Ausblenden.",
            bg=CARD, fg=TEXT, font=("Segoe UI", 8), justify="left", anchor="w"
        )
        cl_desc.pack(fill="x", pady=(0, 7))
        cl_in.bind("<Configure>", lambda e: cl_desc.configure(wraplength=max(220, e.width - 10)))

        cl_btns = tk.Frame(cl_in, bg=CARD)
        cl_btns.pack(fill="x")
        cl_btns.grid_columnconfigure(0, weight=1)
        cl_btns.grid_columnconfigure(1, weight=1)

        tk.Button(
            cl_btns, text="📋  Client-Only Panel kopieren (Fly/ESP)",
            command=self.copy_roblox_standalone_script,
            bg=ACCENT, fg="#ffffff", font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=8
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4))

        tk.Button(
            cl_btns, text="💾  Als .lua speichern...",
            command=self.save_roblox_standalone_script,
            bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=8,
            highlightbackground=CYAN, highlightthickness=1
        ).grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # 3. OPTIONAL: EIGENE ROBLOX-SPIELE (NUR FUER ECHTE SERVER-KICKS / BANS + LIVE BRIDGE)
        srv_card = tk.Frame(right, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        srv_card.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        tk.Label(srv_card, text="OPTIONAL: SERVER-ADMIN (KICK / BAN IN EIGENEN ROBLOX-SPIELEN)", bg=SUB_CARD, fg=MAGENTA, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        sv_in = tk.Frame(srv_card, bg=CARD)
        sv_in.pack(fill="both", expand=True, padx=12, pady=7)

        self.rbx_players_lbl = tk.Label(sv_in, text="Server-Bridge: Optional fuer eigene Spiele (Kick/Ban erfordert Server-Rechte)", bg=CARD, fg=MUTED, font=("Segoe UI", 8), anchor="w")
        self.rbx_players_lbl.pack(fill="x", pady=(0, 5))

        inp_row = tk.Frame(sv_in, bg=CARD)
        inp_row.pack(fill="x", pady=(0, 5))
        inp_row.grid_columnconfigure(0, weight=1)
        inp_row.grid_columnconfigure(1, weight=1)
        tk.Entry(inp_row, textvariable=self.rbx_target_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 8, "bold")).grid(row=0, column=0, sticky="ew", ipady=3, padx=(0, 4))
        tk.Entry(inp_row, textvariable=self.rbx_reason_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 8, "bold")).grid(row=0, column=1, sticky="ew", ipady=3, padx=(4, 0))

        sv_btns = tk.Frame(sv_in, bg=CARD)
        sv_btns.pack(fill="x", pady=(0, 4))
        for ci in range(4):
            sv_btns.grid_columnconfigure(ci, weight=1, uniform="svb")
        for idx, (lbl, col, cmd) in enumerate([
            ("Fly AN", "#1ca86c", lambda: self.send_roblox_bridge_cmd("fly", "on", str(self.roblox_fly_speed_var.get()))),
            ("Kick", "#c96f1e", lambda: self.send_roblox_bridge_cmd("kick", self.rbx_reason_var.get())),
            ("Ban", "#c92a44", lambda: self.send_roblox_bridge_cmd("ban", self.rbx_reason_var.get())),
            ("📦 .rbxmx", "#5935ab", self.export_roblox_rbxmx),
        ]):
            tk.Button(
                sv_btns, text=lbl, command=cmd, bg=col, fg="#ffffff",
                font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=6
            ).grid(row=0, column=idx, sticky="ew", padx=2)

        self.rbx_ack_lbl = tk.Label(sv_in, text="Hinweis: Fremde Server blockieren Kick/Ban per FilteringEnabled — fuer Fly/AFK/Panel oben nutzen!", bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 7, "bold"), anchor="w", padx=8, pady=4)
        self.rbx_ack_lbl.pack(fill="x", side="bottom")

    # ------------------------------------------------------------------
    # GLOBALE IN-GAME HOTKEYS (RIGHTSHIFT, F6, F7, F8) & ROBLOX MAKRO-WORKER
    # ------------------------------------------------------------------
    def _global_hotkey_and_macro_worker(self):
        """
        Ueberwacht globale Hotkeys (Rechte Shift = In-Game Panel, F6 = Clicker, F7 = Anti-AFK, F8 = Auto-Jump)
        und fuehrt aktive Hilfen AUSSCHLIESSLICH dann aus, wenn das Roblox-Fenster im Vordergrund ist!
        """
        VK_RSHIFT = 0xA1
        VK_F6 = 0x75
        VK_F7 = 0x76
        VK_F8 = 0x77
        VK_SPACE = 0x20

        prev_rs = prev_f6 = prev_f7 = prev_f8 = False
        last_click_t = 0.0
        last_jump_t = 0.0
        last_afk_t = 0.0

        while not self._rbx_monitor_stop.is_set():
            now = time.perf_counter()
            if sys.platform == "win32":
                rs = win32_key_down(VK_RSHIFT)
                f6 = win32_key_down(VK_F6)
                f7 = win32_key_down(VK_F7)
                f8 = win32_key_down(VK_F8)

                if rs and not prev_rs and (is_roblox_foreground_window() or self.ingame_overlay.visible):
                    self.root.after(0, self.ingame_overlay.toggle)
                if f6 and not prev_f6:
                    self.root.after(0, self.toggle_rbx_autoclick)
                if f7 and not prev_f7:
                    self.root.after(0, self.toggle_rbx_antiafk)
                if f8 and not prev_f8:
                    self.root.after(0, self.toggle_rbx_autojump)

                prev_rs, prev_f6, prev_f7, prev_f8 = rs, f6, f7, f8

                if is_roblox_foreground_window():
                    if self.rbx_autoclick_var.get():
                        cps = max(1, min(25, int(self.rbx_cps_var.get())))
                        if (now - last_click_t) >= (1.0 / cps):
                            last_click_t = now
                            win32_left_click()
                    if self.rbx_autojump_var.get() and (now - last_jump_t) >= 0.45:
                        last_jump_t = now
                        win32_tap_key(VK_SPACE)
                    if self.rbx_antiafk_var.get() and (now - last_afk_t) >= 45.0:
                        last_afk_t = now
                        win32_tap_key(VK_SPACE)

            self._rbx_monitor_stop.wait(0.03)

    def _update_macro_buttons(self):
        afk = self.rbx_antiafk_var.get()
        jmp = self.rbx_autojump_var.get()
        clk = self.rbx_autoclick_var.get()
        try:
            if hasattr(self, "rbx_afk_btn") and self.rbx_afk_btn.winfo_exists():
                self.rbx_afk_btn.configure(text=f"Anti-AFK [F7]: {'AN' if afk else 'AUS'}", bg="#18593a" if afk else SUB_CARD, fg=GREEN if afk else TEXT)
            if hasattr(self, "rbx_jump_btn") and self.rbx_jump_btn.winfo_exists():
                self.rbx_jump_btn.configure(text=f"Auto-Jump [F8]: {'AN' if jmp else 'AUS'}", bg="#18593a" if jmp else SUB_CARD, fg=GREEN if jmp else TEXT)
            if hasattr(self, "rbx_click_btn") and self.rbx_click_btn.winfo_exists():
                self.rbx_click_btn.configure(text=f"Clicker [F6]: {'AN' if clk else 'AUS'}", bg="#6b1d35" if clk else SUB_CARD, fg=GOLD if clk else TEXT)
        except Exception:
            pass
        if hasattr(self, "ingame_overlay"):
            self.ingame_overlay.refresh()

    def toggle_rbx_antiafk(self):
        self.rbx_antiafk_var.set(not self.rbx_antiafk_var.get())
        self._update_macro_buttons()
        self.set_status(f"Roblox Anti-AFK [F7]: {'AN' if self.rbx_antiafk_var.get() else 'AUS'}", ok=self.rbx_antiafk_var.get())

    def toggle_rbx_autojump(self):
        self.rbx_autojump_var.set(not self.rbx_autojump_var.get())
        self._update_macro_buttons()
        self.set_status(f"Roblox Auto-Jump [F8]: {'AN' if self.rbx_autojump_var.get() else 'AUS'}", ok=self.rbx_autojump_var.get())

    def toggle_rbx_autoclick(self):
        self.rbx_autoclick_var.set(not self.rbx_autoclick_var.get())
        self._update_macro_buttons()
        self.set_status(f"Roblox Auto-Clicker [F6]: {'AN' if self.rbx_autoclick_var.get() else 'AUS'}", ok=self.rbx_autoclick_var.get())

    def copy_roblox_standalone_script(self):
        self.save_config()
        code = generate_roblox_standalone_client_luau(
            self.roblox_fly_key_var.get(),
            self.roblox_panel_key_var.get(),
            int(self.roblox_fly_speed_var.get()),
            bool(self.roblox_noclip_var.get()),
        )
        self.root.clipboard_clear()
        self.root.clipboard_append(code)
        self.set_status("Client-Only Fly+ESP Panel kopiert (kein Server-Skript noetig)!", ok=True)

    def save_roblox_standalone_script(self):
        self.save_config()
        save_path = filedialog.asksaveasfilename(
            title="PixClient_InGamePanel_ClientOnly.lua speichern",
            defaultextension=".lua",
            initialfile="PixClient_InGamePanel_ClientOnly.lua",
            filetypes=[("Luau Skript (*.lua)", "*.lua"), ("Alle Dateien", "*.*")]
        )
        if not save_path:
            return
        code = generate_roblox_standalone_client_luau(
            self.roblox_fly_key_var.get(),
            self.roblox_panel_key_var.get(),
            int(self.roblox_fly_speed_var.get()),
            bool(self.roblox_noclip_var.get()),
        )
        try:
            Path(save_path).write_text(code, encoding="utf-8")
            self.set_status(f"Client-Only Panel gespeichert: {Path(save_path).name}", ok=True)
        except Exception as e:
            self.set_status(f"Speichern fehlgeschlagen: {e}", error=True)

    # ------------------------------------------------------------------
    # ROBLOX LIVE MONITOR & BRIDGE COMMUNICATION
    # ------------------------------------------------------------------
    def _roblox_monitor_worker(self):
        """Laeuft leise im Hintergrund (auch im System-Tray!) und erkennt Roblox Player, Studio & aktives Spiel."""
        while not self._rbx_monitor_stop.is_set():
            p_run, s_run = detect_running_roblox_processes()
            log_info = parse_latest_roblox_log() if (p_run or s_run) else {"in_game": False, "place_id": ""}
            snap = self.roblox_bridge.get_snapshot()
            self.rbx_live_state = {
                "player_running": p_run,
                "studio_running": s_run,
                "in_game": bool(log_info.get("in_game")) if p_run else False,
                "place_id": snap["place_id"] or log_info.get("place_id", ""),
                "place_name": snap["place_name"],
                "bridge_connected": snap["connected"],
                "players": snap["players"],
                "last_ack": snap["last_ack"],
                "port": snap["port"],
            }
            self._rbx_monitor_stop.wait(1.6)

    def _poll_roblox_live_ui(self):
        if self._closing:
            return
        try:
            st = self.rbx_live_state
            b_conn = st.get("bridge_connected", False)
            p_run = st.get("player_running", False)
            s_run = st.get("studio_running", False)
            in_game = st.get("in_game", False)
            place_id = st.get("place_id", "")
            players = st.get("players", [])

            # Header-Badge (auf ALLEN Tabs sichtbar!)
            if hasattr(self, "header_rbx_badge") and self.header_rbx_badge.winfo_exists():
                if b_conn:
                    self.header_rbx_badge.configure(
                        text=f"● ROBLOX BRIDGE LIVE ({len(players)} Spieler)",
                        fg=GREEN
                    )
                elif p_run and in_game:
                    pid_txt = f" (Place {place_id})" if place_id else ""
                    self.header_rbx_badge.configure(text=f"● ROBLOX IM SPIEL{pid_txt}", fg=GREEN)
                elif p_run:
                    self.header_rbx_badge.configure(text="● ROBLOX PLAYER OFFEN", fg=CYAN)
                elif s_run:
                    self.header_rbx_badge.configure(text="● ROBLOX STUDIO OFFEN", fg=CYAN)
                else:
                    self.header_rbx_badge.configure(text="○ ROBLOX: NICHT GESTARTET", fg=MUTED)

            # Detail-Status im Roblox-Tab
            if hasattr(self, "rbx_live_lbl") and self.rbx_live_lbl.winfo_exists():
                if b_conn:
                    place_label = st.get("place_name") or (f"Place {place_id}" if place_id else "Roblox")
                    self.rbx_live_lbl.configure(text=f"● DRINNE & VERBUNDEN: {place_label}", fg=GREEN)
                    self.rbx_bridge_lbl.configure(
                        text=f"✔ Live-Bridge aktiv auf 127.0.0.1:{st.get('port', ROBLOX_BRIDGE_PORT)} — Befehle werden sofort ausgefuehrt!",
                        fg=GREEN
                    )
                    plist = ", ".join(players) if players else "Keine Spieler"
                    self.rbx_players_lbl.configure(text=f"Live Spieler im Server ({len(players)}): {plist}", fg=CYAN)
                    if players and not self.rbx_target_var.get().strip():
                        self.rbx_target_var.set(players[0])
                elif p_run and in_game:
                    pid_txt = f"Place-ID: {place_id}" if place_id else "Aktive Runde"
                    self.rbx_live_lbl.configure(text=f"● DU BIST IN ROBLOX PLAYER ({pid_txt})", fg=GREEN)
                    self.rbx_bridge_lbl.configure(
                        text=f"○ Bridge 127.0.0.1:{st.get('port', ROBLOX_BRIDGE_PORT)} wartet (nur aktiv in Spielen mit PixAdminServer)",
                        fg=GOLD
                    )
                    self.rbx_players_lbl.configure(text="Verbundene Spieler: (Bridge nicht verbunden — fremdes Spiel oder HTTP aus)", fg=MUTED)
                elif p_run:
                    self.rbx_live_lbl.configure(text="● ROBLOX PLAYER GEÖFFNET (Lobby / Startbildschirm)", fg=CYAN)
                    self.rbx_bridge_lbl.configure(text=f"○ Live-Bridge lauscht auf 127.0.0.1:{st.get('port', ROBLOX_BRIDGE_PORT)}", fg=GOLD)
                elif s_run:
                    self.rbx_live_lbl.configure(text="● ROBLOX STUDIO GEÖFFNET (klicke dort auf Play!)", fg=CYAN)
                    self.rbx_bridge_lbl.configure(
                        text=f"○ Live-Bridge bereit auf 127.0.0.1:{st.get('port', ROBLOX_BRIDGE_PORT)} (HTTP Requests in Studio aktivieren!)",
                        fg=GOLD
                    )
                else:
                    self.rbx_live_lbl.configure(text="○ NICHT IN ROBLOX — starte Roblox Player oder Studio", fg=MUTED)
                    self.rbx_bridge_lbl.configure(text=f"○ Live-Bridge bereit auf 127.0.0.1:{st.get('port', ROBLOX_BRIDGE_PORT)}", fg=MUTED)
                    self.rbx_players_lbl.configure(text="Verbundene Spieler: (starte dein Spiel mit PixAdminServer)", fg=MUTED)

                if st.get("last_ack"):
                    self.rbx_ack_lbl.configure(text=f"Bridge-Log: {st['last_ack']}", fg=GREEN)
        except Exception:
            pass

        try:
            pending_of = self.roblox_bridge.consume_pending_openfront_ui_sync()
            if isinstance(pending_of, dict):
                if pending_of.get("strategy") in OPENFRONT_STRATEGIES:
                    self.of_strategy_var.set(pending_of["strategy"])
                if "enabled" in pending_of:
                    self.of_enabled_var.set(bool(pending_of["enabled"]))
                if pending_of.get("alliance_mode") in ("ai", "manual", "accept", "ignore", "reject"):
                    self.of_ally_mode_var.set(pending_of["alliance_mode"])
                if "auto_control" in pending_of:
                    self.of_auto_control_var.set(bool(pending_of["auto_control"]))
                if "auto_build" in pending_of:
                    self.of_auto_build_var.set(bool(pending_of["auto_build"]))
                if "troop_ratio" in pending_of:
                    self.of_troop_ratio_var.set(int(pending_of["troop_ratio"]))
                if "attack_ratio" in pending_of:
                    self.of_attack_ratio_var.set(int(pending_of["attack_ratio"]))
                if "max_allies" in pending_of:
                    self.of_max_allies_var.set(int(pending_of["max_allies"]))
                self._refresh_openfront_ui()

            of = self.roblox_bridge.get_openfront_snapshot()
            of_st = getattr(self, "of_steam_state", {})
            if hasattr(self, "of_live_badge") and self.of_live_badge.winfo_exists():
                if of_st.get("cdp_connected") or (of.get("connected") and of.get("source") == "steam"):
                    self.of_live_badge.configure(text="● STEAM OPENFRONT LIVE", fg=GREEN)
                elif of.get("connected"):
                    self.of_live_badge.configure(text="● BROWSER OPENFRONT LIVE", fg=GREEN)
                elif of_st.get("running"):
                    self.of_live_badge.configure(text="● STEAM LAEUFT (PORT 9222 AUS)", fg=GOLD)
                else:
                    self.of_live_badge.configure(text="○ BEREIT (STEAM & BROWSER)", fg=GOLD)

                if of.get("connected"):
                    self.of_stats_lbl.configure(
                        text=(
                            f"Allianzen: ✔ {of.get('allies_accepted', 0)} Angenommen • "
                            f"⏸ {of.get('allies_ignored', 0)} Ignoriert • "
                            f"✖ {of.get('allies_rejected', 0)} Abgelehnt • "
                            f"✉ {of.get('allies_sent', 0)} Gesendet\n"
                            f"Gebaut: {of.get('buildings_built', 0)}  •  "
                            f"Expansionen: {of.get('expansions', 0)}  •  "
                            f"Gold: {of.get('gold', '—')}  •  "
                            f"Gewinnchance: ~{of.get('win_chance', OPENFRONT_STRATEGIES.get(self.of_strategy_var.get(), {}).get('win_chance', 65))}%"
                        ),
                        fg=TEXT
                    )
                    if of.get("last_action"):
                        self.of_log_lbl.configure(text=f"Letzte Aktion: {of['last_action']}", fg=GREEN)

            if hasattr(self, "of_steam_lbl") and self.of_steam_lbl.winfo_exists():
                if of_st.get("cdp_connected"):
                    self.of_steam_lbl.configure(
                        text=f"✔ Steam OpenFront verbunden (CDP Port {of_st.get('cdp_port', OPENFRONT_CDP_PORT)}) — steuert live im Spiel!",
                        fg=GREEN
                    )
                elif of_st.get("running"):
                    self.of_steam_lbl.configure(
                        text="⚠ Steam OpenFront laeuft ohne Debug-Port — klicke links 'STEAM OPENFRONT STARTEN' oder setze Startoption!",
                        fg=GOLD
                    )
                elif of_st.get("installed"):
                    self.of_steam_lbl.configure(
                        text="✔ Steam OpenFront gefunden (AppID 3560670) — klicke links auf 'STEAM OPENFRONT STARTEN'!",
                        fg=CYAN
                    )
                else:
                    self.of_steam_lbl.configure(
                        text="• Steam OpenFront ueber 'STEAM OPENFRONT STARTEN' oeffnen (AppID 3560670) oder Browser nutzen.",
                        fg=MUTED
                    )

            if (of.get("connected") or of_st.get("cdp_connected")) and hasattr(self, "header_rbx_badge") and self.header_rbx_badge.winfo_exists():
                if not self.rbx_live_state.get("bridge_connected") and not self.rbx_live_state.get("player_running"):
                    s_lbl = OPENFRONT_STRATEGIES.get(self.of_strategy_var.get(), {}).get("name", "OpenFront")
                    mode_tag = "STEAM" if (of_st.get("cdp_connected") or of.get("source") == "steam") else "WEB"
                    self.header_rbx_badge.configure(text=f"● OPENFRONT {mode_tag} LIVE ({s_lbl})", fg=GREEN)
        except Exception:
            pass
        try:
            if hasattr(self, "ingame_overlay") and self.ingame_overlay.visible:
                self.ingame_overlay.refresh()
        except Exception:
            pass
        if not self._closing:
            self.root.after(1000, self._poll_roblox_live_ui)

    def send_roblox_bridge_cmd(self, action: str, arg1: str = "", arg2: str = "", override_target: str = None):
        target = override_target.strip() if override_target is not None else self.rbx_target_var.get().strip()
        self.roblox_bridge.enqueue_command(action, target, arg1, arg2)
        if self.rbx_live_state.get("bridge_connected"):
            msg = f"Gesendet an Roblox: {action.upper()} ({target or 'Du'})"
            self.set_status(msg, ok=True)
            if hasattr(self, "rbx_ack_lbl"):
                self.rbx_ack_lbl.configure(text=f"Bridge-Log: {msg}...", fg=CYAN)
        else:
            self.set_status(
                "Befehl in Warteschlange — verbinde erst dein Spiel per 1-Klick .rbxmx in Roblox Studio (HTTP Requests AN)!",
                error=True
            )

    def _refresh_roblox_status(self):
        if not hasattr(self, "rbx_status_lbl"):
            return
        player_exe = find_roblox_executable("RobloxPlayerBeta.exe")
        studio_exe = find_roblox_executable("RobloxStudioBeta.exe")
        parts = [
            "✔ Roblox Player installiert" if player_exe else "• Roblox Player nicht gefunden",
            "✔ Roblox Studio installiert" if studio_exe else "• Roblox Studio nicht gefunden",
        ]
        self.rbx_status_lbl.configure(text="   |   ".join(parts), fg=GREEN if (player_exe or studio_exe) else GOLD)

    def apply_roblox_fps(self):
        self.save_config()
        fps = int(self.roblox_fps_var.get())
        updated = apply_roblox_fps_fflags(fps)
        if updated > 0:
            self.set_status(f"Roblox FPS-Limit ({fps} FPS) in {updated} Installation(en) uebernommen!", ok=True)
        else:
            self.set_status("Kein lokaler Roblox-Player-Ordner gefunden (erst Roblox einmal starten).", error=True)

    def launch_roblox_player(self):
        exe = find_roblox_executable("RobloxPlayerBeta.exe")
        try:
            if exe and exe.exists():
                subprocess.Popen([str(exe)], close_fds=True)
            else:
                webbrowser.open("https://www.roblox.com/home")
            self.set_status("Roblox Player gestartet! Live-Erkennung ueberwacht dein Spiel im Hintergrund.", ok=True)
        except Exception as e:
            self.set_status(f"Roblox Player konnte nicht gestartet werden: {e}", error=True)

    def launch_roblox_studio(self):
        exe = find_roblox_executable("RobloxStudioBeta.exe")
        try:
            if exe and exe.exists():
                subprocess.Popen([str(exe)], close_fds=True)
            else:
                webbrowser.open("https://create.roblox.com/")
            self.set_status("Roblox Studio gestartet! Ziehe die .rbxmx Datei in ServerScriptService & aktiviere HTTP Requests.", ok=True)
        except Exception as e:
            self.set_status(f"Roblox Studio konnte nicht gestartet werden: {e}", error=True)

    def copy_roblox_server_script(self):
        self.save_config()
        code = generate_roblox_server_luau(
            self.roblox_admins_var.get(),
            int(self.roblox_fly_speed_var.get()),
            bool(self.roblox_noclip_var.get()),
            self.roblox_bridge.port,
        )
        self.root.clipboard_clear()
        self.root.clipboard_append(code)
        self.set_status("Roblox Server+Bridge Skript kopiert! In Roblox Studio unter ServerScriptService einfuegen.", ok=True)

    def copy_roblox_client_script(self):
        self.save_config()
        code = generate_roblox_client_luau(
            self.roblox_fly_key_var.get(),
            self.roblox_panel_key_var.get(),
            int(self.roblox_fly_speed_var.get()),
            bool(self.roblox_noclip_var.get()),
        )
        self.root.clipboard_clear()
        self.root.clipboard_append(code)
        self.set_status("Roblox Client Fly+GUI Skript kopiert! Unter StarterPlayerScripts einfuegen.", ok=True)

    def export_roblox_rbxmx(self):
        self.save_config()
        save_path = filedialog.asksaveasfilename(
            title="PixClientRobloxAdmin.rbxmx speichern",
            defaultextension=".rbxmx",
            initialfile="PixClientRobloxAdmin.rbxmx",
            filetypes=[("Roblox Modell (*.rbxmx)", "*.rbxmx"), ("Alle Dateien", "*.*")]
        )
        if not save_path:
            return
        srv_code = generate_roblox_server_luau(
            self.roblox_admins_var.get(),
            int(self.roblox_fly_speed_var.get()),
            bool(self.roblox_noclip_var.get()),
            self.roblox_bridge.port,
        )
        cli_code = generate_roblox_client_luau(
            self.roblox_fly_key_var.get(),
            self.roblox_panel_key_var.get(),
            int(self.roblox_fly_speed_var.get()),
            bool(self.roblox_noclip_var.get()),
        )
        rbxmx = generate_roblox_rbxmx_model(srv_code, cli_code)
        try:
            p = Path(save_path)
            p.write_text(rbxmx, encoding="utf-8")
            self.set_status(f"Gespeichert: {p.name} — ziehe die Datei jetzt in Roblox Studio unter ServerScriptService!", ok=True)
            messagebox.showinfo(
                "1-Klick Roblox Modell erstellt!",
                f"Datei gespeichert:\n{p}\n\n"
                "So aktivierst du Fly, Admin-Panel & Live-Bridge:\n"
                "1. Ziehe 'PixClientRobloxAdmin.rbxmx' in Roblox Studio in 'ServerScriptService'.\n"
                "2. Aktiviere unter Game Settings -> Security -> 'Allow HTTP Requests'.\n"
                "3. Klicke auf Play: Pix Client zeigt sofort '● ROBLOX BRIDGE LIVE' an und [F] / Admin-Panel funktionieren!"
            )
            self.open_folder(p.parent)
        except Exception as e:
            self.set_status(f"Speichern fehlgeschlagen: {e}", error=True)

    # ------------------------------------------------------------------
    # HINTERGRUND-MODUS & WINDOWS SYSTEM-TRAY
    # ------------------------------------------------------------------
    def _ensure_tray_icon(self):
        if not HAS_TRAY or not HAS_PIL or self.tray_icon is not None:
            return
        try:
            icon_img = None
            for rel in ("assets/icons/icon_64.png", "assets/mc_profile_icon.png", "assets/logo_small.png"):
                p = resource_path(rel)
                if p.exists():
                    icon_img = Image.open(p).convert("RGBA").resize((64, 64), Image.Resampling.LANCZOS)
                    break
            if icon_img is None:
                icon_img = Image.new("RGBA", (64, 64), (140, 45, 225, 255))

            menu = pystray.Menu(
                pystray.MenuItem("Pix Client oeffnen", lambda _i, _it: self.root.after(0, self.restore_from_background), default=True),
                pystray.MenuItem("Minecraft Tab", lambda _i, _it: self.root.after(0, lambda: (self.restore_from_background(), self.switch_game_tab("minecraft")))),
                pystray.MenuItem("Roblox Tab (Live)", lambda _i, _it: self.root.after(0, lambda: (self.restore_from_background(), self.switch_game_tab("roblox")))),
                pystray.MenuItem("OpenFront • Full Self Front", lambda _i, _it: self.root.after(0, lambda: (self.restore_from_background(), self.switch_game_tab("openfront")))),
                pystray.MenuItem("In-Game Panel ein/aus [RightShift]", lambda _i, _it: self.root.after(0, self.ingame_overlay.toggle)),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Beenden", lambda _i, _it: self.root.after(0, self.force_quit_app)),
            )
            self.tray_icon = pystray.Icon("PixClientLauncher", icon_img, f"Pix Client {APP_VERSION} (Im Hintergrund aktiv)", menu)
            self.tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True, name="PixSystemTray")
            self.tray_thread.start()
        except Exception:
            self.tray_icon = None

    def _stop_tray_icon(self):
        if self.tray_icon is not None:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
            self.tray_icon = None

    def minimize_to_background(self):
        """Versteckt den Launcher in den Windows System-Tray; Roblox Live-Monitor & Bridge laufen weiter."""
        self.save_config()
        if HAS_TRAY and HAS_PIL:
            self._ensure_tray_icon()
            self.window_hidden_to_tray = True
            try:
                self.root.withdraw()
            except Exception:
                pass
            try:
                if self.tray_icon is not None:
                    self.tray_icon.notify("Pix Client laeuft im Hintergrund weiter (Klick aufs Symbol zum Oeffnen).", "Pix Client v1")
            except Exception:
                pass
        else:
            # Fallback falls pystray lokal nicht installiert ist
            self.set_status("Pix Client minimiert — Roblox Monitor & Bridge laufen im Hintergrund weiter.", ok=True)
            try:
                self.root.iconify()
            except Exception:
                pass

    def restore_from_background(self):
        self.window_hidden_to_tray = False
        try:
            self.root.deiconify()
            self.root.state("normal")
            self.root.lift()
            self.root.focus_force()
            self.draw_skin_stage()
        except Exception:
            pass

    # ------------------------------------------------------------------
    # TAB 3: OPENFRONT • FULL SELF FRONT (STRATEGIEN, ALLIANZEN, BAUEN & LIVE BRIDGE)
    # ------------------------------------------------------------------
    def _get_openfront_cfg_dict(self) -> dict:
        return {
            "enabled": bool(self.of_enabled_var.get()),
            "strategy": self.of_strategy_var.get(),
            "alliance_mode": self.of_ally_mode_var.get(),
            "auto_control": bool(self.of_auto_control_var.get()),
            "auto_alliance_decide": bool(self.of_auto_ally_decide_var.get()),
            "auto_alliance_send": bool(self.of_auto_ally_send_var.get()),
            "max_allies": int(self.of_max_allies_var.get()),
            "auto_build": bool(self.of_auto_build_var.get()),
            "build_city": bool(self.of_build_city_var.get()),
            "build_port": bool(self.of_build_port_var.get()),
            "build_factory": bool(self.of_build_factory_var.get()),
            "build_defense": bool(self.of_build_defense_var.get()),
            "build_sam": bool(self.of_build_sam_var.get()),
            "build_silo": bool(self.of_build_silo_var.get()),
            "troop_ratio": int(self.of_troop_ratio_var.get()),
            "attack_ratio": int(self.of_attack_ratio_var.get()),
        }

    def _push_openfront_config_to_bridge(self):
        if hasattr(self, "roblox_bridge") and self.roblox_bridge is not None:
            self.roblox_bridge.set_openfront_config(self._get_openfront_cfg_dict())

    def _on_openfront_option_changed(self):
        self._push_openfront_config_to_bridge()
        self.save_config()
        self._refresh_openfront_ui()

    def select_openfront_strategy(self, strat_key: str):
        if strat_key not in OPENFRONT_STRATEGIES:
            return
        st = OPENFRONT_STRATEGIES[strat_key]
        self.of_strategy_var.set(strat_key)
        self.of_troop_ratio_var.set(st["troop_ratio"])
        self.of_attack_ratio_var.set(st["attack_ratio"])
        self.of_max_allies_var.set(st["max_allies"])
        self.of_ally_mode_var.set(st.get("alliance_mode", "ai"))
        self._push_openfront_config_to_bridge()
        self.save_config()
        self._refresh_openfront_ui()
        self.set_status(f"OpenFront Strategie auf '{st['name']}' ({st['tag']}) gesetzt!", ok=True)

    def toggle_openfront_autopilot(self):
        self.of_enabled_var.set(not self.of_enabled_var.get())
        self._on_openfront_option_changed()
        state = "AKTIV" if self.of_enabled_var.get() else "PAUSIERT"
        self.set_status(f"OpenFront Full Self Front: {state}", ok=self.of_enabled_var.get())

    def _build_openfront_tab(self, parent):
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1, uniform="ofcol")
        parent.grid_columnconfigure(1, weight=1, uniform="ofcol")

        # ================= LINKE SPALTE: 4 STRATEGIE-PROFILE & START =================
        left = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        of_bar = tk.Frame(left, bg=PANEL)
        of_bar.pack(fill="x", side="bottom", padx=14, pady=(4, 10))
        of_bar.grid_columnconfigure(0, weight=1)
        of_bar.grid_columnconfigure(1, weight=1)

        self.of_master_btn = tk.Button(
            of_bar, text="▶  FULL SELF FRONT: AUS", command=self.toggle_openfront_autopilot,
            bg=GREEN, fg="#06190f", activebackground="#59ffb0", activeforeground="#06190f",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=9
        )
        self.of_master_btn.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 5))

        tk.Button(
            of_bar, text="🎮  STEAM OPENFRONT STARTEN", command=self.launch_openfront_steam,
            bg=CYAN, fg="#041924", activebackground="#67e8f9", activeforeground="#041924",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=9
        ).grid(row=1, column=0, sticky="ew", padx=(0, 4))

        tk.Button(
            of_bar, text="🌐  BROWSER (OPENFRONT.IO)", command=self.open_openfront_game,
            bg=CARD_HOVER, fg=TEXT, activebackground=ACCENT, activeforeground="#ffffff",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=9
        ).grid(row=1, column=1, sticky="ew", padx=(4, 0))

        hero = tk.Frame(left, bg=CARD, highlightbackground=GREEN, highlightthickness=1)
        hero.pack(fill="x", padx=14, pady=(10, 8))
        h_in = tk.Frame(hero, bg=CARD)
        h_in.pack(fill="x", padx=12, pady=8)

        h_top = tk.Frame(h_in, bg=CARD)
        h_top.pack(fill="x")
        tk.Label(h_top, text="OPENFRONT  •  STEAM & BROWSER KI", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 8, "bold"), padx=8, pady=2).pack(side="left")
        self.of_live_badge = tk.Label(h_top, text="○ WARTET AUF BROWSER", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 8, "bold"), padx=8, pady=2)
        self.of_live_badge.pack(side="right")

        tk.Label(h_in, text="Full Self Front", bg=CARD, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(3, 0))
        of_sub = tk.Label(
            h_in,
            text="Uebernimmt die Steuerung in OpenFront: entscheidet automatisch bei Allianz-Anfragen (Annehmen / Ignorieren / Ablehnen), sendet eigene Allianzen, baut Gebaeude und steuert Truppen & Expansion.",
            bg=CARD, fg=MUTED, font=("Segoe UI", 8), justify="left", anchor="w"
        )
        of_sub.pack(fill="x", pady=(2, 0))
        h_in.bind("<Configure>", lambda e: of_sub.configure(wraplength=max(220, e.width - 10)))

        strat_card = tk.Frame(left, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        strat_card.pack(fill="both", expand=True, padx=14, pady=(0, 6))
        tk.Label(
            strat_card, text="STRATEGIE-PROFIL WAEHLEN (LIVE IM SPIEL UMSCHALTBAR)",
            bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4
        ).pack(fill="x")

        s_grid = tk.Frame(strat_card, bg=CARD)
        s_grid.pack(fill="x", padx=10, pady=(7, 5))
        for ci in range(3):
            s_grid.grid_columnconfigure(ci, weight=1, uniform="ofst")

        for idx, skey in enumerate(("grossmacht", "militaer", "millionaer", "drehkreuz", "ausgeglichen", "du_entscheidest")):
            sdata = OPENFRONT_STRATEGIES[skey]
            box = tk.Frame(s_grid, bg=SUB_CARD, cursor="hand2", highlightbackground=BORDER_DIM, highlightthickness=1)
            box.grid(row=idx // 3, column=idx % 3, sticky="nsew", padx=3, pady=3)

            bar = tk.Frame(box, bg=sdata["color"], height=3)
            bar.pack(fill="x")
            t_lbl = tk.Label(box, text=sdata["name"], bg=SUB_CARD, fg=sdata["color"], font=("Segoe UI", 9, "bold"), anchor="w")
            t_lbl.pack(fill="x", padx=7, pady=(4, 0))
            tag_lbl = tk.Label(box, text=sdata["tag"], bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 6, "bold"), anchor="w")
            tag_lbl.pack(fill="x", padx=7)
            sub_txt = f"Siegchance ~{sdata['win_chance']}% • {'Live' if skey == 'du_entscheidest' else str(sdata['troop_ratio']) + '% Trp'}"
            stat_lbl = tk.Label(box, text=sub_txt, bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 7), anchor="w")
            stat_lbl.pack(fill="x", padx=7, pady=(1, 5))

            for w in (box, bar, t_lbl, tag_lbl, stat_lbl):
                w.bind("<Button-1>", lambda _e, k=skey: self.select_openfront_strategy(k))
            self.of_strat_cards[skey] = (box, bar, t_lbl, tag_lbl, stat_lbl, sdata["color"])

        self.of_strat_desc_lbl = tk.Label(
            strat_card, text="", bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 8),
            justify="left", anchor="nw", padx=10, pady=7
        )
        self.of_strat_desc_lbl.pack(fill="both", expand=True, padx=10, pady=(2, 8))
        strat_card.bind("<Configure>", lambda e: self.of_strat_desc_lbl.configure(wraplength=max(220, e.width - 36)))

        # ================= RECHTE SPALTE: ALLIANZ-KI, AUTO-BAU, LIVE-STATS & 1-KLICK EINBAU =================
        right = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ally_card = tk.Frame(right, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        ally_card.pack(fill="x", padx=14, pady=(10, 7))
        tk.Label(ally_card, text="STEUERUNG & AUTOMATISCHE ALLIANZ-KI", bg=SUB_CARD, fg=MAGENTA, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        al_in = tk.Frame(ally_card, bg=CARD)
        al_in.pack(fill="x", padx=12, pady=6)

        for var, txt in (
            (self.of_auto_control_var, "Steuerung uebernehmen (Expansion, Angriffe & Truppen/Arbeiter-Slider)"),
            (self.of_auto_ally_decide_var, "Allianz-Anfragen automatisch entscheiden (Annehmen / Ignorieren / Ablehnen)"),
            (self.of_auto_ally_send_var, "Eigene Allianz-Anfragen strategisch an passende Nachbarn senden"),
        ):
            tk.Checkbutton(
                al_in, text=txt, variable=var, command=self._on_openfront_option_changed,
                bg=CARD, fg=TEXT, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=TEXT,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(anchor="w", pady=1)

        row_ma = tk.Frame(al_in, bg=CARD)
        row_ma.pack(fill="x", pady=(4, 0))
        tk.Label(row_ma, text="Max. Allianzen:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        for n in (1, 2, 3, 4, 5, 6):
            tk.Radiobutton(
                row_ma, text=str(n), variable=self.of_max_allies_var, value=n, command=self._on_openfront_option_changed,
                bg=CARD, fg=CYAN, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=CYAN,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(side="left", padx=3)

        row_am = tk.Frame(al_in, bg=CARD)
        row_am.pack(fill="x", pady=(3, 0))
        tk.Label(row_am, text="Allianz-Regel:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 4))
        for am_val, am_lbl in (("ai", "KI"), ("manual", "Manuell"), ("accept", "Annehmen"), ("ignore", "Ignorieren"), ("reject", "Ablehnen")):
            tk.Radiobutton(
                row_am, text=am_lbl, variable=self.of_ally_mode_var, value=am_val, command=self._on_openfront_option_changed,
                bg=CARD, fg=MAGENTA, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=MAGENTA,
                font=("Segoe UI", 7, "bold"), cursor="hand2"
            ).pack(side="left", padx=2)

        bld_card = tk.Frame(right, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        bld_card.pack(fill="x", padx=14, pady=(0, 7))
        tk.Label(bld_card, text="AUTOMATISCHES BAUEN (REIHENFOLGE NACH STRATEGIE)", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        bl_in = tk.Frame(bld_card, bg=CARD)
        bl_in.pack(fill="x", padx=12, pady=6)

        tk.Checkbutton(
            bl_in, text="Auto-Bau aktivieren (baut automatisch sobald genug Gold verfuegbar ist)",
            variable=self.of_auto_build_var, command=self._on_openfront_option_changed,
            bg=CARD, fg=GOLD, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=GOLD,
            font=("Segoe UI", 8, "bold"), cursor="hand2"
        ).pack(anchor="w", pady=(0, 4))

        b_grid = tk.Frame(bl_in, bg=CARD)
        b_grid.pack(fill="x")
        for idx, (var, lbl) in enumerate((
            (self.of_build_city_var, "Stadt (City)"),
            (self.of_build_port_var, "Hafen (Port)"),
            (self.of_build_factory_var, "Fabrik (Factory)"),
            (self.of_build_defense_var, "Verteidigung"),
            (self.of_build_sam_var, "Flugabwehr (SAM)"),
            (self.of_build_silo_var, "Raketensilo"),
        )):
            tk.Checkbutton(
                b_grid, text=lbl, variable=var, command=self._on_openfront_option_changed,
                bg=CARD, fg=TEXT, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=TEXT,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).grid(row=idx // 3, column=idx % 3, sticky="w", padx=(0, 8), pady=1)

        con_card = tk.Frame(right, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        con_card.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        tk.Label(con_card, text="LIVE-STATUS & VERBINDUNG (STEAM EDITION + BROWSER)", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        co_in = tk.Frame(con_card, bg=CARD)
        co_in.pack(fill="both", expand=True, padx=12, pady=7)

        self.of_stats_lbl = tk.Label(
            co_in,
            text="Allianzen: ✔ 0 Angenommen • ⏸ 0 Ignoriert • ✖ 0 Abgelehnt • ✉ 0 Gesendet\nGebaut: 0 Gebaeude  •  Expansionen: 0  •  Gewinnchance: ~74%",
            bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), justify="left", anchor="w", padx=8, pady=5
        )
        self.of_stats_lbl.pack(fill="x", pady=(0, 5))

        self.of_log_lbl = tk.Label(
            co_in, text="Letzte Aktion: Bereit — lade die Browser-Erweiterung (1x) oder kopiere das Skript.",
            bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), anchor="w", padx=8, pady=4
        )
        self.of_log_lbl.pack(fill="x", pady=(0, 7))

        self.of_steam_lbl = tk.Label(
            co_in, text="Steam OpenFront: Pruefe Installation...",
            bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 7, "bold"), anchor="w", padx=8, pady=3
        )
        self.of_steam_lbl.pack(fill="x", pady=(0, 5))

        btn_row = tk.Frame(co_in, bg=CARD)
        btn_row.pack(fill="x", pady=(0, 5))
        for ci in range(3):
            btn_row.grid_columnconfigure(ci, weight=1, uniform="ofconb")

        tk.Button(
            btn_row, text="🎮 Steam-Option kopieren", command=self.copy_openfront_steam_option,
            bg=CYAN, fg="#041924", activebackground="#67e8f9", activeforeground="#041924",
            font=("Segoe UI", 7, "bold"), relief="flat", cursor="hand2", pady=7
        ).grid(row=0, column=0, sticky="ew", padx=(0, 3))

        tk.Button(
            btn_row, text="📦 Browser-Erweiterung", command=self.export_openfront_extension,
            bg=GREEN, fg="#06190f", activebackground="#59ffb0", activeforeground="#06190f",
            font=("Segoe UI", 7, "bold"), relief="flat", cursor="hand2", pady=7
        ).grid(row=0, column=1, sticky="ew", padx=3)

        tk.Button(
            btn_row, text="📋 Skript kopieren", command=self.copy_openfront_script,
            bg=ACCENT, fg="#ffffff", activebackground=CARD_HOVER, activeforeground="#ffffff",
            font=("Segoe UI", 7, "bold"), relief="flat", cursor="hand2", pady=7
        ).grid(row=0, column=2, sticky="ew", padx=(3, 0))

        cmd_row = tk.Frame(co_in, bg=CARD)
        cmd_row.pack(fill="x")
        for ci in range(3):
            cmd_row.grid_columnconfigure(ci, weight=1, uniform="ofcmd")
        for idx, (lbl, act) in enumerate((
            ("🎯 Land neu einmessen", "calibrate"),
            ("🏗 Jetzt bauen", "force_build"),
            ("🤝 Allianz senden", "force_ally"),
        )):
            tk.Button(
                cmd_row, text=lbl, command=lambda a=act: self.send_openfront_cmd(a),
                bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 7, "bold"), relief="flat", cursor="hand2", pady=5
            ).grid(row=0, column=idx, sticky="ew", padx=2)

        self._refresh_openfront_ui()

    def _refresh_openfront_ui(self):
        skey = self.of_strategy_var.get()
        st = OPENFRONT_STRATEGIES.get(skey, OPENFRONT_STRATEGIES["ausgeglichen"])
        try:
            if hasattr(self, "of_master_btn") and self.of_master_btn.winfo_exists():
                on = self.of_enabled_var.get()
                self.of_master_btn.configure(
                    text="⏸  FULL SELF FRONT: AKTIV" if on else "▶  FULL SELF FRONT: AUS",
                    bg=GREEN if on else ACCENT,
                    fg="#06190f" if on else "#ffffff"
                )
            for k, (box, bar, t_lbl, tag_lbl, stat_lbl, col) in self.of_strat_cards.items():
                if not box.winfo_exists():
                    continue
                sel = (k == skey)
                bg_c = CARD_HOVER if sel else SUB_CARD
                box.configure(bg=bg_c, highlightbackground=col if sel else BORDER_DIM, highlightthickness=2 if sel else 1)
                t_lbl.configure(bg=bg_c, text=("★ " + OPENFRONT_STRATEGIES[k]["name"]) if sel else OPENFRONT_STRATEGIES[k]["name"])
                tag_lbl.configure(bg=bg_c)
                stat_lbl.configure(bg=bg_c)
            if hasattr(self, "of_strat_desc_lbl") and self.of_strat_desc_lbl.winfo_exists():
                order_names = " -> ".join(
                    {"city": "Stadt", "port": "Hafen", "factory": "Fabrik", "defense": "Verteidigung", "sam": "SAM", "silo": "Silo"}[b]
                    for b in st["build_order"]
                )
                self.of_strat_desc_lbl.configure(
                    text=(
                        f"{st['desc']}\n\n"
                        f"• Gewinnchance (Richtwert): ~{st['win_chance']}% ({st['win_chance_note']})\n"
                        f"• Bau-Reihenfolge: {order_names}\n"
                        f"• Allianz-Logik: {st['alliance_summary']}"
                    )
                )
        except Exception:
            pass

    def _openfront_steam_worker(self):
        """
        Hintergrund-Worker fuer die Steam-Version von OpenFront (AppID 3560670, Electron):
        - Erkennt Installation & laufenden Prozess
        - Verbindet sich vollautomatisch per Chrome DevTools Protocol (Port 9222)
        - Injiziert 'Full Self Front' direkt ins Steam-Fenster & synchronisiert Live-Config/Stats ohne CORS/CSP-Probleme!
        """
        last_scan_exe = 0.0
        cached_exe = None
        while not self._rbx_monitor_stop.is_set():
            now = time.time()
            if now - last_scan_exe > 20.0:
                last_scan_exe = now
                cached_exe = find_openfront_steam_exe()

            running = detect_openfront_steam_running()
            ws_url, cdp_port = cdp_find_openfront_ws() if (running or self.active_tab == "openfront") else (None, 0)
            cdp_ok = False

            if ws_url:
                try:
                    ok_chk, is_loaded = cdp_eval_js(ws_url, "Boolean(window.__PIX_FULL_SELF_FRONT_LOADED__)", timeout=2.5)
                    if ok_chk and not is_loaded:
                        cfg_init, _ = self.roblox_bridge.consume_openfront_sync_bundle()
                        js_payload = "window.__PIX_FSF_STEAM_MODE__ = true;\n" + generate_openfront_js(
                            cfg_init, bridge_port=self.roblox_bridge.port, as_userscript=False
                        )
                        cdp_eval_js(ws_url, js_payload, timeout=4.0)

                    cfg_now, cmds_now = self.roblox_bridge.consume_openfront_sync_bundle()
                    sync_expr = (
                        f"(typeof window.__PIX_FSF_SYNC__ === 'function' ? "
                        f"window.__PIX_FSF_SYNC__({json.dumps(cfg_now, ensure_ascii=False)}, {json.dumps(cmds_now, ensure_ascii=False)}) : '')"
                    )
                    ok_sync, state_raw = cdp_eval_js(ws_url, sync_expr, timeout=2.5)
                    if ok_sync:
                        cdp_ok = True
                        if isinstance(state_raw, str) and state_raw.startswith("{"):
                            try:
                                self.roblox_bridge.update_openfront_state_from_cdp(json.loads(state_raw))
                            except Exception:
                                pass
                except Exception:
                    cdp_ok = False

            self.of_steam_state = {
                "installed": cached_exe is not None,
                "exe_path": str(cached_exe) if cached_exe else "",
                "running": running,
                "cdp_connected": cdp_ok,
                "cdp_port": cdp_port,
            }
            self._rbx_monitor_stop.wait(1.5)

    def launch_openfront_steam(self):
        """Startet die gekaufte Steam-Version von OpenFront direkt mit aktiviertem Live-Bridge-Port (--remote-debugging-port=9222)."""
        self._push_openfront_config_to_bridge()
        self.save_config()
        exe = find_openfront_steam_exe()
        if exe and exe.exists():
            try:
                env = os.environ.copy()
                env["SteamAppId"] = OPENFRONT_STEAM_APPID
                env["SteamGameId"] = OPENFRONT_STEAM_APPID
                subprocess.Popen(
                    [str(exe), f"--remote-debugging-port={OPENFRONT_CDP_PORT}"],
                    cwd=str(exe.parent),
                    env=env,
                    close_fds=True
                )
                self.set_status("Steam OpenFront mit Live-CDP (Port 9222) gestartet — Full Self Front verbindet sich automatisch!", ok=True)
                return
            except Exception as e:
                self.set_status(f"Direktstart fehlgeschlagen ({e}) — starte ueber Steam...", error=True)
        try:
            webbrowser.open(f"steam://run/{OPENFRONT_STEAM_APPID}//--remote-debugging-port={OPENFRONT_CDP_PORT}/")
            self.set_status("Steam OpenFront ueber Steam gestartet — Full Self Front verbindet sich sobald das Fenster offen ist!", ok=True)
        except Exception as e:
            self.set_status(f"Konnte Steam OpenFront nicht starten: {e}", error=True)

    def copy_openfront_steam_option(self):
        opt = f"--remote-debugging-port={OPENFRONT_CDP_PORT}"
        self.root.clipboard_clear()
        self.root.clipboard_append(opt)
        self.set_status(f"Kopiert: '{opt}' — in Steam bei OpenFront -> Eigenschaften -> Startoptionen einfuegen!", ok=True)
        messagebox.showinfo(
            "Steam Startoption kopiert!",
            f"In der Zwischenablage:\n{opt}\n\n"
            "Wenn du OpenFront direkt ueber deine Steam-Bibliothek starten moechtest:\n"
            "1. Rechtsklick auf OpenFront in Steam -> Eigenschaften -> Allgemein.\n"
            "2. Fuege bei 'Startoptionen' ein:  --remote-debugging-port=9222\n"
            "3. Fertig! Ab sofort verbindet sich Full Self Front bei jedem Steam-Start vollautomatisch.\n\n"
            "(Tipp: Wenn du stattdessen hier im Launcher auf 'STEAM OPENFRONT STARTEN' klickst, geht es sogar ohne diese Einstellung!)"
        )

    def open_openfront_game(self):
        self._push_openfront_config_to_bridge()
        try:
            webbrowser.open(OPENFRONT_URL)
            self.set_status("openfront.io im Browser geoeffnet — Live-Bridge lauscht!", ok=True)
        except Exception as e:
            self.set_status(f"Browser konnte nicht geoeffnet werden: {e}", error=True)

    def send_openfront_cmd(self, action: str):
        self._push_openfront_config_to_bridge()
        self.roblox_bridge.enqueue_openfront_command(action)
        self.set_status(f"OpenFront Befehl gesendet: {action}", ok=True)

    def copy_openfront_script(self):
        self._push_openfront_config_to_bridge()
        self.save_config()
        js = generate_openfront_js(self._get_openfront_cfg_dict(), bridge_port=self.roblox_bridge.port, as_userscript=True)
        self.root.clipboard_clear()
        self.root.clipboard_append(js)
        self.set_status("Full Self Front Userscript kopiert! In Tampermonkey einfuegen oder auf openfront.io in F12-Konsole ausfuehren.", ok=True)

    def export_openfront_extension(self):
        self._push_openfront_config_to_bridge()
        self.save_config()
        target_dir = filedialog.askdirectory(title="Ordner zum Speichern der OpenFront Chrome/Edge Erweiterung waehlen")
        if not target_dir:
            return
        ext_dir = Path(target_dir) / "PixClient_OpenFront_Extension"
        ext_dir.mkdir(parents=True, exist_ok=True)
        files_map = generate_openfront_extension_files(self._get_openfront_cfg_dict(), bridge_port=self.roblox_bridge.port)
        try:
            for fname, content in files_map.items():
                (ext_dir / fname).write_text(content, encoding="utf-8")
            self.set_status(f"OpenFront Browser-Erweiterung gespeichert in: {ext_dir}", ok=True)
            messagebox.showinfo(
                "OpenFront Erweiterung bereit!",
                f"Ordner erstellt:\n{ext_dir}\n\n"
                "Einmalig in Chrome / Edge laden (15 Sekunden):\n"
                "1. Oeffne 'chrome://extensions' (oder 'edge://extensions').\n"
                "2. Schalte oben rechts den 'Entwicklermodus' EIN.\n"
                "3. Klicke 'Entpackte Erweiterung laden' und waehle diesen Ordner.\n"
                "4. Oeffne https://openfront.io — Full Self Front verbindet sich sofort live mit dem Pix Client!"
            )
            self.open_folder(ext_dir)
        except Exception as e:
            self.set_status(f"Export fehlgeschlagen: {e}", error=True)

    def open_shop_url(self):
        try:
            webbrowser.open(SHOP_URL)
            self.set_status("Shop geoeffnet: printo-shop.com/collections/pix-hacks", ok=True)
        except Exception as e:
            self.set_status(f"Konnte Browser nicht oeffnen: {e}", error=True)

    def make_btn(self, parent, text, cmd, bg=CARD, fg=TEXT):
        return tk.Button(
            parent, text=text, command=cmd, bg=bg, fg=fg,
            activebackground=CARD_HOVER, activeforeground=fg,
            font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=9, pady=4
        )

    # ------------------------------------------------------------------
    # INTERAKTIVE 3D-KAMERA & HAUPT-ANIMATION
    # ------------------------------------------------------------------
    def _init_particles(self, count: int):
        pts = []
        colors = [ACCENT, MAGENTA, CYAN, "#8c38ff", "#ff80ff"]
        for _ in range(count):
            pts.append({
                "x": random.uniform(14, 280),
                "y": random.uniform(36, 320),
                "vy": random.uniform(15.0, 38.0),
                "vx": random.uniform(-7.0, 7.0),
                "size": random.choice([2, 3, 4, 5]),
                "color": random.choice(colors),
                "is_cube": random.random() < 0.35,
                "phase": random.uniform(0, math.pi * 2),
            })
        return pts

    def _on_drag_start(self, event):
        self.dragging_3d = True
        self.drag_last_x = event.x
        self.drag_last_y = event.y

    def _on_drag_move(self, event):
        if not self.dragging_3d:
            return
        dx = event.x - self.drag_last_x
        dy = event.y - self.drag_last_y
        self.drag_last_x = event.x
        self.drag_last_y = event.y
        self.cam_yaw = (self.cam_yaw + dx * 0.9) % 360.0
        self.cam_pitch = max(-35.0, min(40.0, self.cam_pitch + dy * 0.55))
        self.user_orbited = True
        self.draw_skin_stage()

    def _on_drag_end(self, _event):
        self.dragging_3d = False

    def _on_stage_leave(self, _event):
        self.mouse_in_stage = False
        self.dragging_3d = False

    def _reset_3d_camera(self, _event=None):
        self.cam_yaw = -26.0
        self.cam_pitch = 10.0
        self.user_orbited = False
        self.draw_skin_stage()

    def toggle_animations(self):
        self.anim_enabled_var.set(not self.anim_enabled_var.get())
        self.save_config()
        self.refresh_ui()
        if not self.anim_enabled_var.get():
            self.draw_skin_stage()

    def _animation_loop(self):
        now = time.perf_counter()
        dt = min(0.08, max(0.005, now - self.last_anim_time))
        self.last_anim_time = now

        overlay_busy = (
            (hasattr(self, "intro") and self.intro.active)
            or (hasattr(self, "setup_overlay") and self.setup_overlay is not None and self.setup_overlay.active)
            or (hasattr(self, "close_overlay") and self.close_overlay is not None and self.close_overlay.active)
        )
        if overlay_busy or self.window_hidden_to_tray or self.active_tab != "minecraft" or not self.anim_enabled_var.get() or not self.window_focused:
            self.root.after(200 if overlay_busy else 450, self._animation_loop)
            return

        self.anim_phase = (self.anim_phase + dt * 2.3) % (math.pi * 200.0)
        pose = self.skin_pose_var.get()
        speed = 5.4 if pose == "lunging" else (5.0 if pose == "marching" else 2.2)
        self.pose_phase = (self.pose_phase + dt * speed) % (math.pi * 200.0)

        if not self.dragging_3d and not self.user_orbited and self.auto_rotate_3d_var.get():
            if pose == "head":
                self.cam_yaw = -22.0 + math.sin(self.anim_phase * 0.55) * 32.0
                self.cam_pitch = 10.0 + math.sin(self.anim_phase * 0.7) * 6.0
            else:
                self.cam_yaw = -24.0 + math.sin(self.anim_phase * 0.45) * 18.0
                self.cam_pitch = 9.0 + math.cos(self.anim_phase * 0.35) * 3.0

        for p in self.particles:
            p["y"] -= p["vy"] * dt
            p["x"] += (p["vx"] + math.sin(self.anim_phase + p["phase"]) * 7.0) * dt
            if p["y"] < 24 or p["x"] < 8 or p["x"] > self.stage_w - 8:
                p["y"] = float(self.stage_h - 32)
                p["x"] = random.uniform(14, self.stage_w - 14)

        self.draw_skin_stage()
        self.play_btn.tick(dt)
        self.root.after(38, self._animation_loop)

    def draw_skin_stage(self):
        c = self.stage_canvas
        w, h = self.stage_w, self.stage_h
        cx = w // 2
        c.delete("all")

        pulse = 0.5 + 0.5 * math.sin(self.anim_phase * 1.1)
        aura_outer = hex_lerp("#190734", "#320e68", pulse)
        aura_inner = hex_lerp("#290c54", "#571aa0", pulse)

        c.create_oval(cx - 132, 36, cx + 132, 304, fill="#0e051f", outline="")
        c.create_oval(cx - 98, 64, cx + 98, 270, fill=aura_outer, outline="")
        c.create_oval(cx - 64, 96, cx + 64, 232, fill=aura_inner, outline="")

        for p in self.particles:
            px, py, s = int(p["x"]), int(p["y"]), p["size"]
            if p["is_cube"]:
                c.create_rectangle(px - s, py - s, px + s, py + s, fill=p["color"], outline="#f6dcff", width=1)
            else:
                c.create_oval(px - s // 2, py - s // 2, px + s // 2, py + s // 2, fill=p["color"], outline="")

        ped_y = 300
        ring_col1 = hex_lerp(ACCENT, MAGENTA, pulse)
        ring_col2 = hex_lerp(CYAN, ACCENT, 1.0 - pulse)

        rx1 = 94 + int(3 * math.sin(self.anim_phase * 1.4))
        ry1 = 23 + int(1.5 * math.cos(self.anim_phase * 1.4))
        c.create_oval(cx - rx1, ped_y - ry1, cx + rx1, ped_y + ry1, outline=ring_col1, width=2)

        rx2 = 64 + int(2 * math.cos(self.anim_phase * 1.8))
        c.create_oval(cx - rx2, ped_y - 15, cx + rx2, ped_y + 15, fill="#160830", outline=ring_col2, width=2)

        for offset in (0.0, math.pi):
            ang = self.anim_phase * 1.6 + offset
            ox = cx + math.cos(ang) * rx1
            oy = ped_y + math.sin(ang) * ry1
            c.create_oval(ox - 4, oy - 4, ox + 4, oy + 4, fill="#ffffff", outline=MAGENTA, width=1)

        bob = math.sin(self.anim_phase * 1.3) * 3.0
        shadow_r = int(38 - bob * 0.7)
        c.create_oval(cx - shadow_r, ped_y - 8, cx + shadow_r, ped_y + 8, fill="#070210", outline="")

        pose = self.skin_pose_var.get()
        if HAS_PIL and self.renderer_3d is not None:
            pil_frame = self.renderer_3d.render_frame(
                pose=pose,
                t=self.pose_phase,
                width=264,
                height=274,
                cam_yaw_deg=self.cam_yaw,
                cam_pitch_deg=self.cam_pitch,
            )
            self.current_3d_photo = ImageTk.PhotoImage(pil_frame)
            c.create_image(cx, int(172 + bob), image=self.current_3d_photo)

        pname = self.player_name_var.get().strip() or "Spieler"
        tag_y = 20
        tag_w = max(84, min(244, len(pname) * 8 + 28))
        c.create_rectangle(cx - tag_w // 2, tag_y - 11, cx + tag_w // 2, tag_y + 11, fill="#130726", outline=ACCENT, width=1)
        c.create_text(cx, tag_y, text=pname, fill="#ffffff", font=("Segoe UI", 9, "bold"))

        pose_name = dict(SKIN_POSES).get(pose, "Stehend")
        if self.skin_loading:
            bottom_txt = f"Lade 3D Skin '{pname}'..."
            col = CYAN
        elif self.skin_status_note:
            bottom_txt = f"{self.skin_status_note}  •  3D {pose_name}"
            col = GOLD
        else:
            bottom_txt = f"3D Live: {pose_name}  •  Ziehen = 360°"
            col = GREEN
        c.create_rectangle(8, h - 26, w - 8, h - 5, fill="#110622", outline="#3c1b6e", width=1)
        c.create_text(cx, h - 15, text=bottom_txt, fill=col, font=("Segoe UI", 8, "bold"))

    # ------------------------------------------------------------------
    # RAW 64x64 SKIN LOADER
    # ------------------------------------------------------------------
    def apply_player_name(self):
        name = self.player_name_var.get().strip()
        if not name:
            return
        self.save_config()
        self.load_player_skin(force_refresh=True)

    def set_skin_pose(self, pose: str):
        self.skin_pose_var.set(pose)
        self.pose_phase = 0.0
        self.user_orbited = False
        self.cam_yaw = -32.0 if pose in ("lunging", "crouching") else -26.0
        self.cam_pitch = 11.0
        self.save_config()
        self.refresh_ui()
        self.draw_skin_stage()

    def load_player_skin(self, force_refresh: bool = False):
        if not HAS_PIL:
            return
        name = self.player_name_var.get().strip()
        if not name:
            return
        safe_key = "".join(ch for ch in name.lower() if ch.isalnum() or ch == "_") or "steve"
        cache_file = self.skin_cache_dir / f"{safe_key}.png"

        self._skin_req_id += 1
        req_id = self._skin_req_id

        if cache_file.exists() and not force_refresh:
            if self._apply_raw_skin_bytes(cache_file.read_bytes()):
                self.skin_loading = False
                self.skin_is_live = True
                self.skin_status_note = ""
                self.skin_state_lbl.configure(text="LIVE 3D", fg=GREEN)
                self.draw_skin_stage()
                return

        self.skin_loading = True
        self.skin_status_note = ""
        self.skin_state_lbl.configure(text="LADE...", fg=GOLD)
        self.draw_skin_stage()

        def worker():
            raw_bytes = self._download_raw_skin_png(name)
            if raw_bytes:
                try:
                    cache_file.write_bytes(raw_bytes)
                except Exception:
                    pass
                self.root.after(0, lambda: self._finish_skin_load(req_id, raw_bytes, name))
            else:
                self.root.after(0, lambda: self._fail_skin_load(req_id, name))

        threading.Thread(target=worker, daemon=True).start()

    def _download_raw_skin_png(self, name: str):
        q_name = urllib.parse.quote(name)
        for url in (f"https://mc-heads.net/skin/{q_name}", f"https://minotar.net/skin/{q_name}"):
            try:
                data = http_get_bytes(url, timeout=10)
                if data and len(data) > 120:
                    im = Image.open(io.BytesIO(data))
                    if im.width == 64 and im.height in (32, 64):
                        return data
            except Exception:
                continue

        try:
            prof = http_get_json(f"https://api.mojang.com/users/profiles/minecraft/{q_name}", timeout=10)
            uuid = prof.get("id")
            if uuid:
                sess = http_get_json(f"https://sessionserver.mojang.com/session/minecraft/profile/{uuid}", timeout=10)
                for prop in sess.get("properties", []):
                    if prop.get("name") == "textures" and prop.get("value"):
                        decoded = json.loads(base64.b64decode(prop["value"]).decode("utf-8"))
                        skin_url = decoded.get("textures", {}).get("SKIN", {}).get("url")
                        if skin_url:
                            data = http_get_bytes(skin_url, timeout=12)
                            if data and len(data) > 120:
                                return data
        except Exception:
            pass
        return None

    def _apply_raw_skin_bytes(self, raw_bytes: bytes) -> bool:
        try:
            img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
            if img.width < 32 or img.height < 32:
                return False
            self.skin_pil_image = img
            self.renderer_3d = MinecraftSkin3DRenderer(img)
            return True
        except Exception:
            return False

    def _finish_skin_load(self, req_id: int, raw_bytes: bytes, name: str):
        if req_id != self._skin_req_id:
            return
        self.skin_loading = False
        if self._apply_raw_skin_bytes(raw_bytes):
            self.skin_is_live = True
            self.skin_status_note = ""
            self.skin_state_lbl.configure(text="LIVE 3D", fg=GREEN)
            self.set_status(f"Echter 3D-Skin fuer '{name}' geladen! Ziehe mit der Maus zum 360°-Drehen.", ok=True)
        else:
            self.skin_status_note = "Neon-Skin"
            self.skin_state_lbl.configure(text="3D NEON", fg=GOLD)
        self.draw_skin_stage()

    def _fail_skin_load(self, req_id: int, name: str):
        if req_id != self._skin_req_id:
            return
        self.skin_loading = False
        self.skin_is_live = False
        self.skin_pil_image = make_default_neon_skin()
        self.renderer_3d = MinecraftSkin3DRenderer(self.skin_pil_image)
        self.skin_status_note = "Offline"
        self.skin_state_lbl.configure(text="3D NEON", fg=MAGENTA)
        self.draw_skin_stage()

    # ------------------------------------------------------------------
    # FABRIC LOADER + FABRIC API AUTO-INSTALLER (MODRINTH + MAVEN FALLBACK)
    # ------------------------------------------------------------------
    def _load_fabric_manifest(self) -> dict:
        mf = resource_path("assets/fabric/manifest.json")
        if mf.exists():
            try:
                return json.loads(mf.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {}

    def has_bundled_fabric_for(self, mc_ver: str) -> bool:
        return (
            resource_path(f"assets/fabric/profile-{mc_ver}.json").exists()
            and resource_path(f"assets/fabric/fabric-api-{mc_ver}.jar").exists()
        )

    def find_installed_fabric_version(self, mc_ver: str):
        versions_dir = self.get_mc_dir() / "versions"
        if not versions_dir.exists():
            return None
        matches = []
        suffix = f"-{mc_ver}"
        for entry in versions_dir.iterdir():
            if entry.is_dir() and entry.name.startswith("fabric-loader-") and entry.name.endswith(suffix):
                if (entry / f"{entry.name}.json").exists():
                    matches.append(entry.name)
        if not matches:
            return None
        matches.sort(reverse=True)
        return matches[0]

    def ensure_fabric_loader_installed(self, vinfo: dict) -> str:
        mc_ver = vinfo["mc"]
        existing = self.find_installed_fabric_version(mc_ver)
        if existing:
            return existing

        mc_dir = self.get_mc_dir()
        versions_dir = mc_dir / "versions"
        versions_dir.mkdir(parents=True, exist_ok=True)
        profile_data = None

        bundled_json = resource_path(f"assets/fabric/profile-{mc_ver}.json")
        if bundled_json.exists():
            try:
                profile_data = json.loads(bundled_json.read_text(encoding="utf-8"))
            except Exception:
                profile_data = None

        cached_json = self.fabric_cache_dir / f"profile-{mc_ver}.json"
        if profile_data is None and cached_json.exists():
            try:
                profile_data = json.loads(cached_json.read_text(encoding="utf-8"))
            except Exception:
                profile_data = None

        if profile_data is None:
            loader_ver = vinfo.get("fallback_loader", "0.19.5")
            try:
                meta_list = http_get_json(f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(mc_ver)}?limit=1", timeout=12)
                if isinstance(meta_list, list) and meta_list and meta_list[0].get("loader", {}).get("version"):
                    loader_ver = meta_list[0]["loader"]["version"]
            except Exception:
                pass
            prof_url = f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(mc_ver)}/{urllib.parse.quote(loader_ver)}/profile/json"
            raw_json = http_get_bytes(prof_url, timeout=15)
            profile_data = json.loads(raw_json.decode("utf-8"))
            try:
                cached_json.write_bytes(raw_json)
            except Exception:
                pass

        version_id = profile_data.get("id") or f"fabric-loader-{vinfo.get('fallback_loader', '0.19.5')}-{mc_ver}"
        target_dir = versions_dir / version_id
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / f"{version_id}.json").write_text(json.dumps(profile_data, indent=2), encoding="utf-8")
        return version_id

    def ensure_fabric_api_jar(self, mc_ver: str):
        manifest = self._load_fabric_manifest()
        nice_name = manifest.get(mc_ver, {}).get("api_filename", f"fabric-api-{mc_ver}.jar")

        bundled_api = resource_path(f"assets/fabric/fabric-api-{mc_ver}.jar")
        if bundled_api.exists():
            return bundled_api, nice_name

        cached_api = self.fabric_cache_dir / f"fabric-api-{mc_ver}.jar"
        if cached_api.exists() and cached_api.stat().st_size > 10_000:
            return cached_api, nice_name

        # 1. Modrinth API
        try:
            q = urllib.parse.urlencode({"loaders": '["fabric"]', "game_versions": json.dumps([mc_ver])})
            versions = http_get_json(f"https://api.modrinth.com/v2/project/P7dR8mSH/version?{q}", timeout=15)
            if isinstance(versions, list) and versions:
                files = versions[0].get("files") or []
                chosen = next((f for f in files if f.get("primary")), files[0] if files else None)
                if chosen and chosen.get("url"):
                    data = http_get_bytes(chosen["url"], timeout=35)
                    if data and len(data) > 10_000:
                        cached_api.write_bytes(data)
                        return cached_api, chosen.get("filename", f"fabric-api-{mc_ver}.jar")
        except Exception:
            pass

        # 2. Offizielles Fabric Maven Fallback (100% stabil fuer 1.21.11, 26.2 & 26.3!)
        try:
            xml = http_get_bytes("https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml", timeout=15).decode("utf-8", errors="ignore")
            suffix = f"+{mc_ver}</version>"
            matches = []
            for part in xml.split("<version>")[1:]:
                if suffix in part:
                    ver = part.split("</version>", 1)[0].strip()
                    if ver.endswith(f"+{mc_ver}"):
                        matches.append(ver)
            if matches:
                best = matches[-1]
                jar_url = f"https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/{best}/fabric-api-{best}.jar"
                data = http_get_bytes(jar_url, timeout=40)
                if data and len(data) > 10_000:
                    cached_api.write_bytes(data)
                    return cached_api, f"fabric-api-{best}.jar"
        except Exception:
            pass

        return None, nice_name

    # ------------------------------------------------------------------
    # CLIENT-JARS (BUNDLED + DEEP AUTO-SCANNER FUER JARS & GITHUB-ZIPS)
    # ------------------------------------------------------------------
    def get_bundled_mod_jar(self, vid: str):
        p = resource_path(f"assets/bundled_mods/{vid}.jar")
        if p.exists() and p.stat().st_size > 5_000:
            return p
        return None

    def get_stored_mod_jar(self, vid: str):
        p = self.config.get("jars", {}).get(vid)
        if p and Path(p).exists():
            return Path(p)
        return self.get_bundled_mod_jar(vid)

    def _store_jar_bytes_for(self, vid: str, filename: str, raw_bytes: bytes):
        dest_dir = self.vault_dir / vid
        dest_dir.mkdir(parents=True, exist_ok=True)
        for old in dest_dir.glob("*.jar"):
            old.unlink(missing_ok=True)
        dest = dest_dir / filename
        dest.write_bytes(raw_bytes)
        self.config.setdefault("jars", {})[vid] = str(dest)

    def _store_jar_for(self, vid: str, src: Path):
        self._store_jar_bytes_for(vid, src.name, src.read_bytes())

    def _import_local_jars(self, silent: bool = True) -> int:
        """
        Tiefen-Scanner: durchsucht .minecraft/mods, .minecraft/pixclient_instances,
        Downloads (inkl. Unterordner & GitHub-Artefakt-.zip Dateien!) und Desktop.
        Liest fabric.mod.json direkt aus jeder .jar fuer 100% exakte Zuordnung!
        """
        found = 0
        mc_dir = self.get_mc_dir()
        scan_roots = [
            (mc_dir / "mods", 1),
            (mc_dir / "pixclient_instances", 2),
            (Path.home() / "Downloads", 2),
            (Path.home() / "Desktop", 1),
        ]

        jar_candidates = []
        zip_candidates = []

        for base_dir, max_depth in scan_roots:
            if not base_dir.exists():
                continue
            for root_str, dirs, files in os.walk(base_dir):
                rel_depth = len(Path(root_str).relative_to(base_dir).parts)
                if rel_depth >= max_depth:
                    dirs[:] = []
                for fn in files:
                    low = fn.lower()
                    if "sources" in low or "fabric-api" in low:
                        continue
                    fp = Path(root_str) / fn
                    if low.endswith(".jar") and ("pix" in low):
                        jar_candidates.append(fp)
                    elif low.endswith(".zip") and ("pix" in low) and ("jar" in low or "1.21" in low or "v1.8" in low or "v2." in low):
                        if fp.stat().st_size < 15_000_000:
                            zip_candidates.append(fp)

        # 1. Direkte .jar Dateien pruefen (via fabric.mod.json!)
        for jar in jar_candidates:
            try:
                raw = jar.read_bytes()
                vid = inspect_pix_jar_bytes(raw, jar.name)
                if vid and not self.get_stored_mod_jar(vid):
                    self._store_jar_bytes_for(vid, jar.name, raw)
                    found += 1
            except Exception:
                continue

        # 2. GitHub-Artefakt-.zip Dateien in Downloads durchsuchen & .jar automatisch extrahieren!
        for zpath in zip_candidates:
            try:
                with zipfile.ZipFile(zpath, "r") as zf:
                    for name in zf.namelist():
                        low = name.lower()
                        if low.endswith(".jar") and "sources" not in low and "fabric-api" not in low:
                            raw = zf.read(name)
                            inner_name = Path(name).name
                            vid = inspect_pix_jar_bytes(raw, zpath.name + " " + inner_name)
                            if vid and not self.get_stored_mod_jar(vid):
                                self._store_jar_bytes_for(vid, inner_name, raw)
                                found += 1
            except Exception:
                continue

        if found > 0:
            self.save_config()
        if not silent:
            self.refresh_ui()
            if found > 0:
                self.set_status(f"{found} Client-JAR(s) automatisch gefunden & eingebunden!", ok=True)
            else:
                self.set_status("Keine weiteren PixHack/PixClient JARs oder Artefakt-ZIPs gefunden.")
        return found

    def import_mod_jar(self) -> bool:
        vinfo = self.get_version_info(self.selected_id)
        path = filedialog.askopenfilename(
            title=f"Waehle eine .jar (oder GitHub Artefakt-.zip) fuer {vinfo['label']}",
            filetypes=[("Minecraft Mod JAR / ZIP", "*.jar *.zip"), ("Alle Dateien", "*.*")]
        )
        if not path:
            return False
        src = Path(path)
        if src.suffix.lower() == ".zip":
            try:
                with zipfile.ZipFile(src, "r") as zf:
                    jars = [n for n in zf.namelist() if n.lower().endswith(".jar") and "sources" not in n.lower()]
                    if not jars:
                        messagebox.showwarning("Keine JAR im ZIP", "In dieser ZIP-Datei wurde keine kompilierte .jar gefunden.")
                        return False
                    inner = jars[0]
                    self._store_jar_bytes_for(self.selected_id, Path(inner).name, zf.read(inner))
                    self.save_config()
                    self.refresh_ui()
                    self.set_status(f"{Path(inner).name} aus ZIP extrahiert & fuer {vinfo['label']} verknuepft!", ok=True)
                    return True
            except Exception as exc:
                messagebox.showerror("ZIP-Fehler", f"Konnte ZIP nicht oeffnen: {exc}")
                return False

        self._store_jar_for(self.selected_id, src)
        self.save_config()
        self.refresh_ui()
        self.set_status(f"{src.name} fuer {vinfo['label']} verknuepft!", ok=True)
        return True

    # ------------------------------------------------------------------
    # UI REFRESH
    # ------------------------------------------------------------------
    def _hover_version(self, vid: str, entering: bool):
        if vid == self.selected_id:
            return
        card_wrap, accent_bar, inner, top_row, lbl_name, _lbl_mc, lbl_sub = self.version_buttons[vid]
        bg_col = "#221140" if entering else CARD
        for w in (card_wrap, inner, top_row, lbl_name, lbl_sub):
            w.configure(bg=bg_col)

    def select_version(self, vid: str):
        self.selected_id = vid
        self.save_config()
        self.refresh_ui()
        self.draw_skin_stage()

    def get_instance_dir(self, vid: str) -> Path:
        return self.get_mc_dir() / "pixclient_instances" / vid

    def on_close_requested(self):
        """Minimiert bei aktivem Hintergrund-Modus ins System-Tray; sonst normales Beenden mit optionaler 3s-Animation."""
        if not self._closing and self.run_in_bg_var.get() and HAS_TRAY and HAS_PIL:
            self.minimize_to_background()
            return
        self.force_quit_app()

    def force_quit_app(self):
        """Beendet Pix Client vollstaendig (stoppt Bridge, Monitor & Tray-Icon) inkl. optionaler 3s-Schliessanimation."""
        if self._closing:
            self._destroy_window_safe()
            return
        self._closing = True
        self.save_config()

        was_hidden = self.window_hidden_to_tray
        self.window_hidden_to_tray = False
        try:
            if hasattr(self, "ingame_overlay"):
                self.ingame_overlay.destroy()
        except Exception:
            pass
        self._stop_tray_icon()

        if not was_hidden and self.close_anim_var.get() and self.anim_enabled_var.get():
            try:
                if hasattr(self, "intro") and self.intro.active:
                    self.intro.finish()
                if hasattr(self, "setup_overlay") and self.setup_overlay is not None and self.setup_overlay.active:
                    self.setup_overlay.close()
                self.close_overlay = CinematicCloseOverlay(self, self._destroy_window_safe)
                self.close_overlay.start()
                return
            except Exception:
                pass
        self._destroy_window_safe()

    def _destroy_window_safe(self):
        try:
            self._rbx_monitor_stop.set()
        except Exception:
            pass
        try:
            self.roblox_bridge.stop()
        except Exception:
            pass
        self._stop_tray_icon()
        try:
            self.root.destroy()
        except Exception:
            pass

    def _purge_old_launcher_licenses(self):
        """
        Entfernt automatisch alle Lizenzen, die zuvor ueber den alten Launcher-Button eingegeben wurden.
        Nur echte Lizenzen, die im Spiel per /code eingeloest wurden, bleiben bestehen.
        """
        old_lics = self.config.get("licenses")
        if not isinstance(old_lics, dict) or not old_lics:
            if "licenses" in self.config:
                self.config.pop("licenses", None)
                self.save_config()
            return

        # Sammle alle Tokens, die damals ueber den Launcher gespeichert wurden
        launcher_tokens = set()
        for entry in old_lics.values():
            if isinstance(entry, dict):
                tok = str(entry.get("token", "")).strip()
                if tok:
                    launcher_tokens.add(tok)

        # Loesche alle .dat Dateien in Instanzen, deren Token aus dem Launcher stammt
        for v in VERSIONS:
            cfg_dir = self.get_instance_dir(v["id"]) / "config"
            if not cfg_dir.exists():
                continue
            for fname in v["license_files"]:
                fp = cfg_dir / fname
                if not fp.exists():
                    continue
                try:
                    lines = fp.read_text(encoding="utf-8", errors="ignore").splitlines()
                    first_tok = lines[0].strip() if lines else ""
                    if first_tok in launcher_tokens:
                        fp.unlink(missing_ok=True)
                except Exception:
                    pass

        self.config.pop("licenses", None)
        self.save_config()

    def _parse_tier_from_token(self, token: str) -> str:
        t = (token or "").strip()
        if ":OWNER2:" in t or ":OWNER:" in t:
            return "OWNER"
        if ":ULTRA:" in t:
            return "ULTRA PASS"
        if ":PREMIUM:" in t or (t.startswith("1.8.0:") and len(t) > 20):
            return "PREMIUM"
        return "FREE"

    def detect_ingame_package(self, vinfo: dict):
        """
        Liest das im Spiel per /code freigeschaltete Paket aus der echten .dat Datei.
        Rueckgabe: (tier_code, display_text) — tier_code ist 'FREE', 'PREMIUM', 'ULTRA PASS' oder 'OWNER'.
        """
        dirs_to_check = [
            self.get_instance_dir(vinfo["id"]) / "config",
            self.get_mc_dir() / "config",
        ]
        for d in dirs_to_check:
            if not d.exists():
                continue
            for fname in vinfo["license_files"]:
                fp = d / fname
                if fp.exists():
                    try:
                        lines = fp.read_text(encoding="utf-8", errors="ignore").splitlines()
                        first_line = lines[0].strip() if lines else ""
                        tier = self._parse_tier_from_token(first_line)
                        if tier != "FREE":
                            act = ""
                            if len(lines) > 1 and lines[1].strip().startswith("ACTIVATED:"):
                                act = " • " + lines[1].strip()[len("ACTIVATED:"):].strip()
                            return tier, f"✔ Dein Paket: {tier} (im Spiel freigeschaltet{act})"
                    except Exception:
                        continue
        return "FREE", "FREE — Im Spiel per /code freischalten"

    def refresh_ui(self):
        if self.anim_enabled_var.get():
            self.anim_btn.configure(text="Animationen: AN", fg=MAGENTA)
        else:
            self.anim_btn.configure(text="Animationen: AUS", fg=MUTED)

        for v in VERSIONS:
            vid = v["id"]
            card_wrap, accent_bar, inner, top_row, lbl_name, _lbl_mc, lbl_sub = self.version_buttons[vid]
            bundled = self.get_bundled_mod_jar(vid)
            jar = self.get_stored_mod_jar(vid)
            is_sel = (vid == self.selected_id)
            bg_col = CARD_HOVER if is_sel else CARD
            border_col = v["accent"] if is_sel else BORDER_DIM
            card_wrap.configure(bg=bg_col, highlightbackground=border_col, highlightthickness=2 if is_sel else 1)
            accent_bar.configure(bg=v["accent"] if is_sel else BORDER_DIM)
            inner.configure(bg=bg_col)
            top_row.configure(bg=bg_col)
            lbl_name.configure(bg=bg_col, fg=TEXT)
            if bundled and jar == bundled:
                lbl_sub.configure(bg=bg_col, text="✔ Direkt integriert", fg=GREEN)
            elif jar:
                lbl_sub.configure(bg=bg_col, text=f"✔ Bereit ({jar.name})", fg=GREEN)
            else:
                lbl_sub.configure(bg=bg_col, text="• JAR / ZIP waehlen", fg=MUTED)

        cur_pose = self.skin_pose_var.get()
        for pk, b in self.pose_buttons.items():
            if pk == cur_pose:
                b.configure(bg=MAGENTA, fg="#ffffff")
            else:
                b.configure(bg=CARD, fg=MUTED)

        vinfo = self.get_version_info(self.selected_id)
        self.det_mc_badge.configure(text=f"MINECRAFT {vinfo['mc']}  •  FABRIC ALL-IN-ONE")
        self.det_title.configure(text=vinfo["label"], fg=vinfo["accent"])
        self.det_desc.configure(text=vinfo["desc"])

        for idx, chip in enumerate(self.highlight_labels):
            txt = vinfo["highlights"][idx] if idx < len(vinfo["highlights"]) else ""
            chip.configure(text=f"✦ {txt}")

        if self.has_bundled_fabric_for(vinfo["mc"]):
            self.fabric_auto_lbl.configure(text=f"✔ Fabric Loader & API fuer MC {vinfo['mc']} fest integriert", fg=GREEN)
        else:
            self.fabric_auto_lbl.configure(text=f"✔ Auto-Setup fuer MC {vinfo['mc']} beim Start", fg=CYAN)

        bundled = self.get_bundled_mod_jar(self.selected_id)
        mod_jar = self.get_stored_mod_jar(self.selected_id)
        if bundled and mod_jar == bundled:
            self.jar_status_lbl.configure(text=f"✔ Fest in der .exe integriert ({mod_jar.name})", fg=GREEN)
        elif mod_jar:
            self.jar_status_lbl.configure(text=f"✔ Bereit ({mod_jar.name})", fg=GREEN)
        else:
            self.jar_status_lbl.configure(text="Fehlt noch — klicke 'JAR / ZIP...'", fg=GOLD)

        # Echtes im Spiel eingeloestes Paket anzeigen!
        active_tier, lic_text = self.detect_ingame_package(vinfo)
        lic_col = (CYAN if active_tier in ("ULTRA PASS", "OWNER") else (GOLD if active_tier == "PREMIUM" else MUTED))
        self.lic_status_lbl.configure(text=lic_text, fg=lic_col)

        # Individualisierte PAKETE fuer genau die ausgewaehlte Version + Markierung des aktiven Pakets!
        self.pkg_title_lbl.configure(text=f"PAKETE — {vinfo['label'].upper()}")
        if active_tier != "FREE":
            self.pkg_sub_lbl.configure(text=f"★ AKTIVES PAKET: {active_tier}", fg=GREEN)
        elif vinfo.get("has_ultra", True):
            self.pkg_sub_lbl.configure(text=f"PixVault-{vinfo['mod_ver']}  •  Free / Premium / Ultra Pass", fg=CYAN)
        else:
            self.pkg_sub_lbl.configure(text=f"PixVault-{vinfo['mod_ver']}  •  Free & Premium (Ultra ab v2.0)", fg=GOLD)

        active_col_key = (
            "ultra" if active_tier in ("ULTRA PASS", "OWNER") and vinfo.get("has_ultra", True)
            else ("premium" if active_tier in ("PREMIUM", "OWNER") else "free")
        )
        pkgs = vinfo.get("packages", {})
        for ckey, (col_frame, top_strip, hdr_lbl, body_lbl, ccol) in self.pkg_col_widgets.items():
            items = pkgs.get(ckey, [])
            is_dim_ultra = (ckey == "ultra" and not vinfo.get("has_ultra", True))
            is_active_pkg = (ckey == active_col_key) and not is_dim_ultra
            bullet = "• " if is_dim_ultra else "✔ "
            body_lbl.configure(
                text="\n".join(f"{bullet}{it}" for it in items),
                fg=MUTED if is_dim_ultra else TEXT
            )
            base_hdr = "ULTRA PASS (ab v2.0)" if is_dim_ultra else ("ULTRA PASS" if ckey == "ultra" else ckey.upper())
            if is_active_pkg:
                tag = f"★ {active_tier}" if (active_tier == "OWNER" and ckey in ("ultra", "premium")) else "★ AKTIV"
                hdr_lbl.configure(text=f"{base_hdr}  [{tag}]", fg=ccol)
                col_frame.configure(highlightbackground=ccol, highlightthickness=2)
            else:
                hdr_lbl.configure(text=base_hdr, fg=MUTED if is_dim_ultra else ccol)
                col_frame.configure(highlightbackground=BORDER_DIM, highlightthickness=1)
            top_strip.configure(bg=BORDER_DIM if is_dim_ultra else ccol)

        if not self._launching:
            self.play_btn.set_text(f"▶  START  —  {vinfo['label'].upper()}")

    # ------------------------------------------------------------------
    # 1-KLICK START
    # ------------------------------------------------------------------
    def launch_selected(self):
        if self._launching:
            return
        vinfo = self.get_version_info(self.selected_id)

        if not self.get_stored_mod_jar(self.selected_id):
            self._import_local_jars(silent=True)
        if not self.get_stored_mod_jar(self.selected_id):
            if not self.import_mod_jar():
                self.set_status("Start abgebrochen: Bitte zuerst deine Client-.jar oder Artefakt-.zip waehlen.", error=True)
                return

        mc_dir = self.get_mc_dir()
        if not mc_dir.exists():
            messagebox.showerror(
                ".minecraft nicht gefunden",
                f"Der Ordner existiert nicht:\n{mc_dir}\n\nDu kannst den Pfad oben unter 'Einstellungen' anpassen."
            )
            return

        self._launching = True
        self.play_btn.set_busy(True, "RICHTE FABRIC LOADER EIN...", 0.25)
        self.set_status(f"Richte Fabric Loader fuer Minecraft {vinfo['mc']} ein...")

        def worker():
            try:
                fabric_id = self.ensure_fabric_loader_installed(vinfo)
                self.root.after(0, lambda: (
                    self.play_btn.set_busy(True, "KOPIERE FABRIC API & PIX CLIENT...", 0.60),
                    self.set_status(f"Fabric Loader '{fabric_id}' bereit — kopiere Client & Fabric API...")
                ))

                api_path, api_filename = self.ensure_fabric_api_jar(vinfo["mc"])

                inst_dir = self.get_instance_dir(vinfo["id"])
                mods_dir = inst_dir / "mods"
                cfg_dir = inst_dir / "config"
                mods_dir.mkdir(parents=True, exist_ok=True)
                cfg_dir.mkdir(parents=True, exist_ok=True)
                try:
                    (cfg_dir / "pixclient_launcher.dat").write_text(APP_VERSION, encoding="utf-8")
                except Exception:
                    pass

                mod_jar = self.get_stored_mod_jar(vinfo["id"])
                for old in mods_dir.glob("*.jar"):
                    low = old.name.lower()
                    if "pixhack" in low or "pixclient" in low or "fabric-api" in low or low.startswith("v1.") or low.startswith("v2."):
                        old.unlink(missing_ok=True)
                if mod_jar and mod_jar.exists():
                    out_mod_name = f"{vinfo['brand'].lower().replace(' ', '')}-{vinfo['id']}.jar"
                    shutil.copy2(mod_jar, mods_dir / out_mod_name)
                if api_path and api_path.exists():
                    shutil.copy2(api_path, mods_dir / api_filename)

                global_cfg = mc_dir / "config"
                if global_cfg.exists():
                    for lf in vinfo["license_files"]:
                        src_lic = global_cfg / lf
                        dst_lic = cfg_dir / lf
                        if src_lic.exists() and not dst_lic.exists():
                            shutil.copy2(src_lic, dst_lic)
                for shared_file in ("servers.dat", "options.txt"):
                    src_f = mc_dir / shared_file
                    dst_f = inst_dir / shared_file
                    if src_f.exists() and not dst_f.exists():
                        try:
                            shutil.copy2(src_f, dst_f)
                        except Exception:
                            pass

                self.root.after(0, lambda: (
                    self.play_btn.set_busy(True, "OEFFNE MINECRAFT LAUNCHER...", 0.88),
                    self.set_status("Trage Pix Client Profil & Logo im Minecraft Launcher ein...")
                ))
                self.update_all_launcher_profiles(mc_dir, vinfo, fabric_id, inst_dir)

                launched = self.start_minecraft_launcher()
                self.root.after(0, lambda: self._finish_launch(vinfo, fabric_id, api_path is not None, launched))
            except Exception as exc:
                self.root.after(0, lambda: self._fail_launch(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_launch(self, vinfo: dict, fabric_id: str, has_api: bool, launched: bool):
        self._launching = False
        self.play_btn.set_busy(False, f"▶  START  —  {vinfo['label'].upper()}", 0.0)
        self.refresh_ui()
        api_note = "inkl. Fabric API" if has_api else "ohne Fabric API (offline)"
        if launched:
            self.set_status(
                f"Minecraft Launcher gestartet! Waehle '{vinfo['label']} [MC {vinfo['mc']}]' ({api_note}) und klicke auf Spielen.",
                ok=True
            )
            if self.auto_minimize_var.get():
                try:
                    self.root.after(700, self.root.iconify)
                except Exception:
                    pass
        else:
            self.set_status(f"Profil '{vinfo['label']}' fertig ({fabric_id}) — bitte Minecraft Launcher starten.", ok=True)
            messagebox.showinfo(
                "Bereit zum Spielen",
                f"{vinfo['label']} ({fabric_id}) wurde vollstaendig eingerichtet!\n\n"
                f"Oeffne jetzt den Minecraft Launcher und waehle '{vinfo['label']} [MC {vinfo['mc']}]'."
            )

    def _fail_launch(self, err_msg: str):
        self._launching = False
        vinfo = self.get_version_info(self.selected_id)
        self.play_btn.set_busy(False, f"▶  START  —  {vinfo['label'].upper()}", 0.0)
        self.set_status(f"Fehler beim Einrichten: {err_msg}", error=True)
        messagebox.showerror("Start-Fehler", f"Konnte Fabric / Profil nicht einrichten:\n\n{err_msg}")

    def _get_mc_profile_icon_data_uri(self) -> str:
        for rel in ("assets/mc_profile_icon.png", "assets/logo_card.png", "assets/icons/icon_64.png"):
            p = resource_path(rel)
            if p.exists():
                try:
                    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
                    return f"data:image/png;base64,{b64}"
                except Exception:
                    pass
        return "Amethyst_Block"

    def update_all_launcher_profiles(self, mc_dir: Path, vinfo: dict, fabric_id: str, inst_dir: Path):
        candidates = [
            mc_dir / "launcher_profiles.json",
            mc_dir / "launcher_profiles_microsoft_store.json",
        ]
        ram_gb = int(self.ram_var.get())
        profile_key = f"pixclient_{vinfo['id'].replace('.', '_')}"
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        icon_uri = self._get_mc_profile_icon_data_uri()
        jvm_extra = f" {FPS_BOOST_FLAGS}" if self.fps_boost_var.get() else ""

        for pf in candidates:
            if not pf.exists():
                continue
            backup = pf.with_suffix(".pixclient.bak")
            if not backup.exists():
                try:
                    shutil.copy2(pf, backup)
                except Exception:
                    pass
            try:
                data = json.loads(pf.read_text(encoding="utf-8"))
            except Exception:
                continue

            profiles = data.setdefault("profiles", {})
            profiles[profile_key] = {
                "name": f"{vinfo['label']} [MC {vinfo['mc']}]",
                "type": "custom",
                "created": profiles.get(profile_key, {}).get("created", now_iso),
                "lastUsed": now_iso,
                "icon": icon_uri,
                "lastVersionId": fabric_id,
                "gameDir": str(inst_dir),
                "javaArgs": f"-Xmx{ram_gb}G -Xms{min(ram_gb, 2)}G -Dpixclient.launcher.version={APP_VERSION}{jvm_extra}",
            }
            if "selectedProfile" in data:
                data["selectedProfile"] = profile_key
            pf.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def start_minecraft_launcher(self) -> bool:
        custom = self.custom_launcher_var.get().strip()
        if custom and Path(custom).exists():
            try:
                subprocess.Popen([custom], close_fds=True)
                return True
            except Exception:
                pass

        if sys.platform == "win32":
            candidates = [
                Path(r"C:\XboxGames\Minecraft Launcher\Content\Minecraft.exe"),
                Path(r"C:\Program Files (x86)\Minecraft Launcher\MinecraftLauncher.exe"),
                Path(r"C:\Program Files\Minecraft Launcher\MinecraftLauncher.exe"),
            ]
            for c in candidates:
                if c.exists():
                    try:
                        subprocess.Popen([str(c)], close_fds=True)
                        return True
                    except Exception:
                        pass
            try:
                subprocess.Popen(
                    ["explorer.exe", r"shell:AppsFolder\Microsoft.4297127D64EC6_8wekyb3d8bbwe!Minecraft"],
                    close_fds=True
                )
                return True
            except Exception:
                return False
        return False

    # ------------------------------------------------------------------
    # ORDNER & KOMPAKTES 2-SPALTEN EINSTELLUNGSFENSTER (KEIN SCROLLEN NOETIG, SPEICHERN IMMER FIX!)
    # ------------------------------------------------------------------
    def open_current_instance_dir(self):
        d = self.get_instance_dir(self.selected_id)
        d.mkdir(parents=True, exist_ok=True)
        self.open_folder(d)

    def open_folder(self, path: Path):
        path.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(str(path))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except Exception as e:
            self.set_status(f"Ordner konnte nicht geoeffnet werden: {e}", error=True)

    def open_settings_dialog(self):
        win = tk.Toplevel(self.root)
        win.title(f"Pix Client Launcher {APP_VERSION} — Einstellungen")
        win.geometry("880x500")
        win.minsize(780, 440)
        win.configure(bg=PANEL)
        win.transient(self.root)
        win.grab_set()

        prev_theme = self.theme_var.get()

        def reset_first_run():
            self.first_run_completed = False
            self.save_config()
            win.destroy()
            self.setup_overlay = FirstRunSetupOverlay(self, self._on_first_run_confirmed)
            self.setup_overlay.start()

        def save_and_close():
            theme_changed = (self.theme_var.get() != prev_theme)
            self.save_config()
            win.destroy()
            if theme_changed:
                self.rebuild_ui()
                t_name = THEMES.get(self.theme_var.get(), {}).get("name", self.theme_var.get())
                self.set_status(f"Einstellungen gespeichert — Design gewechselt zu: {t_name}", ok=True)
            else:
                self.refresh_ui()
                self.set_status("Einstellungen gespeichert.", ok=True)

        # WICHTIG: Untere Button-Leiste ZUERST mit side="bottom" packen!
        # Dadurch bleibt der SPEICHERN-Button bei JEDER Fenstergroesse & Windows-Skalierung 100% sichtbar!
        footer_sep = tk.Frame(win, bg=BORDER, height=2)
        footer_sep.pack(fill="x", side="bottom")
        footer = tk.Frame(win, bg=SUB_CARD, height=58)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self.make_btn(footer, "Mod-Tresor", lambda: self.open_folder(self.vault_dir), bg=CARD, fg=CYAN).pack(side="left", padx=(14, 6), pady=12)
        self.make_btn(footer, "Ersteinrichtung neu", reset_first_run, bg=CARD, fg=MAGENTA).pack(side="left", padx=4, pady=12)
        self.make_btn(footer, "✖ App Beenden", lambda: (win.destroy(), self.force_quit_app()), bg=CARD, fg=RED).pack(side="left", padx=4, pady=12)
        self.make_btn(footer, "✔  SPEICHERN", save_and_close, bg=GREEN, fg="#06190f").pack(side="right", padx=(6, 14), pady=12)
        self.make_btn(footer, "Abbrechen", win.destroy, bg=CARD, fg=MUTED).pack(side="right", padx=4, pady=12)

        # 2-Spalten-Raster fuer alle Optionen (kompakt, passt ohne Scrollen auf jeden Bildschirm!)
        grid = tk.Frame(win, bg=PANEL)
        grid.pack(fill="both", expand=True, padx=14, pady=12)
        grid.grid_columnconfigure(0, weight=1, uniform="setcol")
        grid.grid_columnconfigure(1, weight=1, uniform="setcol")
        grid.grid_rowconfigure(0, weight=1)

        left_col = tk.Frame(grid, bg=PANEL)
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        right_col = tk.Frame(grid, bg=PANEL)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        # --- LINKE SPALTE: Design + Start-/Schliess-Animation ---
        theme_box = tk.Frame(left_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        theme_box.pack(fill="x", pady=(0, 8))
        tk.Label(theme_box, text="Design & Farbschema (Dark Modus / Hell / Neon):", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 4))
        t_grid = tk.Frame(theme_box, bg=CARD)
        t_grid.pack(fill="x", padx=8, pady=(0, 8))
        for idx, (tkey, tdata) in enumerate(THEMES.items()):
            tk.Radiobutton(
                t_grid, text=tdata["name"], variable=self.theme_var, value=tkey,
                bg=CARD, fg=TEXT, selectcolor=INPUT_BG,
                activebackground=CARD, activeforeground=ACCENT,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).grid(row=idx // 2, column=idx % 2, sticky="w", padx=6, pady=2)

        intro_box = tk.Frame(left_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        intro_box.pack(fill="both", expand=True)
        tk.Label(intro_box, text="Start- & Schliess-Animation:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 4))

        intro_options = [
            ("default", "Standard: 1. Mal 30s Intro, ab 2. Mal 6s Intro", CYAN),
            ("always_30s", "Immer 30-Sekunden Epic-Intro beim Oeffnen", MAGENTA),
            ("none", "Gar kein Intro beim Oeffnen", MUTED),
        ]
        for val, label, col in intro_options:
            tk.Radiobutton(
                intro_box, text=label, variable=self.intro_mode_var, value=val,
                bg=CARD, fg=col, selectcolor=INPUT_BG,
                activebackground=CARD, activeforeground=col,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(anchor="w", padx=12, pady=2)

        tk.Frame(intro_box, bg=BORDER_DIM, height=1).pack(fill="x", padx=12, pady=6)
        tk.Checkbutton(
            intro_box,
            text="3-Sekunden Cyber Schliess-Animation beim Beenden",
            variable=self.close_anim_var,
            bg=CARD, fg=GOLD, selectcolor=INPUT_BG,
            activebackground=CARD, activeforeground=GOLD,
            font=("Segoe UI", 8, "bold"), cursor="hand2"
        ).pack(anchor="w", padx=12, pady=(0, 8))

        # --- RECHTE SPALTE: RAM, Performance & Pfade ---
        perf_box = tk.Frame(right_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        perf_box.pack(fill="x", pady=(0, 8))
        tk.Label(perf_box, text="Performance, RAM & Komfort:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 4))

        ram_row = tk.Frame(perf_box, bg=CARD)
        ram_row.pack(fill="x", padx=10, pady=(0, 6))
        tk.Label(ram_row, text="RAM:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(2, 6))
        for gb in (2, 4, 6, 8, 12, 16):
            tk.Radiobutton(
                ram_row, text=f"{gb}G", variable=self.ram_var, value=gb,
                bg=CARD, fg=CYAN, selectcolor=INPUT_BG,
                activebackground=CARD, activeforeground=CYAN,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(side="left", padx=2)

        for var, txt in (
            (self.fps_boost_var, "FPS-Boost JVM-Flags aktivieren"),
            (self.run_in_bg_var, "Im Hintergrund im System-Tray laufen (X minimiert statt zu beenden)"),
            (self.auto_minimize_var, "Launcher nach Minecraft-Start minimieren"),
            (self.auto_rotate_3d_var, "3D-Skin auf der Buehne automatisch drehen"),
        ):
            tk.Checkbutton(
                perf_box, text=txt, variable=var,
                bg=CARD, fg=TEXT, selectcolor=INPUT_BG,
                activebackground=CARD, activeforeground=TEXT,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(anchor="w", padx=12, pady=2)
        tk.Frame(perf_box, bg=CARD, height=6).pack()

        path_box = tk.Frame(right_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        path_box.pack(fill="both", expand=True)
        tk.Label(path_box, text=".minecraft Ordner:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(8, 2))
        r1 = tk.Frame(path_box, bg=CARD)
        r1.pack(fill="x", padx=12, pady=(0, 8))
        tk.Entry(r1, textvariable=self.mc_dir_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat").pack(side="left", fill="x", expand=True, ipady=4)
        self.make_btn(r1, "Waehlen...", lambda: self.pick_dir(self.mc_dir_var), bg=SUB_CARD, fg=TEXT).pack(side="left", padx=(6, 0))

        tk.Label(path_box, text="Eigener Launcher .exe (optional, leer = Offizieller Launcher):", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(2, 2))
        r2 = tk.Frame(path_box, bg=CARD)
        r2.pack(fill="x", padx=12, pady=(0, 8))
        tk.Entry(r2, textvariable=self.custom_launcher_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat").pack(side="left", fill="x", expand=True, ipady=4)
        self.make_btn(r2, "Waehlen...", lambda: self.pick_exe(self.custom_launcher_var), bg=SUB_CARD, fg=TEXT).pack(side="left", padx=(6, 0))

    def pick_dir(self, var: tk.StringVar):
        d = filedialog.askdirectory(initialdir=var.get() or str(Path.home()))
        if d:
            var.set(d)

    def pick_exe(self, var: tk.StringVar):
        f = filedialog.askopenfilename(filetypes=[("Windows Programm", "*.exe"), ("Alle Dateien", "*.*")])
        if f:
            var.set(f)

def main():
    init_windows_hidpi_and_appid()
    root = tk.Tk()
    PixClientLauncherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
