import tkinter as tk
import requests
from queue import Empty, Queue
from threading import Thread

def load_news():
    url = 'https://hacker-news.firebaseio.com/v0/topstories.json'
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        top_story_ids = response.json()
    except (requests.RequestException, ValueError):
        return "Nachrichten konnten nicht geladen werden."
    if not isinstance(top_story_ids, list):
        return "Keine Nachrichten verfügbar."

    lines = []
    for story_id in top_story_ids[:10]:
        story_url = f'https://hacker-news.firebaseio.com/v0/item/{story_id}.json'
        try:
            response = requests.get(story_url, timeout=10)
            response.raise_for_status()
            story = response.json()
        except (requests.RequestException, ValueError):
            continue
        if not isinstance(story, dict) or not story.get('title'):
            continue
        lines.append(f"Titel: {story['title']}\nURL: {story.get('url') or '-'}\n"
                     f"Punktzahl: {story.get('score', 0)}\n" + '-' * 30 + '\n')
    return ''.join(lines) or "Keine Nachrichten verfügbar."


def get_top_hacker_news():
    results = Queue()
    get_top_news_button.config(state=tk.DISABLED)

    def show_results():
        try:
            text = results.get_nowait()
        except Empty:
            root.after(100, show_results)
            return
        top_news_text.delete(1.0, tk.END)
        top_news_text.insert(tk.END, text)
        get_top_news_button.config(state=tk.NORMAL)

    Thread(target=lambda: results.put(load_news()), daemon=True).start()
    root.after(100, show_results)

# Erstelle das Hauptfenster
root = tk.Tk()
root.title("HN Top News Viewer")

# Schaltfläche zum Abrufen der Top-Nachrichten
get_top_news_button = tk.Button(root, text="Top-Nachrichten anzeigen", command=get_top_hacker_news)
get_top_news_button.pack()

# Textfeld für die Top-Nachrichten
top_news_text = tk.Text(root, wrap=tk.WORD, width=60, height=20)
top_news_text.pack()

# Starte die GUI-Schleife
root.mainloop()
