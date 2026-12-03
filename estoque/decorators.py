from functools import wraps
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required


def gerente_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not hasattr(request.user, 'perfil') or request.user.perfil.papel != 'GERENTE':
            raise PermissionDenied("Apenas a gerência pode acessar esta área.")
        return view_func(request, *args, **kwargs)
    return _wrapped