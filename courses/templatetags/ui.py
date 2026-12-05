from django import template

register = template.Library()


@register.filter
def tone(pk):
    """Gives each course a colour (0-4) so the cards look different."""
    return int(pk) % 5


@register.filter
def bs(field):
    """Renders a form field with Bootstrap classes."""
    widget_name = field.field.widget.__class__.__name__
    css = "form-select" if widget_name == "Select" else "form-control"
    if field.errors:
        css += " is-invalid"
    attrs = {"class": css}
    if widget_name == "Textarea":
        attrs["rows"] = 4
    return field.as_widget(attrs=attrs)


@register.filter
def initials(name):
    """Returns 1-2 uppercase initials for an avatar fallback."""
    if not name:
        return "?"
    parts = str(name).replace("_", " ").replace("-", " ").split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    return str(name)[:2].upper()


@register.filter
def cat_icon(category):
    """Returns a fitting emoji icon for a course category."""
    c = (category or "").lower()
    if any(k in c for k in ["program", "code", "python", "web", "dev", "software"]):
        return "💻"
    if any(k in c for k in ["data", "ai", "ml", "math", "science", "stat"]):
        return "📊"
    if any(k in c for k in ["design", "ui", "ux", "art", "creative"]):
        return "🎨"
    if any(k in c for k in ["business", "market", "finance", "manage"]):
        return "💼"
    if any(k in c for k in ["lang", "english", "comm", "writ"]):
        return "🌐"
    if any(k in c for k in ["personal", "study", "growth", "prod", "time"]):
        return "🌱"
    return "📘"


@register.filter
def course_grad(pk):
    """Returns deterministic rich gradient classes for course covers."""
    grads = [
        "from-indigo-600 via-violet-600 to-cyan-500",
        "from-fuchsia-600 via-purple-600 to-indigo-600",
        "from-emerald-500 via-teal-600 to-cyan-600",
        "from-amber-500 via-orange-500 to-rose-500",
        "from-blue-600 via-indigo-600 to-purple-600",
    ]
    return grads[int(pk) % len(grads)]


@register.filter
def get_item(mapping, key):
    """Safely looks up a key in a dict inside templates."""
    if isinstance(mapping, dict):
        return mapping.get(key)
    return None
