# Renders the chart for every example service and checks the rules we never want to lose.
# Run: pytest -q   (needs helm, pytest and pyyaml; it talks to no cluster)
import pathlib, subprocess

import pytest
import yaml

HERE = pathlib.Path(__file__).parent
DEFAULTS = yaml.safe_load((HERE / "service" / "values.yaml").read_text())
EXAMPLES = sorted((HERE / "examples").glob("*.y*ml"))
assert EXAMPLES, "no example services found: without this line pytest skips the tests and reports success"


def helm(name, *args):
    return subprocess.run(["helm", "template", name, str(HERE / "service"), *args], capture_output=True, text=True)


@pytest.fixture(params=EXAMPLES, ids=lambda p: p.stem)
def service(request):
    """One example service: its settings (defaults included), and the objects the chart made of them."""
    out = helm(request.param.stem, "-f", str(request.param))
    assert out.returncode == 0, out.stderr
    docs = [doc for doc in yaml.safe_load_all(out.stdout) if doc]
    objects = {doc["kind"]: doc for doc in docs}
    assert len(objects) == len(docs), "two objects of the same kind: these tests would check only one of them"
    return {**DEFAULTS, **yaml.safe_load(request.param.read_text())}, objects


def pod(objects):
    return objects["Deployment"]["spec"]["template"]["spec"]


def test_old_copy_leaves_only_after_new_one_is_ready(service):
    _, objects = service
    assert objects["Deployment"]["spec"]["strategy"]["rollingUpdate"]["maxUnavailable"] == 0


def test_traffic_waits_for_a_readiness_check(service):
    values, objects = service
    assert pod(objects)["containers"][0]["readinessProbe"]["httpGet"]["port"] == values["port"]


def test_shutdown_time_covers_the_pause_and_the_longest_request(service):
    values, objects = service
    pause = pod(objects)["containers"][0]["lifecycle"]["preStop"]["sleep"]["seconds"]
    assert pause == values["shutdownPause"] >= 5
    assert pod(objects)["terminationGracePeriodSeconds"] > pause + values["longestRequest"]


def test_service_asks_for_cpu_and_memory(service):
    _, objects = service
    assert set(pod(objects)["containers"][0]["resources"]["requests"]) == {"cpu", "memory"}


def test_maintenance_takes_one_copy_at_a_time(service):
    _, objects = service
    budget = objects["PodDisruptionBudget"]["spec"]
    assert budget["maxUnavailable"] == 1
    assert budget["selector"] == objects["Deployment"]["spec"]["selector"]


def test_traffic_reaches_the_copies_of_this_service(service):
    _, objects = service
    labels = objects["Deployment"]["spec"]["template"]["metadata"]["labels"]
    selector = objects["Service"]["spec"]["selector"]
    assert selector and selector.items() <= labels.items()
    ports = [p["containerPort"] for p in pod(objects)["containers"][0]["ports"]]
    assert objects["Service"]["spec"]["ports"][0]["targetPort"] in ports


@pytest.mark.parametrize("image", ["", "registry.example.com/x", "registry.example.com/x:latest"])
def test_release_is_refused_without_a_pinned_image(image):
    out = helm("x", "--set", f"image={image}")
    reason = "image needs a version tag" if image else "set image"  # the chart's own two messages
    assert out.returncode != 0 and reason in out.stderr, out.stderr


def test_misspelled_setting_is_refused():
    out = helm("x", "--set", "image=registry.example.com/x:1.0.0", "--set", "longestRequests=300")
    assert out.returncode != 0 and "longestRequests" in out.stderr, out.stderr
