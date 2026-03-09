import re
import pandas as pd
import matplotlib.pyplot as plt

plt.style.use("dark_background")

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

df["datetime"] = pd.to_datetime(df["date"] + " " + df["time"])
df = df.drop(columns=["date", "time"])

df["hour"] = df["datetime"].dt.hour
df["weekday"] = df["datetime"].dt.day_name()

# -----------------------------
# Prepare heatmap data
# -----------------------------
weekday_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

heatmap_data = (
    df.groupby(["weekday", "hour"])
      .size()
      .unstack(fill_value=0)
      .reindex(weekday_order)
)

# -----------------------------
# Plot heatmap
# -----------------------------
plt.figure(figsize=(14, 6))

im = plt.imshow(
    heatmap_data,
    aspect="auto",
    cmap="YlOrRd"  # yellow → orange → red (like your example)
)

plt.colorbar(im, label="Message Count")

plt.xticks(range(24), range(24))
plt.yticks(range(len(weekday_order)), weekday_order)

plt.xlabel("Hour of Day")
plt.ylabel("Day of Week")
plt.title("Message Heatmap: Day vs Hour", fontsize=14)

plt.tight_layout()
plt.show()
