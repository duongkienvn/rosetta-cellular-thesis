"""Task05 resource and candidate checks; no estimator or preprocessing fits."""
import time
from types import SimpleNamespace
import pytest
from rosetta_thesis import task05 as t


def idle_worker():
    time.sleep(30)


def test_watchdog_interrupts_owned_nonfitting_process():
    start=time.monotonic()
    with pytest.raises(t.ResourceStop,match='SESSION_WALL_LIMIT'):
        t.supervise(idle_worker,limit=.25)
    assert time.monotonic()-start < 5


@pytest.mark.parametrize('case', ['wall','fit','storage','ram','disk'])
def test_resource_failure_stops_dispatch(tmp_path,monkeypatch,case):
    monkeypatch.setattr(t.psutil,'virtual_memory',lambda:SimpleNamespace(available=0 if case=='ram' else 8*1024**3))
    monkeypatch.setattr(t.psutil,'disk_usage',lambda p:SimpleNamespace(free=0 if case=='disk' else 8*1024**3))
    with pytest.raises(t.ResourceStop):
        t.resource_check(tmp_path,time.monotonic()-(601 if case=='wall' else 0),
                         600 if case=='fit' else 0,t.CAP if case=='storage' else 0)


def test_stop_escapes_scientific_exception_handler():
    assert not issubclass(t.ResourceStop,Exception)


def test_smoke_namespaces_and_alphas():
    ns=t.namespaces()
    assert len(ns)==4 and all(n['seed']==20261218 and n['generator']=='rosetta-thesis-task05-smoke-split-v1' for n in ns)
    assert [n['outer_fold'] for n in ns]==[None,0,1,2]
    for n in (65,66,131,132):
        assert [c.params(n)['alpha'] for c in t.candidates()]==[.01,float(n),.01]
