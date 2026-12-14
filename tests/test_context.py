import concurrent.futures
import threading

import pytest

import daz


def modes():
    return daz.get_daz(), daz.get_ftz()


@pytest.fixture(autouse=True)
def reset_modes():
    before_daz, before_ftz = modes()
    daz.unset_daz()
    daz.unset_ftz()
    yield
    (daz.set_daz if before_daz else daz.unset_daz)()
    (daz.set_ftz if before_ftz else daz.unset_ftz)()


def test_nested_context_restores_each_entry():
    flush = daz.DAZ()
    with flush as active:
        assert active == modes() == (True, True)
        with pytest.raises(ValueError):
            with flush:
                daz.unset_ftz()
                raise ValueError
        assert modes() == (True, True)
    assert modes() == (False, False)


def test_mixed_settings():
    with daz.DAZ(daz=True, ftz=False) as active:
        assert active == modes() == (True, False)
    assert modes() == (False, False)


def test_failed_entry_restores_both_settings(monkeypatch):
    def fail():
        raise RuntimeError('cannot enable FTZ')

    monkeypatch.setattr(daz._core, 'set_ftz', fail)
    with pytest.raises(RuntimeError, match='cannot enable FTZ'):
        with daz.DAZ():
            pytest.fail('entered a partially configured context')
    assert modes() == (False, False)


def test_same_context_in_two_threads():
    flush = daz.DAZ()
    barrier = threading.Barrier(2, timeout=10)

    def worker():
        daz.set_daz()
        daz.set_ftz()
        with flush:
            barrier.wait()
            barrier.wait()
        return modes()

    # The first thread to enter also exits first.
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        with flush:
            result = pool.submit(worker)
            barrier.wait()
        barrier.wait()
        assert modes() == (False, False)
        assert result.result() == (True, True)
