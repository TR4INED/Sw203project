from repositories.csv_store import CsvStore, TableSpec

TABLE = TableSpec("things.csv", ["thingId", "name", "color"], "thingId")


def make_store(tmp_path):
    store = CsvStore()
    store.configure(str(tmp_path))
    return store


def test_creates_file_with_header(tmp_path):
    store = make_store(tmp_path)
    assert store.read_all(TABLE) == []
    assert (tmp_path / "things.csv").read_text().splitlines()[0] == "thingId,name,color"


def test_append_assigns_increasing_ids(tmp_path):
    store = make_store(tmp_path)
    assert store.append(TABLE, {"name": "a", "color": "red"}) == 1
    assert store.append(TABLE, {"name": "b", "color": "blue"}) == 2
    assert [row["name"] for row in store.read_all(TABLE)] == ["a", "b"]


def test_find_and_update(tmp_path):
    store = make_store(tmp_path)
    store.append(TABLE, {"name": "a", "color": "red"})
    store.append(TABLE, {"name": "b", "color": "red"})
    assert len(store.find(TABLE, color="red")) == 2
    assert store.update(TABLE, 2, {"color": "green"}) is True
    assert store.find(TABLE, thingId=2)[0]["color"] == "green"
    assert store.update(TABLE, 99, {"color": "x"}) is False


def test_delete_and_delete_where(tmp_path):
    store = make_store(tmp_path)
    for name in ("a", "b", "c"):
        store.append(TABLE, {"name": name, "color": "red"})
    assert store.delete(TABLE, 1) is True
    assert store.delete(TABLE, 1) is False
    assert store.delete_where(TABLE, "color", "red") == 2
    assert store.read_all(TABLE) == []


def test_ids_are_not_reused_after_a_delete_of_a_lower_id(tmp_path):
    store = make_store(tmp_path)
    store.append(TABLE, {"name": "a"})
    store.append(TABLE, {"name": "b"})
    store.delete(TABLE, 1)
    assert store.append(TABLE, {"name": "c"}) == 3
