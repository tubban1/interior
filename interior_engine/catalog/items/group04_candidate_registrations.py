"""Candidate registrations for V3 group 04 (INT-B-101..300): office, healthcare, education, fitness, logistics.

Each task is a new family with one form. Generators are module-level functions int_b_<n> so the registry's
"module:name" generator string resolves. Candidate only: registration is not review or publication.
"""
from interior_engine.catalog.group04_candidate import runtime


def _generator(n):
    def generate(params):
        return runtime.create_item(n, params)
    generate.__name__ = generate.__qualname__ = 'int_b_%d' % n
    generate.__doc__ = 'Build ' + runtime.definition(n)['name_zh'] + ' (INT-B-%d).' % n
    return generate


for _n in range(runtime.FIRST, runtime.LAST + 1):
    globals()['int_b_%d' % _n] = _generator(_n)


def install(register):
    for n in range(runtime.FIRST, runtime.LAST + 1):
        runtime.install_item(register, n, globals()['int_b_%d' % n])
