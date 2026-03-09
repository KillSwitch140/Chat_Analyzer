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

# Make sure 'date' column is datetime
df['datetime'] = pd.to_datetime(df['date'] + ' ' + df['time'])

# -----------------------------
# Daily message count (Timeline)
# -----------------------------
daily_counts = df.groupby(df['datetime'].dt.date).size()

plt.figure(figsize=(16,6))
plt.plot(daily_counts.index, daily_counts.values, color='#FFAA33')
plt.fill_between(daily_counts.index, daily_counts.values, color='#FFAA33', alpha=0.3)
plt.title("Chat Activity Over Time (Daily Messages)", fontsize=18, color='white')
plt.xlabel("Date", fontsize=14, color='white')
plt.ylabel("Number of Messages", fontsize=14, color='white')
plt.xticks(rotation=45, color='white')
plt.yticks(color='white')
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()

# -----------------------------
# Hourly message density (Daily Pattern)
# -----------------------------
df['hour'] = df['datetime'].dt.hour
hourly_counts = df.groupby('hour').size()

plt.figure(figsize=(12,5))
plt.bar(hourly_counts.index, hourly_counts.values, color='#33CCFF', alpha=0.8)
plt.title("Messages by Hour of Day (Peak Chat Times)", fontsize=18, color='white')
plt.xlabel("Hour of Day", fontsize=14, color='white')
plt.ylabel("Number of Messages", fontsize=14, color='white')
plt.xticks(range(0,24), color='white')
plt.yticks(color='white')
plt.grid(axis='y', alpha=0.3)
plt.show()
