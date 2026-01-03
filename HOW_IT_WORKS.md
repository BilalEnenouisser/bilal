# How the Bot Detects and Farms Resources

## 🎯 Simple Answer

**The bot AUTOMATICALLY detects ALL resources from a screenshot - you DON'T need to click anything!**

---

## 📸 How It Works (Step by Step)

### 1. **During Calibration (One Time Setup)**
   - You click ONCE on a resource (e.g., "ble")
   - The bot saves a **template image** (small picture of that resource)
   - This template is like a "reference photo" - the bot uses it to find similar resources

### 2. **During Farming (Automatic)**
   - The bot takes a **FULL SCREENSHOT** of your game screen
   - It scans the ENTIRE screenshot looking for resources
   - When it finds a resource that matches your template, it automatically:
     - Detects its location
     - Clicks on it
     - Waits for collection
     - Moves to the next resource
   - **You don't need to do anything!**

---

## 🔍 Visual Explanation

```
┌─────────────────────────────────────┐
│  Dofus Game Screen (Full Screenshot) │
│                                     │
│  [Resource]  [Resource]  [Empty]   │
│                                     │
│  [Empty]     [Resource]  [Resource] │
│                                     │
│  [Resource]  [Empty]     [Empty]   │
│                                     │
└─────────────────────────────────────┘
         ↓
    Bot takes screenshot
         ↓
┌─────────────────────────────────────┐
│  Bot scans ENTIRE image             │
│  Using template matching            │
│                                     │
│  ✓ Found resource at (100, 200)    │
│  ✓ Found resource at (300, 150)    │
│  ✓ Found resource at (500, 400)    │
│  ✓ Found resource at (700, 300)    │
│                                     │
└─────────────────────────────────────┘
         ↓
    Bot clicks each resource automatically
         ↓
┌─────────────────────────────────────┐
│  ✓ Collected resource 1             │
│  ✓ Collected resource 2             │
│  ✓ Collected resource 3             │
│  ✓ Collected resource 4             │
│                                     │
│  All done! No resources left.        │
└─────────────────────────────────────┘
```

---

## 🎮 What You Need to Do

### **During Calibration (One Time):**
1. Click ONCE on a resource (e.g., "ble")
   - This creates a template image
   - The bot learns: "This is what 'ble' looks like"

### **During Farming (Automatic):**
1. **NOTHING!** Just let the bot run
   - The bot takes screenshots automatically
   - The bot finds ALL resources automatically
   - The bot clicks on them automatically
   - The bot collects them automatically

---

## 💡 Key Points

### ✅ **What the Bot Does Automatically:**
- Takes full screenshots of the game
- Scans the entire screen for resources
- Detects ALL visible resources at once
- Clicks on each resource automatically
- Collects resources in order
- Repeats until no resources are found

### ❌ **What You DON'T Need to Do:**
- ❌ Click on every resource manually
- ❌ Click on every square
- ❌ Tell the bot where resources are
- ❌ Mark resource locations
- ❌ Do anything during farming (just watch!)

---

## 🔬 Technical Details (How Detection Works)

### Template Matching Process:

1. **Template Image** (from calibration):
   ```
   [Small 60x60 pixel image of "ble" resource]
   ```

2. **Screenshot** (during farming):
   ```
   [Full game screen - 1920x1080 pixels]
   ```

3. **Search Process**:
   - Bot slides the template image across the screenshot
   - At each position, it calculates a "match score" (0-100%)
   - If match score > 70% (threshold), it's considered a resource
   - Bot records the location of all matches

4. **Result**:
   ```
   Found resources:
   - Resource "ble" at position (100, 200) - 85% match
   - Resource "ble" at position (300, 150) - 92% match
   - Resource "ble" at position (500, 400) - 78% match
   ```

5. **Collection**:
   - Bot clicks each detected resource automatically
   - Waits for collection animation
   - Moves to next resource

---

## 📊 Example Workflow

### **Setup (One Time):**
```
You: Click on one "ble" resource
Bot: Saves template → templates/ble.png
```

### **Farming (Automatic):**
```
Bot: Takes screenshot
Bot: Scans entire screen
Bot: Finds 5 "ble" resources
Bot: Clicks resource #1 → Collected!
Bot: Clicks resource #2 → Collected!
Bot: Clicks resource #3 → Collected!
Bot: Clicks resource #4 → Collected!
Bot: Clicks resource #5 → Collected!
Bot: Takes new screenshot (resources respawned?)
Bot: Finds 2 more resources
Bot: Clicks resource #6 → Collected!
Bot: Clicks resource #7 → Collected!
Bot: No more resources found → Waiting...
```

---

## 🎯 Summary

**You click ONCE during setup (calibration) to teach the bot what a resource looks like.**

**The bot then AUTOMATICALLY:**
- Takes screenshots
- Finds ALL resources on screen
- Clicks on them
- Collects them
- Repeats until done

**You just watch and let it work!** 🚀

---

## ❓ Common Questions

**Q: Do I need to click on every resource?**
A: NO! The bot finds them automatically.

**Q: Do I need to mark resource locations?**
A: NO! The bot detects them from screenshots.

**Q: What if resources are in different positions?**
A: The bot takes a new screenshot each time, so it always finds current positions.

**Q: What if I move to a different map?**
A: The bot will detect resources on the new map automatically (same process).

**Q: How many resources can it find at once?**
A: ALL visible resources on the screen! No limit.

---

**The bot is fully automatic - you just start it and let it work!** ✨

