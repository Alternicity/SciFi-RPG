#GUI.widgets.sublocation_widget.py
from GUI.viewmodels.sublocation_viewmodel import SublocationViewModel
import tkinter as tk
from tkinter import ttk

""" def build_sublocation_view_model(sublocation):
    return SublocationViewModel(
        name=sublocation.name,
        visible=getattr(sublocation, "visible", False),
        accessible=getattr(sublocation, "accessible", False),
        accessible_roles=getattr(sublocation, "accessible_roles", []),
        raw=sublocation
    ) """


#This is what fixes the currently-blank Ambience section in the center panel
def render_sublocation_view(parent, vm):
    """Render a SublocationViewModel into parent. Pure display."""

    # Name / description / region
    ttk.Label(parent, text=vm.name, font=("TkDefaultFont", 12, "bold")) \
        .pack(anchor="w", padx=10, pady=(10, 0))

    if vm.region:
        ttk.Label(parent, text=f"Region: {vm.region}") \
            .pack(anchor="w", padx=10)

    if vm.description:
        ttk.Label(parent, text=vm.description, wraplength=400) \
            .pack(anchor="w", padx=10, pady=(4, 0))

    # Ambience
    ttk.Label(parent, text="Ambience").pack(anchor="w", padx=10, pady=(10, 0))

    if not vm.ambience:
        ttk.Label(parent, text="  (none)", foreground="#888") \
            .pack(anchor="w", padx=20)
    else:
        # Sort by power descending so the dominant vibe reads first
        for vibe, power in sorted(vm.ambience.items(), key=lambda kv: -kv[1]):
            ttk.Label(parent, text=f"  {vibe}: {power:.2f}") \
                .pack(anchor="w", padx=20)

    # Objects present (if the vm carries them)
    objects = getattr(vm, "objects_present", None)
    if objects:
        ttk.Label(parent, text="Objects").pack(anchor="w", padx=10, pady=(10, 0))
        for obj in objects:
            ttk.Label(parent, text=f"  • {obj}").pack(anchor="w", padx=20)