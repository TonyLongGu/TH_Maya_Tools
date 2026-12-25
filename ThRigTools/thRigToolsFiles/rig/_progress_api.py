# -*- coding:utf-8 -*-
"""Core progress with a presenter scoped to one synchronous operation."""
from contextlib import contextmanager
from contextvars import ContextVar


class _NoProgress:
    def start(self, index, label, maximum):
        pass

    def step(self, index, label=None):
        pass


_noProgress = _NoProgress()
_presenter = ContextVar('rig_progress_presenter', default=None)


@contextmanager
def _useProgressF(presenter):
    token = _presenter.set(presenter)
    try:
        yield
    finally:
        _presenter.reset(token)


@contextmanager
def _progressOperationF(size):
    presenter = _presenter.get()
    if presenter is None:
        yield _noProgress
    else:
        with presenter(size) as progress:
            yield progress
