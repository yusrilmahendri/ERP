from tin_management.setup.roles import setup_roles


def execute():
    """Create Tin Management roles before DocType sync."""

    setup_roles()