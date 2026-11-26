"""
All settings keys are defined here
"""
DATABASE_PATH = "database/path"

def view_window_geometry(view_name: str) -> str:
    return f"view_windows/{view_name}/geometry"

def view_window_header(view_id: str) -> str:
    return f"view_windows/{view_id}/header"