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

# -----------------------------
# Message distribution
# -----------------------------
sender_counts = df["sender"].value_counts()

# -----------------------------
# Plot pie chart
# -----------------------------
plt.figure(figsize=(7, 7))

colors = [
    "#ff7f0e",  # orange
    "#1f77b4"   # blue
]

plt.pie(
    sender_counts,
    labels=sender_counts.index,
    autopct="%1.1f%%",
    startangle=90,
    colors=colors,
    textprops={"color": "white", "fontsize": 12},
    wedgeprops={"edgecolor": "black"}
)

plt.title("Message Distribution by Sender", fontsize=14)
plt.tight_layout()
plt.show()

# -----------------------------
# Average message word count by sender
# -----------------------------
# Calculate word count per message
df["word_count"] = df["message"].str.split().apply(len)

# Compute average word count per sender
avg_word_count = df.groupby("sender")["word_count"].mean().sort_values(ascending=True)

# Plot horizontal bar chart
plt.figure(figsize=(8, 5))
colors = ["#ff7f0e", "#1f77b4"]  # same as before

plt.barh(avg_word_count.index, avg_word_count.values, color=colors, edgecolor="black")
plt.xlabel("Average Word Count per Message", fontsize=12)
plt.title("Average Word Count by Sender", fontsize=14)
plt.tight_layout()
plt.show()
