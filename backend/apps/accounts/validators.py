import re
from django.core.exceptions import ValidationError

class AquaSensePasswordValidator:
    def validate(self, password, user=None):
        if len(password) < 8 or not re.search(r"[A-Z]", password) or not re.search(r"\d", password):
            raise ValidationError("Password must be >=8 chars with an uppercase letter and digit.")

    def get_help_text(self):
        return "Use at least 8 characters including an uppercase letter and a number."
