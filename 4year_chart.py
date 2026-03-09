import re
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

plt.style.use("dark_background")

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

# Load & clean
df = parse_chat("chat.txt")

df = df[~df["message"].str.contains("<Media omitted>", na=False)]
df = df[df["message"].str.strip() != ""]
df = df[~df["sender"].str.contains("changed|added|removed|security|encrypted", case=False, na=False)]

df["datetime"] = pd.to_datetime(df["date"] + " " + df["time"])
df = df.drop(columns=["date", "time"])
df["day"] = df["datetime"].dt.date

# Prepare daily data
daily_counts = df.groupby("day").size().reset_index(name="messages")
daily_counts["day"] = pd.to_datetime(daily_counts["day"])
daily_counts["rolling_21"] = daily_counts["messages"].rolling(window=21).mean()

# Plot
plt.figure(figsize=(14, 6))

plt.bar(
    daily_counts["day"],
    daily_counts["messages"],
    alpha=0.45,
    label="Daily messages"
)

plt.plot(
    daily_counts["day"],
    daily_counts["rolling_21"],
    color="#FF5C00",          # 👈 here
    linewidth=2,
    label="21-day rolling average"
)

plt.title("Daily Messages with 21-Day Rolling Average", fontsize=14)
plt.xlabel("Date")
plt.ylabel("Number of Messages")

ax = plt.gca()
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))

plt.grid(axis="y", alpha=0.25)
plt.legend()
plt.tight_layout()
plt.show()
