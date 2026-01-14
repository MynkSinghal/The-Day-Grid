from flask import Flask, send_file, request, send_from_directory
import datetime
import calendar
from PIL import Image, ImageDraw, ImageFont
import io
import os
import urllib.request
import json

app = Flask(__name__)

# --- Configuration & Themes ---
IMAGE_WIDTH = 1170
IMAGE_HEIGHT = 2532

# Default (Year) Grid Settings
GRID_COLS = 15
GRID_ROWS = 25
DOT_RADIUS = 18
DOT_PADDING = 15

# Define Color Palettes - Expanded with popular themes
THEMES = {
    # === ORIGINAL THEMES ===
    'dark': {
        'BG': (0, 0, 0),
        'ACTIVE': (255, 105, 60),    # Orange
        'PASSED': (255, 255, 255),   # White
        'INACTIVE': (68, 68, 70),    # Dim Gray
        'WEEKEND': (44, 44, 46),     # Darker Gray for Weekends
        'SPECIAL': (255, 215, 0),    # Gold
        'TEXT': (255, 255, 255)      # White Text
    },
    'light': {
        'BG': (242, 242, 247),       # iOS Light Gray
        'ACTIVE': (255, 105, 60),    # Orange
        'PASSED': (60, 60, 67),      # Dark Gray (Completed)
        'INACTIVE': (209, 209, 214), # Light Gray (Future)
        'WEEKEND': (229, 229, 234),  # Slightly different gray
        'SPECIAL': (255, 204, 0),    # Gold
        'TEXT': (0, 0, 0)            # Black Text
    },
    
    # === NORD THEME (Arctic, bluish) ===
    'nord': {
        'BG': (46, 52, 64),          # Polar Night
        'ACTIVE': (136, 192, 208),   # Frost Blue
        'PASSED': (229, 233, 240),   # Snow Storm
        'INACTIVE': (67, 76, 94),    # Polar Night lighter
        'WEEKEND': (59, 66, 82),     # Polar Night mid
        'SPECIAL': (235, 203, 139),  # Aurora Yellow
        'TEXT': (236, 239, 244)      # Snow Storm
    },
    'nord_light': {
        'BG': (236, 239, 244),       # Snow Storm
        'ACTIVE': (94, 129, 172),    # Frost darker
        'PASSED': (76, 86, 106),     # Polar Night
        'INACTIVE': (216, 222, 233), # Snow Storm darker
        'WEEKEND': (229, 233, 240),  # Snow Storm mid
        'SPECIAL': (208, 135, 112),  # Aurora Orange
        'TEXT': (46, 52, 64)         # Polar Night
    },
    
    # === DRACULA THEME (Purple/Pink) ===
    'dracula': {
        'BG': (40, 42, 54),          # Background
        'ACTIVE': (255, 121, 198),   # Pink
        'PASSED': (248, 248, 242),   # Foreground
        'INACTIVE': (68, 71, 90),    # Current Line
        'WEEKEND': (55, 57, 73),     # Darker
        'SPECIAL': (241, 250, 140),  # Yellow
        'TEXT': (248, 248, 242)      # Foreground
    },
    
    # === CATPPUCCIN MOCHA (Warm dark) ===
    'catppuccin_mocha': {
        'BG': (30, 30, 46),          # Base
        'ACTIVE': (245, 194, 231),   # Pink
        'PASSED': (205, 214, 244),   # Text
        'INACTIVE': (69, 71, 90),    # Surface1
        'WEEKEND': (49, 50, 68),     # Surface0
        'SPECIAL': (249, 226, 175),  # Yellow
        'TEXT': (205, 214, 244)      # Text
    },
    'catppuccin_latte': {
        'BG': (239, 241, 245),       # Base
        'ACTIVE': (234, 118, 203),   # Pink
        'PASSED': (76, 79, 105),     # Text
        'INACTIVE': (204, 208, 218), # Surface1
        'WEEKEND': (220, 224, 232),  # Surface0
        'SPECIAL': (223, 142, 29),   # Yellow
        'TEXT': (76, 79, 105)        # Text
    },
    
    # === TOKYO NIGHT ===
    'tokyo_night': {
        'BG': (26, 27, 38),          # Background
        'ACTIVE': (187, 154, 247),   # Purple
        'PASSED': (192, 202, 245),   # Foreground
        'INACTIVE': (52, 59, 88),    # Dark3
        'WEEKEND': (41, 46, 66),     # Dark2
        'SPECIAL': (224, 175, 104),  # Orange
        'TEXT': (192, 202, 245)      # Foreground
    },
    'tokyo_night_light': {
        'BG': (213, 214, 219),       # Background
        'ACTIVE': (118, 74, 188),    # Purple
        'PASSED': (52, 59, 88),      # Text
        'INACTIVE': (184, 187, 198), # Surface
        'WEEKEND': (199, 201, 210),  # Surface lighter
        'SPECIAL': (150, 88, 42),    # Orange
        'TEXT': (52, 59, 88)         # Text
    },
    
    # === GRUVBOX ===
    'gruvbox_dark': {
        'BG': (40, 40, 40),          # bg0
        'ACTIVE': (251, 73, 52),     # Red
        'PASSED': (235, 219, 178),   # fg
        'INACTIVE': (80, 73, 69),    # bg2
        'WEEKEND': (60, 56, 54),     # bg1
        'SPECIAL': (250, 189, 47),   # Yellow
        'TEXT': (235, 219, 178)      # fg
    },
    'gruvbox_light': {
        'BG': (251, 241, 199),       # bg0
        'ACTIVE': (204, 36, 29),     # Red
        'PASSED': (60, 56, 54),      # fg
        'INACTIVE': (213, 196, 161), # bg2
        'WEEKEND': (235, 219, 178),  # bg1
        'SPECIAL': (215, 153, 33),   # Yellow
        'TEXT': (60, 56, 54)         # fg
    },
    
    # === ONE DARK ===
    'one_dark': {
        'BG': (40, 44, 52),          # Background
        'ACTIVE': (224, 108, 117),   # Red
        'PASSED': (171, 178, 191),   # Foreground
        'INACTIVE': (62, 68, 81),    # Gutter
        'WEEKEND': (50, 55, 65),     # Darker
        'SPECIAL': (229, 192, 123),  # Yellow
        'TEXT': (171, 178, 191)      # Foreground
    },
    
    # === SOLARIZED ===
    'solarized_dark': {
        'BG': (0, 43, 54),           # base03
        'ACTIVE': (211, 54, 130),    # Magenta
        'PASSED': (131, 148, 150),   # base0
        'INACTIVE': (7, 54, 66),     # base02
        'WEEKEND': (0, 37, 46),      # Darker
        'SPECIAL': (181, 137, 0),    # Yellow
        'TEXT': (131, 148, 150)      # base0
    },
    'solarized_light': {
        'BG': (253, 246, 227),       # base3
        'ACTIVE': (211, 54, 130),    # Magenta
        'PASSED': (101, 123, 131),   # base00
        'INACTIVE': (238, 232, 213), # base2
        'WEEKEND': (245, 239, 220),  # Lighter
        'SPECIAL': (181, 137, 0),    # Yellow
        'TEXT': (101, 123, 131)      # base00
    },
    
    # === ROSE PINE ===
    'rose_pine': {
        'BG': (25, 23, 36),          # Base
        'ACTIVE': (235, 188, 186),   # Rose
        'PASSED': (224, 222, 244),   # Text
        'INACTIVE': (38, 35, 53),    # Surface
        'WEEKEND': (31, 29, 46),     # Overlay
        'SPECIAL': (246, 193, 119),  # Gold
        'TEXT': (224, 222, 244)      # Text
    },
    'rose_pine_dawn': {
        'BG': (250, 244, 237),       # Base
        'ACTIVE': (180, 99, 122),    # Rose
        'PASSED': (87, 82, 121),     # Text
        'INACTIVE': (242, 233, 222), # Surface
        'WEEKEND': (247, 240, 231),  # Overlay
        'SPECIAL': (234, 157, 52),   # Gold
        'TEXT': (87, 82, 121)        # Text
    },
    
    # === MONOKAI ===
    'monokai': {
        'BG': (39, 40, 34),          # Background
        'ACTIVE': (249, 38, 114),    # Pink
        'PASSED': (248, 248, 242),   # Foreground
        'INACTIVE': (62, 61, 50),    # Comment-ish
        'WEEKEND': (50, 50, 43),     # Darker
        'SPECIAL': (230, 219, 116),  # Yellow
        'TEXT': (248, 248, 242)      # Foreground
    },
    
    # === AURA (Deep purple) ===
    'aura': {
        'BG': (21, 20, 27),          # Background
        'ACTIVE': (163, 117, 233),   # Purple
        'PASSED': (237, 237, 237),   # Foreground
        'INACTIVE': (40, 38, 51),    # Surface
        'WEEKEND': (29, 28, 38),     # Darker
        'SPECIAL': (255, 173, 96),   # Orange
        'TEXT': (237, 237, 237)      # Foreground
    },
    
    # === GITHUB ===
    'github_dark': {
        'BG': (13, 17, 23),          # Background
        'ACTIVE': (88, 166, 255),    # Blue
        'PASSED': (230, 237, 243),   # Foreground
        'INACTIVE': (48, 54, 61),    # Border
        'WEEKEND': (33, 38, 45),     # Darker
        'SPECIAL': (210, 168, 255),  # Purple
        'TEXT': (230, 237, 243)      # Foreground
    },
    'github_light': {
        'BG': (255, 255, 255),       # Background
        'ACTIVE': (9, 105, 218),     # Blue
        'PASSED': (31, 35, 40),      # Foreground
        'INACTIVE': (208, 215, 222), # Border
        'WEEKEND': (234, 238, 242),  # Lighter
        'SPECIAL': (130, 80, 223),   # Purple
        'TEXT': (31, 35, 40)         # Foreground
    },
    
    # === MIDNIGHT (Deep blue) ===
    'midnight': {
        'BG': (15, 20, 35),          # Deep Navy
        'ACTIVE': (100, 200, 255),   # Cyan
        'PASSED': (200, 210, 230),   # Light Blue-Gray
        'INACTIVE': (35, 45, 70),    # Navy Mid
        'WEEKEND': (25, 32, 52),     # Navy Dark
        'SPECIAL': (255, 180, 100),  # Warm Orange
        'TEXT': (200, 210, 230)      # Light Blue-Gray
    },
    
    # === SUNSET (Warm oranges/reds) ===
    'sunset': {
        'BG': (30, 20, 25),          # Dark Warm
        'ACTIVE': (255, 100, 80),    # Coral
        'PASSED': (255, 220, 200),   # Warm Light
        'INACTIVE': (60, 40, 45),    # Warm Mid
        'WEEKEND': (45, 30, 35),     # Warm Dark
        'SPECIAL': (255, 200, 50),   # Golden Yellow
        'TEXT': (255, 220, 200)      # Warm Light
    },
    
    # === FOREST (Greens) ===
    'forest': {
        'BG': (20, 30, 25),          # Deep Forest
        'ACTIVE': (80, 200, 120),    # Emerald
        'PASSED': (200, 230, 210),   # Light Mint
        'INACTIVE': (40, 60, 50),    # Forest Mid
        'WEEKEND': (30, 45, 38),     # Forest Dark
        'SPECIAL': (255, 215, 100),  # Warm Gold
        'TEXT': (200, 230, 210)      # Light Mint
    },
    
    # === OCEAN (Teals/Blues) ===
    'ocean': {
        'BG': (15, 30, 40),          # Deep Ocean
        'ACTIVE': (64, 224, 208),    # Turquoise
        'PASSED': (200, 230, 240),   # Light Aqua
        'INACTIVE': (35, 60, 75),    # Ocean Mid
        'WEEKEND': (25, 45, 58),     # Ocean Dark
        'SPECIAL': (255, 200, 100),  # Coral Gold
        'TEXT': (200, 230, 240)      # Light Aqua
    },
    
    # === MONOCHROME ===
    'monochrome': {
        'BG': (18, 18, 18),          # Near Black
        'ACTIVE': (255, 255, 255),   # Pure White
        'PASSED': (180, 180, 180),   # Light Gray
        'INACTIVE': (50, 50, 50),    # Dark Gray
        'WEEKEND': (35, 35, 35),     # Darker Gray
        'SPECIAL': (220, 220, 220),  # Off White
        'TEXT': (255, 255, 255)      # White
    },
    'monochrome_light': {
        'BG': (250, 250, 250),       # Near White
        'ACTIVE': (20, 20, 20),      # Near Black
        'PASSED': (80, 80, 80),      # Dark Gray
        'INACTIVE': (210, 210, 210), # Light Gray
        'WEEKEND': (230, 230, 230),  # Lighter Gray
        'SPECIAL': (60, 60, 60),     # Darker Gray
        'TEXT': (20, 20, 20)         # Near Black
    },
    
    # === CYBERPUNK (Neon) ===
    'cyberpunk': {
        'BG': (10, 10, 20),          # Deep Dark
        'ACTIVE': (255, 0, 128),     # Hot Pink
        'PASSED': (0, 255, 255),     # Cyan
        'INACTIVE': (30, 30, 50),    # Dark Purple
        'WEEKEND': (20, 20, 35),     # Darker
        'SPECIAL': (255, 255, 0),    # Yellow
        'TEXT': (0, 255, 255)        # Cyan
    },
    
    # === LAVENDER ===
    'lavender': {
        'BG': (30, 25, 40),          # Dark Lavender
        'ACTIVE': (200, 150, 255),   # Bright Lavender
        'PASSED': (230, 220, 250),   # Light Lavender
        'INACTIVE': (55, 45, 75),    # Mid Lavender
        'WEEKEND': (42, 35, 58),     # Darker Lavender
        'SPECIAL': (255, 200, 220),  # Pink
        'TEXT': (230, 220, 250)      # Light Lavender
    },
    
    # === COFFEE (Warm browns) ===
    'coffee': {
        'BG': (30, 25, 22),          # Dark Coffee
        'ACTIVE': (200, 140, 80),    # Caramel
        'PASSED': (230, 215, 200),   # Cream
        'INACTIVE': (60, 50, 45),    # Mid Coffee
        'WEEKEND': (45, 38, 33),     # Darker Coffee
        'SPECIAL': (255, 180, 100),  # Honey
        'TEXT': (230, 215, 200)      # Cream
    },
}

