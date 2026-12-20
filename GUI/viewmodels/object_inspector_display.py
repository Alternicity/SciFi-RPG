#object_inspector_display.py

def get_object_inspector_data(obj):
    data = { ... }   # existing fields
    if hasattr(obj, "get_ambient_effect"):
        data["ambience_emitted"] = obj.get_ambient_effect()
    elif hasattr(obj, "base_ambience"):
        data["ambience_emitted"] = obj.base_ambience
    return data