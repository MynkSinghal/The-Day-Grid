# 📱 How to Setup The Grid - Automatic Daily Wallpaper

This guide will walk you through setting up **The Grid** so your iPhone wallpaper automatically updates every day at **12:00 AM IST** with a fresh visualization of your year's progress.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Step 1: Generate Your Custom URL](#step-1-generate-your-custom-url)
3. [Step 2: Install the iOS Shortcut](#step-2-install-the-ios-shortcut)
4. [Step 3: Configure the Shortcut](#step-3-configure-the-shortcut)
5. [Step 4: Setup Daily Automation](#step-4-setup-daily-automation)
6. [Step 5: Test Your Setup](#step-5-test-your-setup)
7. [Troubleshooting](#troubleshooting)
8. [Customization Options](#customization-options)

---

## Prerequisites

Before you begin, make sure you have:

- ✅ **iPhone or iPad** running iOS 15 or later
- ✅ **Shortcuts app** installed (comes pre-installed on iOS)
- ✅ **Internet connection** (the wallpaper is generated on our server)

---

## Step 1: Generate Your Custom URL

### Option A: Quick Default Setup

1. Open **Safari** on your iPhone
2. Go to: **[https://the-day-grid.vercel.app](https://the-day-grid.vercel.app)**
3. Tap **"Get The Grid"** button
4. The URL is automatically copied to your clipboard ✓

### Option B: Customized Setup (Recommended)

1. Open **Safari** on your iPhone
2. Go to: **[https://the-day-grid.vercel.app](https://the-day-grid.vercel.app)**
3. Tap **"Customise"** to expand options
4. Configure your preferences:

   | Setting | Options | Description |
   |---------|---------|-------------|
   | **View Mode** | Year, Segregated Months, Quarter, Month, Fortnight | How much time to visualize |
   | **Highlight Weekends** | On/Off | Dim weekend days for work-life balance awareness |
   | **Progress Bar Style** | Segmented, Solid, Minimal | Visual style of the progress bar |
   | **Dates of Importance** | Any date | Mark birthdays, deadlines, events with emojis |
   | **Theme Preset** | 29 themes available | Nord, Dracula, Catppuccin, Tokyo Night, etc. |
   | **Custom Colors** | Pick your own | Full control over every color |
   | **Signature** | Your name | Personal touch on your wallpaper |

5. Tap **"Generate Custom Link"**
6. Tap **"Copy"** to copy the URL

### 🎨 Available Theme Presets

**Dark Themes:**
- Dark (Original), Nord, Dracula, Catppuccin Mocha, Tokyo Night
- Gruvbox Dark, One Dark, Solarized Dark, Rosé Pine, Monokai
- Aura, GitHub Dark, Midnight, Sunset, Forest, Ocean
- Monochrome, Cyberpunk, Lavender, Coffee

**Light Themes:**
- Light (Original), Nord Light, Catppuccin Latte, Tokyo Night Light
- Gruvbox Light, Solarized Light, Rosé Pine Dawn, GitHub Light
- Monochrome Light

---

## Step 2: Install the iOS Shortcut

1. On your iPhone, tap this link:
   
   **👉 [Install The Grid Shortcut](https://www.icloud.com/shortcuts/99a190f4001844f9ade585fc8eafd47e)**

2. Safari will open the Shortcuts app
3. Tap **"Add Shortcut"** when prompted
4. The shortcut is now installed in your Shortcuts app

---

## Step 3: Configure the Shortcut

Now you need to paste your custom URL into the shortcut:

1. Open the **Shortcuts** app on your iPhone
2. Find **"The Grid"** shortcut you just installed
3. Tap the **three dots (...)** in the top-right corner of the shortcut card
4. Scroll down to find the **Text** block that says something like:
   ```
   https://the-day-grid.vercel.app/api/image?theme=dark
   ```
5. **Delete** the existing URL
6. **Paste** your custom URL (the one you copied in Step 1)
7. Tap **"Done"** in the top-right corner

### Example Custom URLs

**Minimal Dark:**
```
https://the-day-grid.vercel.app/api/image?theme=dark
```

**Nord Theme with Birthday Marked:**
```
https://the-day-grid.vercel.app/api/image?theme=nord&dates=03-15|🎂&signature=John
```

**Custom Colors (Cyberpunk style):**
```
https://the-day-grid.vercel.app/api/image?theme=cyberpunk&highlight_weekends=true&bar_style=minimal
```

**Segregated Months with Multiple Dates:**
```
https://the-day-grid.vercel.app/api/image?theme=catppuccin_mocha&mode=segregated_months&dates=01-01|🎉,12-25|🎄,07-04|🎆
```

---

## Step 4: Setup Daily Automation

This is the key step that makes your wallpaper update automatically every day at midnight IST.

### Create the Automation

1. Open the **Shortcuts** app
2. Tap the **Automation** tab at the bottom
3. Tap the **+** button (or "New Automation" if this is your first)
4. Select **"Time of Day"**

### Configure the Time

5. Set the time to **12:00 AM** (midnight)
   
   > **Note for IST:** If you're in India, set it to 12:00 AM. The wallpaper will update at midnight your local time.

6. Select **"Daily"** for repetition
7. **Important:** Make sure **"Run Immediately"** is selected (not "Ask Before Running")
   - On newer iOS versions, this might be shown as "Run After Confirmation" - toggle it OFF
8. Tap **"Next"**

### Link to The Grid Shortcut

9. Search for or select **"The Grid"** shortcut
10. Tap **"Done"**

### Verify Settings

Your automation should now show:
- **When:** Every day at 12:00 AM
- **Do:** Run "The Grid"
- **Ask Before Running:** OFF / Run Immediately

---

## Step 5: Test Your Setup

Before waiting until midnight, let's test that everything works:

### Manual Test

1. Open the **Shortcuts** app
2. Find **"The Grid"** shortcut
3. Tap it to run
4. Wait a few seconds (the image is being generated on our server)
5. Your lock screen wallpaper should update!

### Verify the Result

1. Lock your iPhone
2. Wake it up (don't unlock, just view the lock screen)
3. You should see The Grid with:
   - Past days marked (white/light)
   - Today marked (orange/accent color)
   - Future days marked (gray/inactive)
   - Your progress bar at the bottom
   - Your signature (if you added one)

---

## Troubleshooting

### Wallpaper Not Updating?

**Problem:** The automation runs but wallpaper doesn't change.

**Solutions:**
1. Check that the shortcut URL is correct (test manually first)
2. Ensure your iPhone has internet connectivity
3. Go to Settings → Shortcuts → Advanced → Turn ON "Allow Running Scripts"
4. Make sure "Allow Sharing Large Amounts of Data" is ON

### Automation Not Running?

**Problem:** The scheduled automation doesn't seem to trigger.

**Solutions:**
1. Go to your Automation and ensure "Ask Before Running" is OFF
2. On newer iOS: Ensure "Run After Confirmation" is toggled OFF
3. Make sure your iPhone is not in Low Power Mode overnight
4. Disable Focus modes that might block automations

### Image Not Loading?

**Problem:** Shortcut runs but shows error.

**Solutions:**
1. Copy the URL and paste it directly into Safari to test
2. Ensure the URL starts with `https://the-day-grid.vercel.app/api/image?`
3. Check for any typos in the URL
4. Regenerate a new URL from the website

### Wrong Colors/Theme?

**Problem:** The wallpaper doesn't match your selected theme.

**Solutions:**
1. Re-generate the URL from the website with your correct settings
2. Make sure you copied the FULL URL (they can be long with custom colors)
3. URL parameters are case-sensitive: use `theme=dark` not `theme=Dark`

---

## Customization Options

### URL Parameters Reference

You can manually construct URLs using these parameters:

| Parameter | Values | Example |
|-----------|--------|---------|
| `theme` | dark, light, nord, dracula, catppuccin_mocha, tokyo_night, etc. | `theme=nord` |
| `mode` | year, segregated_months, quarter, month, fortnight | `mode=quarter` |
| `bar_style` | segmented, solid, minimal | `bar_style=minimal` |
| `highlight_weekends` | true, false | `highlight_weekends=true` |
| `signature` | Any text (max 20 chars) | `signature=John` |
| `dates` | MM-DD or MM-DD\|emoji, comma separated | `dates=03-15\|🎂,12-25\|🎄` |

### Custom Color Parameters

Override any theme color with these hex parameters:

| Parameter | What it colors |
|-----------|---------------|
| `c_bg` | Background |
| `c_active` | Today's dot |
| `c_passed` | Past days |
| `c_inactive` | Future days |
| `c_weekend` | Weekend days (when highlighted) |
| `c_special` | Special marked dates |
| `c_text` | Text and signature |

**Example with custom colors:**
```
https://the-day-grid.vercel.app/api/image?theme=dark&c_bg=1a1a2e&c_active=e94560&c_passed=eaeaea
```

---

## 🎯 Pro Tips

### 1. Multiple Automations
Create different automations for home screen vs lock screen, or morning vs evening themes.

### 2. Mark Important Dates
Add all your important dates (birthdays, anniversaries, deadlines) - they'll show as gold dots or with emojis.

### 3. Seasonal Themes
Bookmark different URLs for different moods:
- `theme=sunset` for warm vibes
- `theme=ocean` for calm vibes
- `theme=cyberpunk` for motivation

### 4. Battery Consideration
The automation runs briefly once per day and uses minimal battery. The image is generated on our server, not your device.

### 5. Backup Your URL
Save your custom URL somewhere safe (Notes app, email to yourself) in case you need to reconfigure.

---

## 📱 Recommended Settings Summary

For the best experience at **12:00 AM IST automatic update:**

| Setting | Recommended Value |
|---------|------------------|
| **Automation Time** | 12:00 AM |
| **Frequency** | Daily |
| **Run Immediately** | ✅ ON |
| **Ask Before Running** | ❌ OFF |
| **Shortcuts → Advanced → Allow Running Scripts** | ✅ ON |

---

## 🆘 Still Need Help?

- **GitHub Issues:** [Report a bug](https://github.com/the-rebooted-coder/The-Day-Grid/issues)
- **Website:** [the-day-grid.vercel.app](https://the-day-grid.vercel.app)

---

*Happy gridding! May your days be well-visualized.* 🟠