# Helper function to parse custom colors from hex
def hex_to_rgb(hex_color):
    """Convert hex color string to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 6:
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    return None

# Font Paths
FONT_DIR = os.path.join(os.path.dirname(__file__), 'fonts')
FONT_PATH = os.path.join(FONT_DIR, 'Roboto-Regular.ttf')
FONT_SIGNATURE_PATH = os.path.join(FONT_DIR, 'Buffalo.otf')

# --- Helper: Fetch Emoji Image ---
emoji_cache = {}

def get_emoji_image(emoji_char):
    """Downloads the PNG representation of an emoji from Twemoji CDN."""
    if emoji_char in emoji_cache:
        return emoji_cache[emoji_char]
    
    try:
        # Get hex codepoint (e.g. 🍰 -> 1f382)
        codepoint = "-".join([f"{ord(c):x}" for c in emoji_char if ord(c) != 0xfe0f])
        
        url = f"https://cdnjs.cloudflare.com/ajax/libs/twemoji/14.0.2/72x72/{codepoint}.png"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        
        with urllib.request.urlopen(req) as response:
            data = response.read()
            img = Image.open(io.BytesIO(data)).convert("RGBA")
            emoji_cache[emoji_char] = img
            return img
    except Exception as e:
        print(f"Failed to download emoji {emoji_char}: {e}")
        return None

# --- THE DASHBOARD ---
HTML_DASHBOARD = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>The Grid Generator</title>
    <meta name="description" content="Visualize your year. A minimal wallpaper generator for iOS.">

    <meta property="og:type" content="website">
    <meta property="og:url" content="https://the-day-grid.vercel.app/">
    <meta property="og:title" content="The Grid.">
    <meta property="og:description" content="Visualize your year. Don't waste it.">
    <meta property="og:image" content="https://the-day-grid.vercel.app/api/image?theme=dark&mode=year&bar_style=segmented">

    <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><circle cx=%2250%22 cy=%2250%22 r=%2250%22 fill=%22%23ff693c%22/></svg>">
    <link rel="apple-touch-icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><rect width=%22100%22 height=%22100%22 fill=%22%231c1c1e%22/><circle cx=%2250%22 cy=%2250%22 r=%2240%22 fill=%22%23ff693c%22/></svg>">

    <script defer src="/_vercel/insights/script.js"></script>

    <style>
        /* Load Custom Font for Live Preview */
        @font-face {
            font-family: 'SignatureFont';
            src: url('/fonts/Buffalo.otf');
        }

        body { 
            background: #1c1c1e; 
            color: white; 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; 
            display: flex; 
            flex-direction: column; 
            align-items: center; 
            min-height: 100dvh; 
            margin: 0; 
            padding: 10vh 20px 40px 20px; 
            box-sizing: border-box; 
            overflow-x: hidden; 
        }

        .header-section { margin-bottom: 30px; text-align: center; width: 100%; }
        h1 { font-weight: 900; letter-spacing: -1px; margin: 0 0 5px 0; font-size: 2.5rem; display: flex; align-items: center; justify-content: center; gap: 8px; }
        
        /* Title Animation CSS */
        #animated-title {
            transition: width 0.4s cubic-bezier(0.25, 0.8, 0.25, 1), opacity 0.2s ease-in-out;
            opacity: 1;
            display: inline-flex;
            justify-content: center;
            align-items: center;
            vertical-align: middle;
            overflow: hidden;
            white-space: nowrap;
            height: 40px;
            cursor: pointer;
        }
        
        #ruler {
            visibility: hidden;
            position: absolute;
            white-space: nowrap;
            font-weight: 900;
            font-size: 2.5rem; 
            letter-spacing: -1px;
            pointer-events: none;
        }

        .title-dot {
            width: 28px; 
            height: 28px;
            border-radius: 50%;
            display: inline-block;
            flex-shrink: 0;
        }
        
        .subtitle-container { display: flex; align-items: center; justify-content: center; gap: 8px; }
        p.subtitle { color: #888; text-align: center; line-height: 1.5; font-size: 0.95rem; margin: 0; }
        
        .info-btn { background: none; border: 1px solid #444; color: #888; border-radius: 50%; width: 20px; height: 20px; font-size: 12px; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all 0.2s; font-family: serif; font-weight: bold; }
        .info-btn:hover { border-color: #ff693c; color: #ff693c; }

        .content-wrapper { flex-grow: 1; display: flex; flex-direction: column; align-items: center; width: 100%; max-width: 330px; margin-bottom: 40px; }

        button.generate-btn { background: #ff693c; color: white; border: none; padding: 15px 30px; border-radius: 12px; font-weight: bold; font-size: 16px; cursor: pointer; width: 100%; transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1); box-shadow: 0 4px 15px rgba(255, 105, 60, 0.3); }
        button.generate-btn:hover { opacity: 0.9; }
        button.generate-btn.success { background: #34c759 !important; box-shadow: 0 4px 15px rgba(52, 199, 89, 0.3); transform: scale(0.98); }
        button.generate-btn:disabled { background: #333 !important; color: #666 !important; box-shadow: none !important; cursor: not-allowed; opacity: 1; }

        .separator { display: flex; align-items: center; justify-content: center; width: 100%; margin: 25px 0; color: #555; font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 1px; }
        .separator::before, .separator::after { content: ""; flex: 1; border-bottom: 1px solid #333; margin: 0 10px; }

        .customise-trigger { color: #888; background: #252527; border: 1px solid #333; padding: 12px 20px; border-radius: 12px; font-size: 0.9rem; cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 8px; transition: all 0.2s; font-weight: 500; width: 100%; box-sizing: border-box; }
        .customise-trigger:hover { background: #333; color: white; border-color: #555; }
        .arrow { font-size: 0.7rem; transition: transform 0.3s; }
        .customise-trigger.active .arrow { transform: rotate(180deg); }

        #custom-section { display: none; width: 100%; animation: slideDown 0.3s ease; border: 1px solid #333; border-radius: 12px; padding: 15px; margin-top: 10px; background: #232325; box-sizing: border-box; }
        
        h2 { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; color: #666; margin: 0 0 10px 0; }

        #date-list { display: flex; flex-direction: column; gap: 8px; margin-bottom: 15px; }
        .date-row { display: flex; gap: 8px; align-items: center; }
        
        .date-picker-group { display: flex; flex-grow: 1; gap: 5px; }
        select { background: #2c2c2e; border: 1px solid #444; padding: 10px; border-radius: 8px; color: white; font-family: inherit; font-size: 14px; outline: none; transition: border 0.2s; color-scheme: dark; box-sizing: border-box; }
        select:focus, input[type="text"]:focus { border-color: #ff693c; }
        .month-select { flex: 2; }
        .day-select { flex: 1; }

        .emoji-select { 
            flex-grow: 0 !important; 
            width: 60px !important; 
            font-size: 18px !important; 
            appearance: none; 
            -webkit-appearance: none; 
            cursor: pointer; 
            padding: 10px 0; 
            text-align: center;
            text-align-last: center; 
            -moz-text-align-last: center;
        }

        input[type="text"] { background: #2c2c2e; border: 1px solid #444; padding: 10px; border-radius: 8px; color: white; flex-grow: 1; font-family: inherit; font-size: 14px; outline: none; transition: border 0.2s; width: 100%; box-sizing: border-box; }
        
        #signature {
            font-family: 'SignatureFont', cursive;
            font-size: 28px;
            padding: 12px 10px;
            letter-spacing: 1px;
        }
        #signature::placeholder {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            font-size: 14px;
            letter-spacing: normal;
            opacity: 0.5;
            padding-top: 5px;
        }

        /* Toggle Switch CSS */
        .toggle-container { display: flex; align-items: center; justify-content: space-between; background: #2c2c2e; padding: 12px; border-radius: 8px; border: 1px solid #444; margin-bottom: 20px; }
        .toggle-label { font-size: 14px; font-weight: 500; }
        .switch { position: relative; display: inline-block; width: 44px; height: 24px; }
        .switch input { opacity: 0; width: 0; height: 0; }
        .slider { position: absolute; cursor: pointer; top: 0; left: 0; right: 0; bottom: 0; background-color: #444; -webkit-transition: .4s; transition: .4s; border-radius: 24px; }
        .slider:before { position: absolute; content: ""; height: 20px; width: 20px; left: 2px; bottom: 2px; background-color: white; -webkit-transition: .4s; transition: .4s; border-radius: 50%; }
        input:checked + .slider { background-color: #ff693c; }
        input:checked + .slider:before { transform: translateX(20px); }

        .btn-icon { background: #333; border: 1px solid #444; width: 38px; height: 38px; border-radius: 8px; display: flex; align-items: center; justify-content: center; cursor: pointer; color: #ff693c; font-size: 18px; flex-shrink: 0; }
        .btn-icon:hover { background: #444; }

        .btn-add { background: transparent; border: 1px dashed #444; color: #888; width: 100%; padding: 8px; border-radius: 8px; cursor: pointer; font-size: 13px; margin-bottom: 15px; transition: all 0.2s; }
        .btn-add:hover { border-color: #ff693c; color: #ff693c; }

        .theme-switch { display: flex; gap: 10px; background: #2c2c2e; padding: 4px; border-radius: 8px; width: 100%; box-sizing: border-box; margin-bottom: 15px; }
        .theme-option { flex: 1; text-align: center; padding: 8px; border-radius: 6px; cursor: pointer; font-weight: 600; font-size: 13px; color: #888; transition: all 0.2s; }
        .theme-option.active { background: #444; color: white; }
        input[type="radio"] { display: none; }
        
        button.generate-custom-btn { background: #333; color: white; border: 1px solid #555; padding: 12px; border-radius: 8px; font-weight: bold; font-size: 14px; cursor: pointer; width: 100%; transition: all 0.2s; }
        button.generate-custom-btn:hover { background: #ff693c; border-color: #ff693c; }

        .result { margin-top: 20px; display: none; text-align: center; animation: slideUp 0.5s ease; width: 100%; border-top: 1px solid #333; padding-top: 20px; }
        .default-success { color: #ff693c; font-weight: bold; font-size: 1.1rem; margin-bottom: 20px; display: none; }
        .mock-msg { color: #ff453a; font-size: 0.85rem; margin-bottom: 20px; line-height: 1.4; display: none; border: 1px solid #ff453a; padding: 12px; border-radius: 12px; background: rgba(255, 69, 58, 0.1); text-align: left; }
        .custom-url-display { display: none; }

        .url-container { display: flex; gap: 10px; margin: 10px 0; }
        .url-box { background: #000; padding: 12px; border-radius: 8px; font-family: monospace; font-size: 13px; color: #ff693c; border: 1px solid #333; flex-grow: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .copy-btn { background: #333; border: 1px solid #444; border-radius: 8px; cursor: pointer; color: white; padding: 0 15px; font-weight: bold; transition: background 0.2s; }
        
        /* IPHONE MOCKUP CSS */
        .iphone-mockup {
            width: 280px;
            aspect-ratio: 9 / 19.5;
            background: #000;
            border-radius: 40px;
            border: 8px solid #2b2b2b;
            position: relative;
            margin: 20px auto;
            overflow: hidden;
            box-shadow: 0 20px 40px rgba(0,0,0,0.6);
            transition: all 0.3s ease;
        }
        
        /* DYNAMIC ISLAND STYLE (Default) */
        .iphone-mockup.dynamic-island .dynamic-island {
            width: 80px;
            height: 24px;
            background: #000;
            position: absolute;
            top: 12px;
            left: 50%;
            transform: translateX(-50%);
            border-radius: 20px;
            z-index: 10;
        }

        /* NOTCH STYLE */
        .iphone-mockup.notch .dynamic-island {
            width: 140px;
            height: 28px;
            background: #000;
            position: absolute;
            top: 0;
            left: 50%;
            transform: translateX(-50%);
            border-bottom-left-radius: 16px;
            border-bottom-right-radius: 16px;
            border-radius: 0 0 16px 16px; /* explicit standard */
            z-index: 10;
        }

        .mockup-img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }

        .shortcut-section { margin-top: 20px; background: #2c2c2e; padding: 15px; border-radius: 12px; border: 1px solid #444; }
        .shortcut-btn { background: white; color: black; display: block; width: 100%; padding: 12px; border-radius: 8px; font-weight: bold; text-decoration: none; margin-top: 10px; box-sizing: border-box; }
        
        footer { margin-top: auto; color: #555; font-family: 'Courier New', monospace; font-size: 13px; opacity: 0.8; padding-bottom: 10px; width: 100%; text-align: center; }
        
        .footer-link { color: #555; text-decoration: none; border-bottom: 1px dotted #555; transition: color 0.2s; cursor: pointer; font-size: 11px; margin-top: 5px; display: inline-block; }
        .footer-link:hover { color: #ff693c; border-color: #ff693c; }
        
        .labs-product { font-size: 10px; color: #555; margin-top: 8px; font-weight: 600; letter-spacing: 0.5px; }

        .modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0, 0, 0, 0.7); backdrop-filter: blur(5px); z-index: 1000; display: none; align-items: center; justify-content: center; opacity: 0; transition: opacity 0.3s; }
        .modal { 
            background: #1c1c1e; 
            border: 1px solid #333; 
            padding: 25px; 
            border-radius: 16px; 
            width: 90%; 
            max-width: 320px; 
            transform: scale(0.9); 
            transition: transform 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275); 
            box-shadow: 0 20px 50px rgba(0,0,0,0.5); 
            max-height: 70vh; /* Reduced from 80vh for safe top margin */
            overflow-y: auto; 
        }
        
        .modal h3 { margin-top: 0; color: white; text-align: center; }
        
        .color-legend { display: flex; flex-direction: column; gap: 15px; margin-top: 20px; }
        .legend-item { display: flex; align-items: center; gap: 15px; font-size: 0.95rem; color: #ccc; }
        .dot { width: 16px; height: 16px; border-radius: 50%; display: inline-block; flex-shrink: 0; }
        .dot.white { background: #fff; border: 1px solid #444; }
        .dot.orange { background: #ff693c; box-shadow: 0 0 8px rgba(255, 105, 60, 0.6); }
        .dot.yellow { background: #ffd700; box-shadow: 0 0 8px rgba(255, 215, 0, 0.6); }
        .dot.gray { background: #444446; }
        
        .close-modal { background: #333; border: none; color: white; width: 100%; padding: 12px; border-radius: 10px; margin-top: 25px; cursor: pointer; font-weight: 600; }

        /* Release Notes Styles */
        .release-list { text-align: left; padding-left: 20px; color: #ccc; font-size: 0.9rem; line-height: 1.6; margin-bottom: 25px; }
        .github-btn { display: block; background: transparent; border: 1px solid #555; color: #888; text-decoration: none; padding: 12px; border-radius: 10px; text-align: center; font-weight: 600; font-size: 14px; transition: all 0.2s; }
        .github-btn:hover { border-color: #ff693c; color: #ff693c; }

        /* NEW: Theme Preset Dropdown */
        .theme-preset-select { width: 100%; margin-bottom: 15px; }
        
        /* NEW: Color Picker Styles */
        .color-pickers-section { 
            display: none; 
            margin-top: 15px; 
            padding: 15px; 
            background: #1c1c1e; 
            border-radius: 8px; 
            border: 1px solid #444;
        }
        .color-pickers-section.active { display: block; }
        
        .color-picker-row { 
            display: flex; 
            align-items: center; 
            justify-content: space-between; 
            margin-bottom: 12px;
            padding: 8px 0;
            border-bottom: 1px solid #333;
        }
        .color-picker-row:last-child { border-bottom: none; margin-bottom: 0; }
        
        .color-picker-label { 
            font-size: 13px; 
            color: #aaa;
            flex: 1;
        }
        
        .color-picker-wrapper {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .color-picker-input {
            width: 40px;
            height: 40px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            padding: 0;
            background: none;
        }
        .color-picker-input::-webkit-color-swatch-wrapper { padding: 0; }
        .color-picker-input::-webkit-color-swatch { border-radius: 6px; border: 2px solid #555; }
        
        .color-hex-input {
            width: 80px;
            background: #2c2c2e;
            border: 1px solid #444;
            padding: 8px;
            border-radius: 6px;
            color: white;
            font-family: monospace;
            font-size: 12px;
            text-transform: uppercase;
        }
        
        .custom-colors-toggle {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #2c2c2e;
            padding: 12px;
            border-radius: 8px;
            border: 1px solid #444;
            margin-bottom: 10px;
            cursor: pointer;
            transition: all 0.2s;
        }
        .custom-colors-toggle:hover { border-color: #ff693c; }
        .custom-colors-toggle span { font-size: 14px; font-weight: 500; }
        .custom-colors-toggle .arrow { font-size: 0.7rem; transition: transform 0.3s; }
        .custom-colors-toggle.active .arrow { transform: rotate(180deg); }
        
        /* Theme Preview Dots */
        .theme-preview {
            display: flex;
            gap: 6px;
            margin-left: 10px;
        }
        .theme-preview-dot {
            width: 14px;
            height: 14px;
            border-radius: 50%;
            border: 1px solid #555;
        }

        @keyframes slideDown { from { opacity: 0; transform: translateY(-10px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes slideUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
    </style>
</head>
<body>
    <div class="header-section">
        <span id="ruler"></span>
        <h1>The <span id="animated-title" onclick="replayAnimation()">Grid.</span></h1>
        <div class="subtitle-container">
            <p class="subtitle">Visualize your year.</p>
            <button class="info-btn" onclick="openModal()" title="What do the colors mean?">i</button>
        </div>
    </div>
    
    <div class="content-wrapper">
        <button class="generate-btn" id="default-btn" onclick="generateDefault()">Get The Grid</button>

        <div class="separator">OR</div>

        <div class="customise-trigger" onclick="toggleCustomise(this)">
            <span>Customise</span>
            <span class="arrow">▼</span>
        </div>

        <div id="custom-section">
            <h2>View Mode</h2>
            <div style="margin-bottom: 20px;">
                <select id="view-mode" style="width: 100%">
                    <option value="year">Full Year (Default)</option>
                    <option value="segregated_months">Segregated Months</option>
                    <option value="quarter">Current Quarter</option>
                    <option value="month">Current Month</option>
                    <option value="fortnight">Fortnight (14 Days)</option>
                </select>
            </div>

            <h2>Visuals</h2>
            <div class="toggle-container">
                <span class="toggle-label">Highlight Weekends</span>
                <label class="switch">
                    <input type="checkbox" id="weekend-toggle">
                    <span class="slider"></span>
                </label>
            </div>

            <h2>Progress Bar Style</h2>
            <div style="margin-bottom: 20px;">
                <select id="bar-style" style="width: 100%">
                    <option value="segmented">Segmented (Default)</option>
                    <option value="solid">Solid</option>
                    <option value="minimal">Minimal</option>
                </select>
            </div>

            <h2>Dates of Importance</h2>
            <div id="date-list">
                </div>
            <button class="btn-add" onclick="addDate()">+ Add another date</button>

            <h2>Theme Preset</h2>
            <select id="theme-preset" class="theme-preset-select" onchange="onThemePresetChange()">
                <optgroup label="🌙 Dark Themes">
                    <option value="dark">Dark (Original)</option>
                    <option value="nord">Nord</option>
                    <option value="dracula">Dracula</option>
                    <option value="catppuccin_mocha">Catppuccin Mocha</option>
                    <option value="tokyo_night">Tokyo Night</option>
                    <option value="gruvbox_dark">Gruvbox Dark</option>
                    <option value="one_dark">One Dark</option>
                    <option value="solarized_dark">Solarized Dark</option>
                    <option value="rose_pine">Rosé Pine</option>
                    <option value="monokai">Monokai</option>
                    <option value="aura">Aura</option>
                    <option value="github_dark">GitHub Dark</option>
                    <option value="midnight">Midnight</option>
                    <option value="sunset">Sunset</option>
                    <option value="forest">Forest</option>
                    <option value="ocean">Ocean</option>
                    <option value="monochrome">Monochrome</option>
                    <option value="cyberpunk">Cyberpunk</option>
                    <option value="lavender">Lavender</option>
                    <option value="coffee">Coffee</option>
                </optgroup>
                <optgroup label="☀️ Light Themes">
                    <option value="light">Light (Original)</option>
                    <option value="nord_light">Nord Light</option>
                    <option value="catppuccin_latte">Catppuccin Latte</option>
                    <option value="tokyo_night_light">Tokyo Night Light</option>
                    <option value="gruvbox_light">Gruvbox Light</option>
                    <option value="solarized_light">Solarized Light</option>
                    <option value="rose_pine_dawn">Rosé Pine Dawn</option>
                    <option value="github_light">GitHub Light</option>
                    <option value="monochrome_light">Monochrome Light</option>
                </optgroup>
            </select>

            <!-- Custom Colors Toggle -->
            <div class="custom-colors-toggle" onclick="toggleCustomColors(this)">
                <span>🎨 Custom Colors</span>
                <span class="arrow">▼</span>
            </div>
            
            <div id="color-pickers-section" class="color-pickers-section">
                <p style="font-size: 11px; color: #666; margin: 0 0 15px 0; text-align: center;">Override preset colors or create your own palette</p>
                
                <div class="color-picker-row">
                    <span class="color-picker-label">Background</span>
                    <div class="color-picker-wrapper">
                        <input type="color" id="c_bg" class="color-picker-input" value="#000000" onchange="syncColorHex(this)">
                        <input type="text" id="c_bg_hex" class="color-hex-input" value="#000000" maxlength="7" onchange="syncColorPicker(this)">
                    </div>
                </div>
                
                <div class="color-picker-row">
                    <span class="color-picker-label">Today (Active)</span>
                    <div class="color-picker-wrapper">
                        <input type="color" id="c_active" class="color-picker-input" value="#ff693c" onchange="syncColorHex(this)">
                        <input type="text" id="c_active_hex" class="color-hex-input" value="#ff693c" maxlength="7" onchange="syncColorPicker(this)">
                    </div>
                </div>
                
                <div class="color-picker-row">
                    <span class="color-picker-label">Past Days</span>
                    <div class="color-picker-wrapper">
                        <input type="color" id="c_passed" class="color-picker-input" value="#ffffff" onchange="syncColorHex(this)">
                        <input type="text" id="c_passed_hex" class="color-hex-input" value="#ffffff" maxlength="7" onchange="syncColorPicker(this)">
                    </div>
                </div>
                
                <div class="color-picker-row">
                    <span class="color-picker-label">Future Days</span>
                    <div class="color-picker-wrapper">
                        <input type="color" id="c_inactive" class="color-picker-input" value="#444446" onchange="syncColorHex(this)">
                        <input type="text" id="c_inactive_hex" class="color-hex-input" value="#444446" maxlength="7" onchange="syncColorPicker(this)">
                    </div>
                </div>
                
                <div class="color-picker-row">
                    <span class="color-picker-label">Weekends</span>
                    <div class="color-picker-wrapper">
                        <input type="color" id="c_weekend" class="color-picker-input" value="#2c2c2e" onchange="syncColorHex(this)">
                        <input type="text" id="c_weekend_hex" class="color-hex-input" value="#2c2c2e" maxlength="7" onchange="syncColorPicker(this)">
                    </div>
                </div>
                
                <div class="color-picker-row">
                    <span class="color-picker-label">Special Dates</span>
                    <div class="color-picker-wrapper">
                        <input type="color" id="c_special" class="color-picker-input" value="#ffd700" onchange="syncColorHex(this)">
                        <input type="text" id="c_special_hex" class="color-hex-input" value="#ffd700" maxlength="7" onchange="syncColorPicker(this)">
                    </div>
                </div>
                
                <div class="color-picker-row">
                    <span class="color-picker-label">Text / Signature</span>
                    <div class="color-picker-wrapper">
                        <input type="color" id="c_text" class="color-picker-input" value="#ffffff" onchange="syncColorHex(this)">
                        <input type="text" id="c_text_hex" class="color-hex-input" value="#ffffff" maxlength="7" onchange="syncColorPicker(this)">
                    </div>
                </div>
                
                <button style="width: 100%; margin-top: 15px; padding: 10px; background: #333; border: 1px solid #444; border-radius: 6px; color: #888; cursor: pointer; font-size: 12px;" onclick="resetCustomColors()">Reset to Preset Colors</button>
            </div>

            <h2>Signature</h2>
            <div style="margin-bottom: 20px;">
                <input type="text" id="signature" placeholder="Add your signature..." maxlength="20">
            </div>

            <button class="generate-custom-btn" onclick="generateCustom()">Generate Custom Link</button>
        </div>

        <div class="result" id="result">
            <div id="default-success" class="default-success">✓ Link Copied.</div>
            <div id="mock-msg" class="mock-msg">You expanded the custom menu, changed absolutely nothing, and hit generate. We copied the link anyway, but we're judging you.</div>

            <div id="custom-url-display" class="custom-url-display">
                <p style="margin-bottom: 5px; font-size: 0.9rem; color: #888;">Step 1: Copy this URL.</p>
                <div class="url-container">
                    <div class="url-box" id="urlBox"></div>
                    <button class="copy-btn" onclick="copyToClipboard()">Copy</button>
                </div>
            </div>

            <div id="phone-frame" class="iphone-mockup dynamic-island">
                <div class="dynamic-island"></div>
                <img id="mockup-img" class="mockup-img" src="" alt="Preview">
            </div>

            <div class="shortcut-section">
                <p style="margin: 0 0 10px 0; font-size: 0.9rem; color: #ccc;">Step 2: Install the Shortcut.</p>
                <p style="margin: 0 0 10px 0; font-size: 0.8rem; color: #888; line-height: 1.4;">
                    Since you probably need hand-holding: <strong>First add the shortcut, then click on the three dots (...) to edit it.</strong> Paste the URL where indicated. Don't mess it up.
                </p>
                <a href="https://www.icloud.com/shortcuts/99a190f4001844f9ade585fc8eafd47e" class="shortcut-btn" target="_blank">Install iOS Shortcut</a>
            </div>
        </div>
    </div>

    <footer>
        &lt;/&gt; with ❤️ by Spandan.<br>
        <span onclick="openReleaseModal()" class="footer-link">Version 4.0 Prod.</span>
        <div class="labs-product">An S² Labs Product 🥼</div>
    </footer>

    <div class="modal-overlay" id="modalOverlay" onclick="closeModal(event)">
        <div class="modal">
            <h3>The Legend</h3>
            <div class="color-legend">
                <div class="legend-item">
                    <span class="dot white"></span>
                    <span><strong>The Past:</strong> Gone. Wasted. Irrecoverable. Stop looking at it.</span>
                </div>
                <div class="legend-item">
                    <span class="dot orange"></span>
                    <span><strong>The Present:</strong> You are here. Try not to screw this one up.</span>
                </div>
                <div class="legend-item">
                    <span class="dot yellow"></span>
                    <span><strong>The "Special":</strong> Dates you think matter. You'll probably forget them.</span>
                </div>
                <div class="legend-item">
                    <span class="dot gray"></span>
                    <span><strong>The Void:</strong> The future. Try to fill it with something better than the white ones.</span>
                </div>
            </div>
            <button class="close-modal" onclick="toggleModal(false)">Whatever</button>
        </div>
    </div>

    <div class="modal-overlay" id="releaseModalOverlay" onclick="closeReleaseModal(event)">
        <div class="modal">
            <h3>Version 4.0 Notes</h3>
            <ul class="release-list">
                <li><strong>🎨 29 Theme Presets:</strong> Nord, Dracula, Catppuccin, Tokyo Night, Gruvbox, One Dark, Solarized, Rosé Pine, Monokai, Aura, GitHub, Midnight, Sunset, Forest, Ocean, Monochrome, Cyberpunk, Lavender, Coffee... and both light/dark variants. You have no excuse for an ugly wallpaper.</li>
                <li><strong>🖌️ Full Custom Colors:</strong> Pick your own colors for everything. Background, today, past, future, weekends, special dates, text. Total control. Total responsibility.</li>
                <li><strong>Color Pickers:</strong> Both visual picker and hex input. For the artists and the engineers. We don't judge. (We do.)</li>
                <li><strong>Preset Override:</strong> Start with a theme, tweak individual colors. Best of both worlds.</li>
                <li><strong>Better Persistence:</strong> All your custom colors saved locally. Your aesthetic choices are preserved.</li>
            </ul>
            <p style="font-size: 0.8rem; color: #666; margin-top: 15px;">Previous features: Emoji markers, view modes, progress bar styles, signatures, weekend highlights, device detection.</p>
            <a href="https://github.com/the-rebooted-coder/The-Day-Grid/tree/main" target="_blank" class="github-btn">View Source on GitHub</a>
            <button class="close-modal" onclick="toggleReleaseModal(false)">Close</button>
        </div>
    </div>

    <script>
        const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
        
        // Theme color definitions (must match backend)
        const THEME_COLORS = {
            'dark': { BG: '#000000', ACTIVE: '#ff693c', PASSED: '#ffffff', INACTIVE: '#444446', WEEKEND: '#2c2c2e', SPECIAL: '#ffd700', TEXT: '#ffffff' },
            'light': { BG: '#f2f2f7', ACTIVE: '#ff693c', PASSED: '#3c3c43', INACTIVE: '#d1d1d6', WEEKEND: '#e5e5ea', SPECIAL: '#ffcc00', TEXT: '#000000' },
            'nord': { BG: '#2e3440', ACTIVE: '#88c0d0', PASSED: '#e5e9f0', INACTIVE: '#434c5e', WEEKEND: '#3b4252', SPECIAL: '#ebcb8b', TEXT: '#eceff4' },
            'nord_light': { BG: '#eceff4', ACTIVE: '#5e81ac', PASSED: '#4c566a', INACTIVE: '#d8dee9', WEEKEND: '#e5e9f0', SPECIAL: '#d08770', TEXT: '#2e3440' },
            'dracula': { BG: '#282a36', ACTIVE: '#ff79c6', PASSED: '#f8f8f2', INACTIVE: '#44475a', WEEKEND: '#373949', SPECIAL: '#f1fa8c', TEXT: '#f8f8f2' },
            'catppuccin_mocha': { BG: '#1e1e2e', ACTIVE: '#f5c2e7', PASSED: '#cdd6f4', INACTIVE: '#45475a', WEEKEND: '#313244', SPECIAL: '#f9e2af', TEXT: '#cdd6f4' },
            'catppuccin_latte': { BG: '#eff1f5', ACTIVE: '#ea76cb', PASSED: '#4c4f69', INACTIVE: '#ccd0da', WEEKEND: '#dce0e8', SPECIAL: '#df8e1d', TEXT: '#4c4f69' },
            'tokyo_night': { BG: '#1a1b26', ACTIVE: '#bb9af7', PASSED: '#c0caf5', INACTIVE: '#343b58', WEEKEND: '#292e42', SPECIAL: '#e0af68', TEXT: '#c0caf5' },
            'tokyo_night_light': { BG: '#d5d6db', ACTIVE: '#764abc', PASSED: '#343b58', INACTIVE: '#b8bbc6', WEEKEND: '#c7c9d2', SPECIAL: '#96582a', TEXT: '#343b58' },
            'gruvbox_dark': { BG: '#282828', ACTIVE: '#fb4934', PASSED: '#ebdbb2', INACTIVE: '#504945', WEEKEND: '#3c3836', SPECIAL: '#fabd2f', TEXT: '#ebdbb2' },
            'gruvbox_light': { BG: '#fbf1c7', ACTIVE: '#cc241d', PASSED: '#3c3836', INACTIVE: '#d5c4a1', WEEKEND: '#ebdbb2', SPECIAL: '#d79921', TEXT: '#3c3836' },
            'one_dark': { BG: '#282c34', ACTIVE: '#e06c75', PASSED: '#abb2bf', INACTIVE: '#3e4451', WEEKEND: '#323741', SPECIAL: '#e5c07b', TEXT: '#abb2bf' },
            'solarized_dark': { BG: '#002b36', ACTIVE: '#d33682', PASSED: '#839496', INACTIVE: '#073642', WEEKEND: '#00252e', SPECIAL: '#b58900', TEXT: '#839496' },
            'solarized_light': { BG: '#fdf6e3', ACTIVE: '#d33682', PASSED: '#657b83', INACTIVE: '#eee8d5', WEEKEND: '#f5efdc', SPECIAL: '#b58900', TEXT: '#657b83' },
            'rose_pine': { BG: '#191724', ACTIVE: '#ebbcba', PASSED: '#e0def4', INACTIVE: '#26233a', WEEKEND: '#1f1d2e', SPECIAL: '#f6c177', TEXT: '#e0def4' },
            'rose_pine_dawn': { BG: '#faf4ed', ACTIVE: '#b4637a', PASSED: '#575279', INACTIVE: '#f2e9de', WEEKEND: '#f7f0e7', SPECIAL: '#ea9d34', TEXT: '#575279' },
            'monokai': { BG: '#272822', ACTIVE: '#f92672', PASSED: '#f8f8f2', INACTIVE: '#3e3d32', WEEKEND: '#32322b', SPECIAL: '#e6db74', TEXT: '#f8f8f2' },
            'aura': { BG: '#15141b', ACTIVE: '#a375e9', PASSED: '#ededed', INACTIVE: '#282633', WEEKEND: '#1d1c26', SPECIAL: '#ffad60', TEXT: '#ededed' },
            'github_dark': { BG: '#0d1117', ACTIVE: '#58a6ff', PASSED: '#e6edf3', INACTIVE: '#30363d', WEEKEND: '#21262d', SPECIAL: '#d2a8ff', TEXT: '#e6edf3' },
            'github_light': { BG: '#ffffff', ACTIVE: '#0969da', PASSED: '#1f2328', INACTIVE: '#d0d7de', WEEKEND: '#eaeef2', SPECIAL: '#8250df', TEXT: '#1f2328' },
            'midnight': { BG: '#0f1423', ACTIVE: '#64c8ff', PASSED: '#c8d2e6', INACTIVE: '#232d46', WEEKEND: '#192034', SPECIAL: '#ffb464', TEXT: '#c8d2e6' },
            'sunset': { BG: '#1e1419', ACTIVE: '#ff6450', PASSED: '#ffdcc8', INACTIVE: '#3c282d', WEEKEND: '#2d1e23', SPECIAL: '#ffc832', TEXT: '#ffdcc8' },
            'forest': { BG: '#141e19', ACTIVE: '#50c878', PASSED: '#c8e6d2', INACTIVE: '#283c32', WEEKEND: '#1e2d26', SPECIAL: '#ffd764', TEXT: '#c8e6d2' },
            'ocean': { BG: '#0f1e28', ACTIVE: '#40e0d0', PASSED: '#c8e6f0', INACTIVE: '#233c4b', WEEKEND: '#192d3a', SPECIAL: '#ffc864', TEXT: '#c8e6f0' },
            'monochrome': { BG: '#121212', ACTIVE: '#ffffff', PASSED: '#b4b4b4', INACTIVE: '#323232', WEEKEND: '#232323', SPECIAL: '#dcdcdc', TEXT: '#ffffff' },
            'monochrome_light': { BG: '#fafafa', ACTIVE: '#141414', PASSED: '#505050', INACTIVE: '#d2d2d2', WEEKEND: '#e6e6e6', SPECIAL: '#3c3c3c', TEXT: '#141414' },
            'cyberpunk': { BG: '#0a0a14', ACTIVE: '#ff0080', PASSED: '#00ffff', INACTIVE: '#1e1e32', WEEKEND: '#141423', SPECIAL: '#ffff00', TEXT: '#00ffff' },
            'lavender': { BG: '#1e1928', ACTIVE: '#c896ff', PASSED: '#e6dcfa', INACTIVE: '#372d4b', WEEKEND: '#2a233a', SPECIAL: '#ffc8dc', TEXT: '#e6dcfa' },
            'coffee': { BG: '#1e1916', ACTIVE: '#c88c50', PASSED: '#e6d7c8', INACTIVE: '#3c322d', WEEKEND: '#2d2621', SPECIAL: '#ffb464', TEXT: '#e6d7c8' }
        };
        
        let selectedTheme = 'dark';
        let customColorsEnabled = false;
        
        function getMonthOptionsHtml(selected) {
            let html = '<option value="" disabled ' + (!selected ? 'selected' : '') + '>Month</option>';
            MONTHS.forEach((m, i) => {
                const val = i + 1;
                const isSel = val == selected ? 'selected' : '';
                html += `<option value="${val}" ${isSel}>${m}</option>`;
            });
            return html;
        }

        function getDayOptionsHtml(selected) {
            let html = '<option value="" disabled ' + (!selected ? 'selected' : '') + '>Day</option>';
            for (let i = 1; i <= 31; i++) {
                const isSel = i == selected ? 'selected' : '';
                html += `<option value="${i}" ${isSel}>${i}</option>`;
            }
            return html;
        }

        function getEmojiOptionsHtml(selected) {
            const emojis = ["🟡", "🍰", "❤️", "🚀", "💰", "✈️", "💀", "🍺"];
            let html = "";
            emojis.forEach(e => {
                const val = e === '🟡' ? '' : e;
                const isSel = val === selected ? 'selected' : '';
                html += `<option value="${val}" ${isSel}>${e}</option>`;
            });
            return html;
        }
        
        // --- COLOR PICKER HELPERS ---
        function syncColorHex(picker) {
            const hexInput = document.getElementById(picker.id + '_hex');
            if (hexInput) hexInput.value = picker.value.toUpperCase();
            customColorsEnabled = true;
        }
        
        function syncColorPicker(hexInput) {
            const pickerId = hexInput.id.replace('_hex', '');
            const picker = document.getElementById(pickerId);
            let val = hexInput.value.trim();
            if (!val.startsWith('#')) val = '#' + val;
            if (/^#[0-9A-Fa-f]{6}$/.test(val)) {
                picker.value = val;
                hexInput.value = val.toUpperCase();
                customColorsEnabled = true;
            }
        }
        
        function setColorPickers(colors) {
            const fields = ['c_bg', 'c_active', 'c_passed', 'c_inactive', 'c_weekend', 'c_special', 'c_text'];
            const keys = ['BG', 'ACTIVE', 'PASSED', 'INACTIVE', 'WEEKEND', 'SPECIAL', 'TEXT'];
            fields.forEach((f, i) => {
                const picker = document.getElementById(f);
                const hex = document.getElementById(f + '_hex');
                if (picker && hex && colors[keys[i]]) {
                    picker.value = colors[keys[i]];
                    hex.value = colors[keys[i]].toUpperCase();
                }
            });
        }
        
        function getCustomColors() {
            if (!customColorsEnabled) return {};
            const colors = {};
            const fields = ['c_bg', 'c_active', 'c_passed', 'c_inactive', 'c_weekend', 'c_special', 'c_text'];
            fields.forEach(f => {
                const hex = document.getElementById(f + '_hex');
                if (hex && hex.value) {
                    colors[f] = hex.value.replace('#', '');
                }
            });
            return colors;
        }
        
        function resetCustomColors() {
            const theme = document.getElementById('theme-preset').value;
            if (THEME_COLORS[theme]) {
                setColorPickers(THEME_COLORS[theme]);
            }
            customColorsEnabled = false;
        }
        
        function toggleCustomColors(trigger) {
            const section = document.getElementById('color-pickers-section');
            if (section.classList.contains('active')) {
                section.classList.remove('active');
                trigger.classList.remove('active');
            } else {
                section.classList.add('active');
                trigger.classList.add('active');
            }
        }
        
        function onThemePresetChange() {
            const theme = document.getElementById('theme-preset').value;
            selectedTheme = theme;
            if (THEME_COLORS[theme]) {
                setColorPickers(THEME_COLORS[theme]);
            }
            customColorsEnabled = false;
        }

        // --- LOCAL STORAGE LOGIC ---
        function savePreferences() {
            const prefs = {
                viewMode: document.getElementById('view-mode').value,
                barStyle: document.getElementById('bar-style').value,
                highlightWeekends: document.getElementById('weekend-toggle').checked,
                theme: document.getElementById('theme-preset').value,
                signature: document.getElementById('signature').value,
                customColors: customColorsEnabled ? getCustomColors() : null,
                dates: []
            };
            
            // Collect Dates
            const rows = document.querySelectorAll('.date-row');
            rows.forEach(row => {
                const m = row.querySelector('.month-select').value;
                const d = row.querySelector('.day-select').value;
                const e = row.querySelector('.emoji-select').value;
                if(m || d || e) {
                    prefs.dates.push({m: m, d: d, e: e});
                }
            });
            
            localStorage.setItem('grid_prefs_v4', JSON.stringify(prefs));
        }

        function loadPreferences() {
            const stored = localStorage.getItem('grid_prefs_v4') || localStorage.getItem('grid_prefs_v3');
            if (!stored) {
                addDate(); // Default empty row
                setColorPickers(THEME_COLORS['dark']);
                return;
            }

            try {
                const prefs = JSON.parse(stored);
                
                // Set Fields
                if(prefs.viewMode) document.getElementById('view-mode').value = prefs.viewMode;
                if(prefs.barStyle) document.getElementById('bar-style').value = prefs.barStyle;
                if(prefs.highlightWeekends !== undefined) document.getElementById('weekend-toggle').checked = prefs.highlightWeekends;
                if(prefs.theme) {
                    document.getElementById('theme-preset').value = prefs.theme;
                    selectedTheme = prefs.theme;
                    if (THEME_COLORS[prefs.theme]) {
                        setColorPickers(THEME_COLORS[prefs.theme]);
                    }
                }
                if(prefs.signature) document.getElementById('signature').value = prefs.signature;
                
                // Load custom colors if saved
                if (prefs.customColors) {
                    const fields = ['c_bg', 'c_active', 'c_passed', 'c_inactive', 'c_weekend', 'c_special', 'c_text'];
                    fields.forEach(f => {
                        if (prefs.customColors[f]) {
                            const picker = document.getElementById(f);
                            const hex = document.getElementById(f + '_hex');
                            if (picker && hex) {
                                picker.value = '#' + prefs.customColors[f];
                                hex.value = '#' + prefs.customColors[f].toUpperCase();
                            }
                        }
                    });
                    customColorsEnabled = true;
                }

                // Rebuild Dates
                const container = document.getElementById('date-list');
                container.innerHTML = ''; // Clear existing
                
                if (prefs.dates && prefs.dates.length > 0) {
                    prefs.dates.forEach(d => {
                        addDate(d.m, d.d, d.e);
                    });
                } else {
                    addDate();
                }

            } catch (e) {
                console.error("Failed to load prefs", e);
                addDate();
                setColorPickers(THEME_COLORS['dark']);
            }
        }

        // --- DEVICE DETECTION LOGIC ---
        function detectDeviceType() {
            // Check logical screen width to guess device family
            const width = window.screen.width;
            const frame = document.getElementById('phone-frame');
            
            let deviceType = 'dynamic-island'; // Default

            // Heuristic based on logical width
            // 393/430 = Dynamic Island (14 Pro, 15, 16)
            // 390/428/375/414 = Notch (12, 13, 14, 11, X)
            if (width === 393 || width === 430) {
                deviceType = 'dynamic-island';
            } else if (width === 390 || width === 428 || width === 375 || width === 414) {
                deviceType = 'notch';
            }

            // Apply directly
            if (deviceType === 'notch') {
                frame.classList.remove('dynamic-island');
                frame.classList.add('notch');
            } else {
                frame.classList.remove('notch');
                frame.classList.add('dynamic-island');
            }
        }

        // --- TITLE ANIMATION ---
        let isAnimating = false;

        function animateTitle() {
            if (isAnimating) return;
            isAnimating = true;

            const el = document.getElementById('animated-title');
            const ruler = document.getElementById('ruler');
            
            const seq = [
                { type: 'html', content: '<span class="dot white title-dot"></span>', time: 700 },
                { type: 'html', content: '<span class="dot orange title-dot"></span>', time: 700 },
                { type: 'html', content: '<span class="dot gray title-dot"></span>', time: 700 },
                { type: 'text', content: 'Grid.', time: 0 } 
            ];
            
            let i = 0;
            
            function step() {
                const item = seq[i];
                if (item.type === 'text') ruler.innerText = item.content;
                else ruler.innerHTML = item.content;
                
                const newWidth = ruler.offsetWidth;

                el.style.opacity = 0;
                
                setTimeout(() => {
                    el.style.width = newWidth + 'px';
                    
                    if (item.type === 'text') el.innerText = item.content;
                    else el.innerHTML = item.content;
                    
                    el.style.opacity = 1;
                    
                    i++;
                    if (i < seq.length) {
                        setTimeout(step, item.time);
                    } else {
                        isAnimating = false;
                    }
                    
                }, 200); 
            }
            step();
        }
        
        function replayAnimation() { animateTitle(); }

        window.onload = function() {
            const isApple = /iPhone|iPad|iPod|Macintosh/i.test(navigator.userAgent);
            
            // 1. Load Saved Data
            loadPreferences();
            
            // 2. Detect Device Type and set Preview
            detectDeviceType();
            
            // 3. Init Title Width & Animation
            const el = document.getElementById('animated-title');
            const ruler = document.getElementById('ruler');
            ruler.innerText = "Grid.";
            el.style.width = ruler.offsetWidth + 'px';
            
            setTimeout(animateTitle, 2000);

            if (!isApple) {
                const btn = document.getElementById('default-btn');
                btn.innerText = "Sorry, currently available only on iOS / iPadOS";
                btn.disabled = true;
                document.querySelector('.separator').style.display = 'none';
                document.querySelector('.customise-trigger').style.display = 'none';
                document.getElementById('custom-section').style.display = 'none';
                document.querySelector('footer').style.marginTop = 'auto';
            }
        };

        function toggleCustomise(trigger) {
            const section = document.getElementById('custom-section');
            if (section.style.display === 'block') {
                section.style.display = 'none';
                trigger.classList.remove('active');
            } else {
                section.style.display = 'block';
                trigger.classList.add('active');
            }
        }

        // --- LEGEND MODAL ---
        function openModal() { toggleModal(true); }
        function closeModal(e) { if(e.target === document.getElementById('modalOverlay')) toggleModal(false); }
        function toggleModal(show) {
            const overlay = document.getElementById('modalOverlay');
            const modal = overlay.querySelector('.modal');
            if (show) {
                overlay.style.display = 'flex';
                void overlay.offsetWidth;
                overlay.style.opacity = '1';
                modal.style.transform = 'scale(1)';
            } else {
                overlay.style.opacity = '0';
                modal.style.transform = 'scale(0.9)';
                setTimeout(() => { overlay.style.display = 'none'; }, 300);
            }
        }

        // --- RELEASE NOTES MODAL ---
        function openReleaseModal() { toggleReleaseModal(true); }
        function closeReleaseModal(e) { if(e.target === document.getElementById('releaseModalOverlay')) toggleReleaseModal(false); }
        function toggleReleaseModal(show) {
            const overlay = document.getElementById('releaseModalOverlay');
            const modal = overlay.querySelector('.modal');
            if (show) {
                overlay.style.display = 'flex';
                void overlay.offsetWidth;
                overlay.style.opacity = '1';
                modal.style.transform = 'scale(1)';
            } else {
                overlay.style.opacity = '0';
                modal.style.transform = 'scale(0.9)';
                setTimeout(() => { overlay.style.display = 'none'; }, 300);
            }
        }

        function addDate(selM, selD, selE) {
            const container = document.getElementById('date-list');
            const div = document.createElement('div');
            div.className = 'date-row';
            div.innerHTML = `
                <div class="date-picker-group">
                    <select class="month-select">${getMonthOptionsHtml(selM)}</select>
                    <select class="day-select">${getDayOptionsHtml(selD)}</select>
                </div>
                <select class="emoji-select">${getEmojiOptionsHtml(selE)}</select>
                <button class="btn-icon btn-remove" onclick="removeDate(this)">×</button>
            `;
            container.appendChild(div);
        }

        function removeDate(btn) {
            const container = document.getElementById('date-list');
            if (container.children.length > 1) btn.parentElement.remove();
            else {
                const selects = btn.parentElement.querySelectorAll('select');
                selects.forEach(s => s.selectedIndex = 0);
            }
        }

        function generateDefault() {
            const baseUrl = window.location.origin + "/api/image";
            const fullUrl = baseUrl + "?theme=dark";
            const btn = document.getElementById('default-btn');
            
            navigator.clipboard.writeText(fullUrl).then(() => {
                const originalText = btn.innerText;
                btn.innerText = "Link Copied";
                btn.classList.add("success");
                btn.disabled = true;

                document.getElementById('result').style.display = "block";
                document.getElementById('default-success').style.display = "block";
                document.getElementById('mock-msg').style.display = "none";
                document.getElementById('custom-url-display').style.display = "none";
                document.getElementById('custom-section').style.display = "none";
                
                // Show Mockup even for default
                document.getElementById('mockup-img').src = fullUrl;
                
                document.getElementById('result').scrollIntoView({ behavior: 'smooth' });

                setTimeout(() => { 
                    btn.innerText = originalText; 
                    btn.classList.remove("success");
                    btn.disabled = false;
                }, 2000);
            }).catch(err => {
                generateCustom();
            });
        }

        function generateCustom() {
            // 1. Save State
            savePreferences();

            const rows = document.querySelectorAll('.date-row');
            let dateEntries = [];
            
            rows.forEach(row => {
                const month = row.querySelector('.month-select').value;
                const day = row.querySelector('.day-select').value;
                const emoji = row.querySelector('.emoji-select').value;
                
                if (month && day) {
                    const mStr = month.toString().padStart(2, '0');
                    const dStr = day.toString().padStart(2, '0');
                    
                    let entry = `${mStr}-${dStr}`;
                    if (emoji) {
                        entry += `|${emoji}`;
                    }
                    dateEntries.push(entry);
                }
            });

            const sig = document.getElementById('signature').value.trim();
            const mode = document.getElementById('view-mode').value;
            const barStyle = document.getElementById('bar-style').value;
            const highlightWeekends = document.getElementById('weekend-toggle').checked;
            const theme = document.getElementById('theme-preset').value;
            
            const val = dateEntries.join(',');
            
            const baseUrl = window.location.origin + "/api/image";
            const params = new URLSearchParams();
            
            if (val) params.append('dates', val);
            params.append('theme', theme);
            if (sig) params.append('signature', sig);
            if (mode !== 'year') params.append('mode', mode);
            if (barStyle !== 'segmented') params.append('bar_style', barStyle);
            if (highlightWeekends) params.append('highlight_weekends', 'true');
            
            // Add custom colors if enabled
            if (customColorsEnabled) {
                const customColors = getCustomColors();
                Object.keys(customColors).forEach(key => {
                    params.append(key, customColors[key]);
                });
            }
            
            const fullUrl = baseUrl + "?" + params.toString();
            const isDefault = dateEntries.length === 0 && theme === 'dark' && sig === '' && mode === 'year' && barStyle === 'segmented' && !highlightWeekends && !customColorsEnabled;

            // Set Mockup Image
            document.getElementById('mockup-img').src = fullUrl;

            if (isDefault) {
                navigator.clipboard.writeText(fullUrl).then(() => {
                    document.getElementById('result').style.display = "block";
                    document.getElementById('default-success').style.display = "block";
                    document.getElementById('mock-msg').style.display = "block";
                    document.getElementById('custom-url-display').style.display = "none";
                    document.getElementById('result').scrollIntoView({ behavior: 'smooth' });
                });
            } else {
                document.getElementById('urlBox').innerText = fullUrl;
                document.getElementById('result').style.display = "block";
                document.getElementById('default-success').style.display = "none";
                document.getElementById('mock-msg').style.display = "none";
                document.getElementById('custom-url-display').style.display = "block";
                document.getElementById('result').scrollIntoView({ behavior: 'smooth' });
            }
        }

        function copyToClipboard() {
            const text = document.getElementById('urlBox').innerText;
            navigator.clipboard.writeText(text).then(() => {
                const btn = document.querySelector('.copy-btn');
                const originalText = btn.innerText;
                btn.innerText = "Copied!";
                btn.style.background = "#ff693c";
                setTimeout(() => { btn.innerText = originalText; btn.style.background = "#333"; }, 2000);
            });
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return HTML_DASHBOARD

# --- NEW: SERVE FONTS TO FRONTEND ---
@app.route('/fonts/<path:filename>')
def serve_fonts(filename):
    return send_from_directory(FONT_DIR, filename)

@app.route('/api/image')
def generate_grid():
    # 1. Get Parameters
    dates_param = request.args.get('dates', '')
    theme_param = request.args.get('theme', 'dark')
    signature_param = request.args.get('signature', '')
    mode_param = request.args.get('mode', 'year')
    bar_style_param = request.args.get('bar_style', 'segmented')
    highlight_weekends_param = request.args.get('highlight_weekends', 'false') == 'true'

    # Custom color parameters (hex values without #)
    custom_bg = request.args.get('c_bg', '')
    custom_active = request.args.get('c_active', '')
    custom_passed = request.args.get('c_passed', '')
    custom_inactive = request.args.get('c_inactive', '')
    custom_weekend = request.args.get('c_weekend', '')
    custom_special = request.args.get('c_special', '')
    custom_text = request.args.get('c_text', '')

    # 2. Select Theme Colors (start with preset, then override with custom)
    palette = THEMES.get(theme_param, THEMES['dark']).copy()
    
    # Override with custom colors if provided
    if custom_bg:
        rgb = hex_to_rgb(custom_bg)
        if rgb: palette['BG'] = rgb
    if custom_active:
        rgb = hex_to_rgb(custom_active)
        if rgb: palette['ACTIVE'] = rgb
    if custom_passed:
        rgb = hex_to_rgb(custom_passed)
        if rgb: palette['PASSED'] = rgb
    if custom_inactive:
        rgb = hex_to_rgb(custom_inactive)
        if rgb: palette['INACTIVE'] = rgb
    if custom_weekend:
        rgb = hex_to_rgb(custom_weekend)
        if rgb: palette['WEEKEND'] = rgb
    if custom_special:
        rgb = hex_to_rgb(custom_special)
        if rgb: palette['SPECIAL'] = rgb
    if custom_text:
        rgb = hex_to_rgb(custom_text)
        if rgb: palette['TEXT'] = rgb
    
    # 3. Setup Time (IST)
    ist_offset = datetime.timedelta(hours=5, minutes=30)
    now = datetime.datetime.now(datetime.timezone.utc) + ist_offset
    current_year = now.year

    # 4. Parse Special Dates & Emojis early
    special_dates = {}
    if dates_param:
        items = dates_param.split(',')
        for item in items:
            if '|' in item:
                d_str, emoji = item.split('|', 1)
            else:
                d_str, emoji = item, None
            try:
                parts = d_str.strip().split('-')
                if len(parts) == 2:
                    m, d = int(parts[0]), int(parts[1])
                    try:
                        date_obj = datetime.date(current_year, m, d)
                        special_dates[date_obj] = emoji
                    except ValueError: pass
            except ValueError: pass

    # 5. Determine Grid Dimensions & Range (Shared)
    img = Image.new('RGB', (IMAGE_WIDTH, IMAGE_HEIGHT), color=palette['BG'])
    draw = ImageDraw.Draw(img)
    
    # Fonts
    try:
        font_small = ImageFont.truetype(FONT_PATH, 40)
    except:
        font_small = ImageFont.load_default()

    try:
        font_signature = ImageFont.truetype(FONT_SIGNATURE_PATH, 55)
    except:
        font_signature = font_small

    # Calculate global days left (common for all modes)
    start_date_global = datetime.date(current_year, 1, 1)
    end_date_global = datetime.date(current_year, 12, 31)
    total_days_global = (end_date_global - start_date_global).days + 1
    days_passed_global = (now.date() - start_date_global).days + 1
    if days_passed_global < 0: days_passed_global = 0
    if days_passed_global > total_days_global: days_passed_global = total_days_global
    days_left = total_days_global - days_passed_global

    # --- MODE SPECIFIC LOGIC ---
    if mode_param == 'segregated_months':
        # --- NEW YEAR CALENDAR MODE (12 Month Grid) ---
        
        # Grid Configuration for 12 months
        COLS = 3
        ROWS = 4
        
        # Visual config for mini-grids
        MONTH_DOT_RADIUS = 12
        MONTH_DOT_PADDING = 10
        MINI_GRID_COLS = 7 # 7 days wide
        
        # Calculate width of one month block
        # Width = (12*2 * 7) + (10 * 6) = 168 + 60 = 228 px
        BLOCK_WIDTH = (MONTH_DOT_RADIUS * 2 * MINI_GRID_COLS) + (MONTH_DOT_PADDING * (MINI_GRID_COLS - 1))
        
        # Calculate margins
        # Total content width = 3 * BLOCK_WIDTH + 2 * GAP
        BLOCK_GAP_X = 150
        TOTAL_CONTENT_WIDTH = (COLS * BLOCK_WIDTH) + ((COLS - 1) * BLOCK_GAP_X)
        START_X_GLOBAL = (IMAGE_WIDTH - TOTAL_CONTENT_WIDTH) // 2
        
        # Vertical Tuning (User Request)
        # Previous START_Y_GLOBAL was 350 (too high)
        START_Y_GLOBAL = 750 # Lowered to clear the clock area
        
        # Previous row step was 400 (too gapped)
        ROW_HEIGHT_STEP = 340 # Tightened vertical spacing
        
        month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        
        current_iter_date = datetime.date(current_year, 1, 1)
        
        for m in range(1, 13): # 1 to 12
            # Find grid position (0-2 col, 0-3 row)
            idx = m - 1
            row_idx = idx // COLS
            col_idx = idx % COLS
            
            month_start_x = START_X_GLOBAL + col_idx * (BLOCK_WIDTH + BLOCK_GAP_X)
            month_start_y = START_Y_GLOBAL + row_idx * (ROW_HEIGHT_STEP) 
            
            # Draw Month Name
            draw.text((month_start_x, month_start_y - 60), month_names[idx], font=font_small, fill=palette['INACTIVE'])
            
            # Draw Days for this month
            days_in_month = calendar.monthrange(current_year, m)[1]
            
            for d in range(1, days_in_month + 1):
                current_day_date = datetime.date(current_year, m, d)
                
                # Determine Color
                draw_color = palette['INACTIVE']
                if highlight_weekends_param and current_day_date.weekday() >= 5:
                    draw_color = palette['WEEKEND']
                
                draw_emoji_img = None
                
                if current_day_date in special_dates:
                    emoji_char = special_dates[current_day_date]
                    if emoji_char:
                        draw_emoji_img = get_emoji_image(emoji_char)
                        if not draw_emoji_img: draw_color = palette['SPECIAL']
                    else:
                        draw_color = palette['SPECIAL']
                elif current_day_date == now.date():
                    draw_color = palette['ACTIVE']
                elif current_day_date < now.date():
                    draw_color = palette['PASSED']

                # Calc dot position inside block (Row-major, 7 cols wide)
                d_idx = d - 1
                dot_row = d_idx // MINI_GRID_COLS
                dot_col = d_idx % MINI_GRID_COLS
                
                x = month_start_x + dot_col * (MONTH_DOT_RADIUS * 2 + MONTH_DOT_PADDING)
                y = month_start_y + dot_row * (MONTH_DOT_RADIUS * 2 + MONTH_DOT_PADDING)
                
                if draw_emoji_img:
                    target_size = (MONTH_DOT_RADIUS * 2, MONTH_DOT_RADIUS * 2)
                    emoji_resized = draw_emoji_img.resize(target_size, Image.Resampling.LANCZOS)
                    img.paste(emoji_resized, (int(x), int(y)), emoji_resized)
                else:
                    draw.ellipse((x, y, x + MONTH_DOT_RADIUS * 2, y + MONTH_DOT_RADIUS * 2), fill=draw_color)
        
        # Determine text Y for footer elements relative to the last row
        grid_bottom_y = START_Y_GLOBAL + (3 * ROW_HEIGHT_STEP) + 220

    else:
        # --- ORIGINAL MODES (Year, Quarter, Month, Fortnight) ---
        grid_cols = GRID_COLS
        grid_rows = GRID_ROWS
        dot_radius = DOT_RADIUS
        dot_spacing = DOT_PADDING
        
        if mode_param == 'month':
            start_date = datetime.date(current_year, now.month, 1)
            last_day = calendar.monthrange(current_year, now.month)[1]
            end_date = datetime.date(current_year, now.month, last_day)
            grid_cols, grid_rows = 7, 5
            dot_radius, dot_spacing = 35, 45
            days_left_mode = (end_date - now.date()).days
            if days_left_mode < 0: days_left_mode = 0
            range_text = now.strftime("%b")
            
        elif mode_param == 'quarter':
            q = (now.month - 1) // 3 + 1
            start_month = (q - 1) * 3 + 1
            end_month = start_month + 2
            start_date = datetime.date(current_year, start_month, 1)
            last_day_q = calendar.monthrange(current_year, end_month)[1]
            end_date = datetime.date(current_year, end_month, last_day_q)
            grid_cols, grid_rows = 10, 10
            dot_radius, dot_spacing = 25, 25
            days_left_mode = (end_date - now.date()).days
            if days_left_mode < 0: days_left_mode = 0
            range_text = f"Q{q}"

        elif mode_param == 'fortnight':
            start_date = now.date() - datetime.timedelta(days=now.weekday())
            end_date = start_date + datetime.timedelta(days=13)
            grid_cols, grid_rows = 7, 2
            dot_radius, dot_spacing = 45, 50
            days_left_mode = (end_date - now.date()).days
            if days_left_mode < 0: days_left_mode = 0
            range_text = "period"

        else: # Year (Default Single Grid)
            start_date = datetime.date(current_year, 1, 1)
            end_date = datetime.date(current_year, 12, 31)
            days_left_mode = days_left
            range_text = "year"
        
        # Common Draw Loop for these modes
        DOT_SPACING = dot_spacing
        total_grid_w = (grid_cols * (dot_radius * 2)) + ((grid_cols - 1) * DOT_SPACING)
        total_grid_h = (grid_rows * (dot_radius * 2)) + ((grid_rows - 1) * DOT_SPACING)
        
        start_x = (IMAGE_WIDTH - total_grid_w) // 2
        
        if mode_param == 'year':
            start_y = (IMAGE_HEIGHT // 2) - (total_grid_h // 2) + 150 
        else:
            start_y = (IMAGE_HEIGHT // 2) - (total_grid_h // 2)
        
        if start_y < 200: start_y = 200

        current_iter_date = start_date
        
        for row in range(grid_rows):
            for col in range(grid_cols):
                if current_iter_date > end_date: break
                
                # Color Logic
                draw_color = palette['INACTIVE']
                if highlight_weekends_param and current_iter_date.weekday() >= 5:
                    draw_color = palette['WEEKEND']
                
                draw_emoji_img = None
                if current_iter_date in special_dates:
                    emoji_char = special_dates[current_iter_date]
                    if emoji_char:
                        draw_emoji_img = get_emoji_image(emoji_char)
                        if not draw_emoji_img: draw_color = palette['SPECIAL']
                    else:
                        draw_color = palette['SPECIAL']
                elif current_iter_date == now.date():
                    draw_color = palette['ACTIVE']
                elif current_iter_date < now.date():
                    draw_color = palette['PASSED']

                x = int(start_x + col * (dot_radius * 2 + DOT_SPACING))
                y = int(start_y + row * (dot_radius * 2 + DOT_SPACING))

                if draw_emoji_img:
                    target_size = (dot_radius * 2, dot_radius * 2)
                    emoji_resized = draw_emoji_img.resize(target_size, Image.Resampling.LANCZOS)
                    img.paste(emoji_resized, (x, y), emoji_resized)
                else:
                    draw.ellipse((x, y, x + dot_radius * 2, y + dot_radius * 2), fill=draw_color)
                
                current_iter_date += datetime.timedelta(days=1)
        
        grid_bottom_y = start_y + total_grid_h

    # --- Draw Bottom Info (Common) ---
    # Recalculate range text for specific modes if needed, but 'year' is default fallback
    range_text_final = "year"
    if mode_param == 'month': range_text_final = now.strftime("%b")
    elif mode_param == 'quarter': range_text_final = f"Q{(now.month-1)//3 + 1}"
    elif mode_param == 'fortnight': range_text_final = "period"
    
    # Use global stats for Year modes
    if mode_param in ['year', 'segregated_months']:
        bottom_text = f"{days_left}d left in year"
        progress_ratio = days_passed_global / total_days_global if total_days_global > 0 else 0
    else:
        # Use local stats calculated in the else block above? 
        # Actually easier to re-calc local range here if needed or just use passed vars
        # For simplicity, let's just re-calc local days for progress bar
        if mode_param == 'month':
            s = datetime.date(current_year, now.month, 1)
            e = datetime.date(current_year, now.month, calendar.monthrange(current_year, now.month)[1])
        elif mode_param == 'quarter':
            q = (now.month - 1) // 3 + 1
            s = datetime.date(current_year, (q-1)*3+1, 1)
            e = datetime.date(current_year, (q-1)*3+3, calendar.monthrange(current_year, (q-1)*3+3)[1])
        elif mode_param == 'fortnight':
            s = now.date() - datetime.timedelta(days=now.weekday())
            e = s + datetime.timedelta(days=13)
        
        if mode_param not in ['year', 'segregated_months']:
            t = (e - s).days + 1
            p = (now.date() - s).days + 1
            if p < 0: p = 0
            if p > t: p = t
            bottom_text = f"{t-p}d left in {range_text_final}"
            progress_ratio = p / t if t > 0 else 0

    bbox_text = draw.textbbox((0, 0), bottom_text, font=font_small)
    text_width = bbox_text[2] - bbox_text[0]
    text_x = (IMAGE_WIDTH - text_width) / 2
    text_y = grid_bottom_y + 80
    draw.text((text_x, text_y), bottom_text, font=font_small, fill=palette['ACTIVE'])

    # --- Draw Progress Bar ---
    BAR_TOTAL_WIDTH = 600
    bar_start_x = (IMAGE_WIDTH - BAR_TOTAL_WIDTH) / 2
    bar_start_y = text_y + 60 

    if bar_style_param == 'solid':
        BAR_HEIGHT = 20
        draw.rounded_rectangle((bar_start_x, bar_start_y, bar_start_x + BAR_TOTAL_WIDTH, bar_start_y + BAR_HEIGHT), radius=10, fill=palette['INACTIVE'])
        fill_width = int(BAR_TOTAL_WIDTH * progress_ratio)
        if fill_width > 0:
            draw.rounded_rectangle((bar_start_x, bar_start_y, bar_start_x + fill_width, bar_start_y + BAR_HEIGHT), radius=10, fill=palette['ACTIVE'])
    elif bar_style_param == 'minimal':
        BAR_HEIGHT = 6
        draw.rounded_rectangle((bar_start_x, bar_start_y, bar_start_x + BAR_TOTAL_WIDTH, bar_start_y + BAR_HEIGHT), radius=3, fill=palette['INACTIVE'])
        fill_width = int(BAR_TOTAL_WIDTH * progress_ratio)
        if fill_width > 0:
            draw.rounded_rectangle((bar_start_x, bar_start_y, bar_start_x + fill_width, bar_start_y + BAR_HEIGHT), radius=3, fill=palette['ACTIVE'])
    else:
        BAR_HEIGHT = 20
        BAR_BLOCKS = 10
        BLOCK_GAP = 12
        single_block_width = (BAR_TOTAL_WIDTH - ((BAR_BLOCKS - 1) * BLOCK_GAP)) / BAR_BLOCKS
        filled_blocks = int(progress_ratio * BAR_BLOCKS)
        # Ensure at least one block is filled if any time passed
        if progress_ratio > 0 and filled_blocks == 0: filled_blocks = 1
        
        for i in range(BAR_BLOCKS):
            b_x1 = bar_start_x + i * (single_block_width + BLOCK_GAP)
            b_y1 = bar_start_y
            b_x2 = b_x1 + single_block_width
            b_y2 = bar_start_y + BAR_HEIGHT
            color = palette['ACTIVE'] if i < filled_blocks else palette['INACTIVE']
            draw.rounded_rectangle((b_x1, b_y1, b_x2, b_y2), radius=8, fill=color)

    # --- Draw Signature ---
    if signature_param:
        bbox_sig = draw.textbbox((0, 0), signature_param, font=font_signature)
        sig_width = bbox_sig[2] - bbox_sig[0]
        sig_x = (IMAGE_WIDTH - sig_width) / 2
        
        # Calculate specific signature gap
        sig_gap = 120
        if mode_param == 'segregated_months':
            sig_gap = 200 # Push it lower specifically for this mode
            
        sig_y = bar_start_y + BAR_HEIGHT + sig_gap
        draw.text((sig_x, sig_y), signature_param, font=font_signature, fill=palette['TEXT'])

    img_io = io.BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)
    return send_file(img_io, mimetype='image/png')