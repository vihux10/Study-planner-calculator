import os
import json
import logging
from flask import Flask, render_template, request, jsonify
from datetime import datetime

# Initialize Flask and Logger
app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("StudyPilot")

class StudyAlgorithm:
    """
    Advanced Priority Logic:
    Uses non-linear weighting to penalize subjects that are 
    both high-difficulty and close to the deadline.
    """
    def __init__(self, raw_data):
        self.raw_data = raw_data
        self.processed_list = []

    def run(self):
        current_time = datetime.now()
        
        for entry in self.raw_data:
            try:
                # 1. Date Parsing & Validation
                exam_day = datetime.strptime(entry['deadline'], '%Y-%m-%d')
                days_remaining = (exam_day - current_time).days
                
                # Prevent negative or zero division
                safe_days = max(days_remaining, 1)
                
                # 2. Priority Scoring Formula:
                # Score = (Difficulty^2.5 * 15) / (sqrt(days) * buffer)
                diff_weight = int(entry['level']) ** 2.5
                time_decay = safe_days ** 0.5
                score = round((diff_weight * 15) / time_decay, 2)
                
                # 3. Workload Distribution
                # Recommends total hours and daily split
                total_hours = round(score / 4, 1)
                daily_load = round(total_hours / safe_days, 1)

                self.processed_list.append({
                    "id": os.urandom(3).hex(),
                    "title": entry['label'].upper(),
                    "score": score,
                    "deadline": f"{safe_days} Days",
                    "load": f"{daily_load}h/day",
                    "intensity": "CRITICAL" if score > 200 else "ELEVATED" if score > 100 else "STABLE",
                    "theme": "bg-red-500/20 text-red-400" if score > 200 else "bg-amber-500/20 text-amber-400" if score > 100 else "bg-emerald-500/20 text-emerald-400"
                })
            except Exception as e:
                logger.error(f"Error parsing entry {entry.get('label')}: {e}")
                continue

        # Primary Sort: Highest Urgency First
        return sorted(self.processed_list, key=lambda x: x['score'], reverse=True)

# --- Routes ---

@app.route('/')
def home():
    """Renders the main dashboard interface."""
    return render_template('dashboard.html', current_year=datetime.now().year)

@app.route('/api/v1/optimize', methods=['POST'])
def optimize_schedule():
    """API Endpoint to calculate study priority."""
    user_input = request.json
    raw_tasks = user_input.get('tasks', [])
    
    if not raw_tasks:
        return jsonify({"success": False, "msg": "No tasks provided"}), 400

    scheduler = StudyAlgorithm(raw_tasks)
    results = scheduler.run()
    
    # Calculate global stats
    avg_score = sum(t['score'] for t in results) / len(results) if results else 0
    
    return jsonify({
        "success": True,
        "payload": results,
        "metadata": {
            "total_tasks": len(results),
            "average_urgency": round(avg_score, 1)
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
