from django.template import Template, Context


class TemplateRenderer:
    @staticmethod
    def render_string(template_str: str, context: dict) -> str:
        return Template(template_str).render(Context(context))