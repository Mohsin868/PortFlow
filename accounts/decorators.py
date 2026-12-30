
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .permissions import (
    PORTFLOW_PERMISSIONS,
    user_has_permission,
    user_has_any_permission,
    user_has_all_permissions,
)


def permission_required(permission):
    """
    Allow access only when the logged-in user has
    the specified PortFlow permission.
    """

    if permission not in PORTFLOW_PERMISSIONS:
        raise ValueError(f"Unknown PortFlow permission: {permission}")

    def decorator(view_func):

        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):

            if not user_has_permission(request.user, permission):
                raise PermissionDenied(
                    "You do not have permission to perform this action."
                )

            return view_func(request, *args, **kwargs)

        return login_required(wrapped_view)

    return decorator


def any_permission_required(*permissions):
    """
    Allow access when the user has at least one
    of the specified permissions.
    """

    if not permissions:
        raise ValueError("At least one permission must be provided.")

    unknown = set(permissions) - PORTFLOW_PERMISSIONS

    if unknown:
        raise ValueError(f"Unknown PortFlow permissions: {unknown}")

    def decorator(view_func):

        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):

            if not user_has_any_permission(request.user, permissions):
                raise PermissionDenied(
                    "You do not have any of the required permissions."
                )

            return view_func(request, *args, **kwargs)

        return login_required(wrapped_view)

    return decorator


def all_permissions_required(*permissions):
    """
    Allow access only when the user has every
    specified permission.
    """

    if not permissions:
        raise ValueError("At least one permission must be provided.")

    unknown = set(permissions) - PORTFLOW_PERMISSIONS

    if unknown:
        raise ValueError(f"Unknown PortFlow permissions: {unknown}")

    def decorator(view_func):

        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):

            if not user_has_all_permissions(request.user, permissions):
                raise PermissionDenied(
                    "You do not have all the required permissions."
                )

            return view_func(request, *args, **kwargs)

        return login_required(wrapped_view)

    return decorator
