from hiring.models import AdminActivityLog

def log_admin_action(admin_user, action_type, instance):
    valid_actions = dict(AdminActivityLog.ACTION_TYPES)

    if action_type not in valid_actions:
        raise ValueError(f"Invalid action_type '{action_type}'. Must be one of: {list(valid_actions.keys())}")

    AdminActivityLog.objects.create(
        admin_user=admin_user,
        action_type=action_type,
        object_repr=str(instance)
    )