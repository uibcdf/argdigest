import inspect
from itertools import combinations

from argdigest.core.utils import BindingTemplate, bind_arguments, bind_call


def test_bind_extra_kwargs_success_filtering():
    def my_func(a, b):
        return a + b

    # This should now PASS because 'extra' will be filtered out
    bound = bind_arguments(my_func, a=1, b=2, extra=3)
    assert bound["a"] == 1
    assert bound["b"] == 2
    assert "extra" not in bound


def test_bind_extra_kwargs_success_if_varkw():
    def my_func(a, **kwargs):
        return a

    # This should pass
    bound = bind_arguments(my_func, a=1, extra=3)
    assert bound["a"] == 1
    # bind_arguments flattens **kwargs into the returned dictionary
    assert bound["extra"] == 3


def test_prepared_binding_matches_general_binding():
    def closed(x, y, z=3):
        pass

    def open_signature(x, y, z=3, **options):
        pass

    for target, var_keyword in [(closed, None), (open_signature, "options")]:
        sig = inspect.signature(target)
        template = BindingTemplate.prepare(sig)
        assert template is not None

        def outcome(args, kwargs, prepared):
            extras, supplied = {}, set()
            try:
                values = bind_call(
                    sig, args, kwargs, var_keyword, extras, supplied, prepared
                )
            except TypeError as exc:
                return type(exc), str(exc)
            return list(values.items()), list(extras.items()), supplied

        names = ("options", "other", "z", "y", "x")
        for count in range(5):
            args = tuple(range(count))
            for size in range(len(names) + 1):
                for keys in combinations(names, size):
                    kwargs = {k: k for k in keys}
                    assert outcome(args, kwargs, template) == outcome(
                        args, kwargs, None
                    )
