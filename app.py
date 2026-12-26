
import os

from flask import Flask, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

app = Flask(__name__)
SECRET_KEY = os.environ.get('SECRET_KEY', '')
tasks = []


@app.route('/health')
def health():
    return jsonify(status='ok')


@app.route('/about')
def about():
    return jsonify(
        project='DevOps Flask Project',
        description='Application Flask avec CI/CD, Docker, Prometheus et Terraform',
        version='1.0.0'
    )


@app.route('/tasks', methods=['GET'])
def list_tasks():
    return jsonify(tasks)


@app.route('/tasks', methods=['POST'])
def add_task():
    data = request.get_json()
    task = {'id': len(tasks) + 1, 'title': data['title'], 'done': False}
    tasks.append(task)
    return jsonify(task), 201


@app.route('/tasks/<int:task_id>/done', methods=['PUT'])
def mark_done(task_id):
    for task in tasks:
        if task['id'] == task_id:
            task['done'] = True
            return jsonify(task)
    return jsonify(error='not found'), 404


@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)  # nosec B104
