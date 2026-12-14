import threading
import typing

import daz._core as daz_core


class _SavedModes(threading.local):
    def __init__(self):
        self.stack = []


class DAZ:
    def __init__(self, daz: bool = True, ftz: bool = True) -> None:
        self.daz: bool = daz
        self.ftz: bool = ftz
        self._saved = _SavedModes()

    @staticmethod
    def set_daz(daz: typing.Optional[bool] = True) -> bool:
        """sets 'Denormals-Are-Zero'-flag and return previous value"""
        prev = daz_core.get_daz()
        if daz is not None:
            if daz is True:
                daz_core.set_daz()
            else:
                daz_core.unset_daz()
        return prev

    @staticmethod
    def set_ftz(ftz: typing.Optional[bool] = True) -> bool:
        """sets 'Flush-To-Zero'-flag and return previous value"""
        prev = daz_core.get_ftz()
        if ftz is not None:
            if ftz is True:
                daz_core.set_ftz()
            else:
                daz_core.unset_ftz()
        return prev

    def __enter__(self) -> typing.Tuple[bool, bool]:
        """Return the effective (DAZ, FTZ) settings on the calling thread."""
        self._saved.stack.append((daz_core.get_daz(), daz_core.get_ftz()))
        try:
            DAZ.set_daz(self.daz)
            DAZ.set_ftz(self.ftz)
            return daz_core.get_daz(), daz_core.get_ftz()
        except BaseException:
            # Python only calls __exit__ after __enter__ succeeds.
            self._restore()
            raise

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self._restore()

    def _restore(self) -> None:
        daz, ftz = self._saved.stack.pop()
        DAZ.set_daz(daz)
        DAZ.set_ftz(ftz)
