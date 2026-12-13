"""Authentication, role-based access control, and department scope.

Roles decide *what* a user may do; department grants decide *which* collections the
user may do it on. Every collection belongs to exactly one department and every
video belongs to the collection named by its identifier prefix (``L21_V001`` ->
``L21``).
"""
