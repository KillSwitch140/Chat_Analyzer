import pandas as pd
import matplotlib.pyplot as plt
import squarify
from collections import Counter
import re
import matplotlib.cm as cm

# -----------------------------
# Dark theme style
# -----------------------------
plt.style.use("dark_background")  # dark background for the plots
TEXT_COLOR = "white"  # light-colored text for readability

# -----------------------------
# Parse chat
# -----------------------------
MESSAGE_PATTERN = re.compile(
    r"^(\d{4}-\d{2}-\d{2}), (\d{2}:\d{2}) - (.*?): (.*)$"
)

def parse_chat(file_path):
    messages = []
    current = None

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            match = MESSAGE_PATTERN.match(line)

            if match:
                if current:
                    messages.append(current)

                current = {
                    "date": match.group(1),
                    "time": match.group(2),
                    "sender": match.group(3),
                    "message": match.group(4),
                }
            else:
                if current:
                    current["message"] += " " + line

    if current:
        messages.append(current)

    return pd.DataFrame(messages)

# -----------------------------
# Load & clean
# -----------------------------
df = parse_chat("chat.txt")

df = df[~df["message"].str.contains("<Media omitted>", na=False)]
df = df[df["message"].str.strip() != ""]
df = df[~df["sender"].str.contains("changed|added|removed|security|encrypted", case=False, na=False)]

# Make sure datetime column exists
df['datetime'] = pd.to_datetime(df['date'] + ' ' + df['time'])

# -----------------------------
# Daily message count
# -----------------------------
daily_counts = df.groupby(df['datetime'].dt.date).size()

# Get top 15 days with highest activity
top_days = daily_counts.sort_values(ascending=False).head(15)

# -----------------------------
# Dark-themed bar chart
# -----------------------------
plt.figure(figsize=(14,7))

# Create gradient colors
colors = [cm.plasma(i / len(top_days)) for i in range(len(top_days))]

plt.bar(top_days.index.astype(str), top_days.values, color=colors, edgecolor='white', linewidth=1.5, alpha=0.9)
plt.title("Top 15 Most Active Chat Days", fontsize=20, color='white', weight='bold')
plt.xlabel("Date", fontsize=14, color='white')
plt.ylabel("Number of Messages", fontsize=14, color='white')
plt.xticks(rotation=45, ha='right', color='white')
plt.yticks(color='white')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()
