# Message Repeater — desktop port of the AyuGram repeater_pro plugin.
# Commands (send them as a normal message to any chat):
#   .spam N text   — send "text" N times (max 100)
#   .spamstop      — stop the current run

import threading
import time

import tdesktop

__id__ = "message_repeater"
__name__ = "Message Repeater"
__version__ = "4.2.0-desktop"
__author__ = "@T3SL4"

_stop = threading.Event()


def on_load():
    tdesktop.log("Repeater ready: .spam N text | .spamstop")


def on_unload():
    _stop.set()
    tdesktop.log("Repeater unloaded")


def _run(peer_id, count, text, delay):
    sent = 0
    for _ in range(count):
        if _stop.is_set():
            break
        if tdesktop.send_message(peer_id, text):
            sent += 1
        time.sleep(delay)
    tdesktop.log("Repeater finished, sent %d of %d" % (sent, count))


def on_message(message):
    text = (message.get("text") or "").strip()
    peer = message.get("peer_id")
    if not peer or not text.lower().startswith(".spam"):
        return
    if text.lower() == ".spamstop":
        _stop.set()
        tdesktop.log("Repeater stopped")
        return
    parts = text.split(None, 2)
    if len(parts) < 3:
        tdesktop.log("Repeater usage: .spam N text")
        return
    try:
        count = int(parts[1])
    except ValueError:
        tdesktop.log("Repeater: N must be a number")
        return
    count = max(1, min(count, 100))
    _stop.clear()
    threading.Thread(
        target=_run,
        args=(peer, count, parts[2], 0.5),
        daemon=True,
    ).start()
