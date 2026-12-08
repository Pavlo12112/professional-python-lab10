from fastapi.testclient import TestClient


def make_student(
    client: TestClient,
    first_name: str = "Ірина",
    last_name: str = "Коваль",
    group_id: str = "ФЛ-11",
    average_grade: float = 90,
) -> dict[str, object]:
    response = client.post(
        "/students",
        json={
            "first_name": first_name,
            "last_name": last_name,
            "group_id": group_id,
            "average_grade": average_grade,
        },
    )
    assert response.status_code == 201
    return dict(response.json())


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_get_student(client: TestClient) -> None:
    created = make_student(client)
    response = client.get(f"/students/{created['id']}")
    assert response.status_code == 200
    assert response.json()["last_name"] == "Коваль"


def test_get_unknown_student_returns_404(client: TestClient) -> None:
    assert client.get("/students/999").status_code == 404


def test_invalid_grade_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/students",
        json={
            "first_name": "A",
            "last_name": "B",
            "group_id": "G",
            "average_grade": 150,
        },
    )
    assert response.status_code == 422


def test_search_and_filter(client: TestClient) -> None:
    make_student(client, last_name="Коваль", group_id="ФЛ-11")
    make_student(client, first_name="Андрій", last_name="Бойко", group_id="ФЛ-12")
    found = client.get("/students", params={"search": "бойко"}).json()
    assert [s["last_name"] for s in found] == ["Бойко"]
    in_group = client.get("/students", params={"group_id": "ФЛ-11"}).json()
    assert len(in_group) == 1


def test_group_students_and_statistics(client: TestClient) -> None:
    make_student(client, last_name="A", average_grade=80)
    make_student(client, last_name="B", average_grade=100)
    students = client.get("/groups/ФЛ-11/students")
    assert students.status_code == 200
    assert len(students.json()) == 2
    stats = client.get("/groups/ФЛ-11/statistics").json()
    assert stats["students_count"] == 2
    assert stats["average_grade"] == 90
    assert stats["best_student"]["last_name"] == "B"


def test_unknown_group_returns_404(client: TestClient) -> None:
    assert client.get("/groups/XX-00/students").status_code == 404
    assert client.get("/groups/XX-00/statistics").status_code == 404


def test_move_student_between_groups(client: TestClient) -> None:
    created = make_student(client)
    response = client.patch(
        f"/students/{created['id']}/group", json={"group_id": "ФЛ-12"}
    )
    assert response.status_code == 200
    assert response.json()["group_id"] == "ФЛ-12"
    assert client.get("/groups/ФЛ-11/students").status_code == 404


def test_move_unknown_student_returns_404(client: TestClient) -> None:
    response = client.patch("/students/999/group", json={"group_id": "X"})
    assert response.status_code == 404
