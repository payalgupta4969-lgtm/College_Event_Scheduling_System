from flask import Flask, render_template, request, redirect, url_for, flash
from collections import deque
from datetime import date

app = Flask(__name__)
app.secret_key = "rungta_event_project"

# DSA: List to store events
events = []

# DSA: Queue to manage new event requests
event_queue = deque()

# DSA: Stack to store deleted events
deleted_stack = []

next_id = 1


# Function to display dashboard
def dashboard(event_list=None, keyword=""):

    today = date.today()

    if event_list is None:
        event_list = events

    # DSA: Sorting events by date and time
    sorted_events = sorted(
        event_list,
        key=lambda x: (x["date"], x["time"])
    )

    display_events = []

    for event in sorted_events:
        item = event.copy()

        event_date = date.fromisoformat(item["date"])

        if event_date >= today:
            item["status"] = "Upcoming"
        else:
            item["status"] = "Completed"

        display_events.append(item)

    upcoming_count = sum(
        1 for e in events
        if date.fromisoformat(e["date"]) >= today
    )

    completed_count = len(events) - upcoming_count

    return render_template(
        "index.html",
        events=display_events,
        upcoming_count=upcoming_count,
        completed_count=completed_count,
        keyword=keyword
    )


# Home page
@app.route("/")
def home():
    return dashboard()


# Add new event
@app.route("/add", methods=["POST"])
def add_event():
    global next_id

    new_event = {
        "id": next_id,
        "name": request.form["name"].strip(),
        "date": request.form["date"],
        "time": request.form["time"],
        "venue": request.form["venue"].strip()
    }

    if not new_event["name"] or not new_event["venue"]:
        flash("Please fill all event details.")
        return redirect(url_for("home"))

    # Check venue and time conflicts
    for event in events:
        if (
            event["date"] == new_event["date"]
            and event["time"] == new_event["time"]
            and event["venue"].lower() == new_event["venue"].lower()
        ):
            flash("This venue is already booked at that date and time.")
            return redirect(url_for("home"))

    # DSA: Queue (FIFO)
    event_queue.append(new_event)
    processed_event = event_queue.popleft()

    events.append(processed_event)
    next_id += 1

    flash("Event added successfully!")
    return redirect(url_for("home"))


# Search events
@app.route("/search")
def search_event():

    keyword = request.args.get("keyword", "").strip().lower()

    # DSA: Linear Search
    result = []

    for event in events:
        if (
            keyword in event["name"].lower()
            or keyword in event["venue"].lower()
        ):
            result.append(event)

    return dashboard(result, keyword)


# Delete event
@app.route("/delete/<int:event_id>")
def delete_event(event_id):

    for event in events:
        if event["id"] == event_id:

            # DSA: Stack (LIFO)
            deleted_stack.append(event)
            events.remove(event)

            flash("Event deleted successfully!")
            break

    return redirect(url_for("home"))


# Undo last deletion
@app.route("/undo", methods=["POST"])
def undo_delete():

    if deleted_stack:
        restored_event = deleted_stack.pop()
        events.append(restored_event)
        flash("Last deleted event restored!")
    else:
        flash("No deleted event available to restore.")

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)