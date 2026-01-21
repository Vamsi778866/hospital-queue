from flask import Flask, render_template, request, redirect, url_for
import heapq
import time

app = Flask(__name__)

# --- Data Structures ---
# We use a list as a heap for the priority queue
# Each item is a tuple: (priority, timestamp, token_id, name, age)
queue = []
token_counter = 100
wait_count_history = [] # To store queue lengths for average calculation

class Patient:
    """Helper to organize patient data easily"""
    def __init__(self, token, name, age, priority, timestamp):
        self.token = token
        self.name = name
        self.age = age
        self.priority = priority
        self.timestamp = timestamp
        
        # Helper for display text
        self.priority_text = {1: "EMERGENCY", 2: "Urgent", 3: "Normal"}.get(priority, "Normal")
        self.color_class = {1: "danger", 2: "warning", 3: "success"}.get(priority, "secondary")

def get_sorted_queue():
    """Returns a list of Patient objects sorted by priority"""
    # We copy the queue to avoid messing up the heap structure while viewing
    temp_queue = queue.copy()
    temp_queue.sort() # Sorts by priority (first item in tuple), then timestamp
    
    # Convert tuples back to objects for the HTML to use
    patient_objects = []
    for p in temp_queue:
        # p is (priority, timestamp, token, name, age)
        patient_objects.append(Patient(p[2], p[3], p[4], p[0], p[1]))
    return patient_objects

@app.route('/')
def index():
    sorted_patients = get_sorted_queue()
    
    # Logic for "Current Patient" vs "Next Patient"
    # In this design, the top of the list is the "Next/Current" one waiting to be served
    current_patient = sorted_patients[0] if sorted_patients else None
    waiting_list = sorted_patients[1:] if len(sorted_patients) > 1 else []

    # Calculate Average
    if wait_count_history:
        avg_wait = sum(wait_count_history) / len(wait_count_history)
    else:
        avg_wait = 0

    return render_template('index.html', 
                           current=current_patient, 
                           waiting=waiting_list, 
                           total_waiting=len(queue),
                           avg_wait=round(avg_wait, 2))

@app.route('/register', methods=['POST'])
def register():
    global token_counter
    name = request.form.get('name')
    age = request.form.get('age')
    priority = int(request.form.get('priority'))
    
    token_counter += 1
    timestamp = time.time()
    
    # Push to heap: (priority, timestamp, token, name, age)
    # Python sorts tuples by the first element, then second, etc.
    heapq.heappush(queue, (priority, timestamp, token_counter, name, age))
    
    # Update stats
    wait_count_history.append(len(queue))
    
    return redirect(url_for('index'))

@app.route('/serve')
def serve():
    if queue:
        # Remove the highest priority patient
        removed_patient = heapq.heappop(queue)
        # Update stats
        wait_count_history.append(len(queue))
        
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)