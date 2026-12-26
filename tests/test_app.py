
def test_health(client):
    assert client.get('/health').status_code == 200


def test_about(client):
    response = client.get('/about')

    assert response.status_code == 200

    data = response.get_json()

    assert data['project'] == 'DevOps Flask Project'
    assert data['version'] == '1.0.0'


def test_add_and_list(client):
    assert client.post('/tasks', json={'title': 'Docker'}).status_code == 201
    assert client.get('/tasks').get_json()


def test_mark_done(client):
    task = client.post('/tasks', json={'title': 'CI'}).get_json()
    response = client.put(f"/tasks/{task['id']}/done")
    assert response.get_json()['done'] is True


def test_metrics(client):
    assert client.get('/metrics').status_code == 200


def test_mark_done_missing(client):
    assert client.put('/tasks/999/done').status_code == 404
