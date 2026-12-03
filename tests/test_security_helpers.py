import pytest
from django.core.exceptions import ValidationError
from apps.accounts.validators import AquaSensePasswordValidator
from apps.accounts.privacy import mask_email, mask_phone

def test_password_and_masking():
    v = AquaSensePasswordValidator()
    v.validate("AquaSense2026")
    with pytest.raises(ValidationError):
        v.validate("weak")
    assert mask_email("admin@aquasense.org") == "ad***@aquasense.org"
    assert mask_phone("9876543210") == "***-3210"
