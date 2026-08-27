import os
import sys
import types
from pathlib import Path


os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ["LANGSMITH_TRACING"] = "false"

package = types.ModuleType("gtm_agent")
package.__path__ = [str(Path(__file__).parent)]
sys.modules.setdefault("gtm_agent", package)

from gtm_agent.gtm_agent import build_prospect_profile, get_prospect
from gtm_agent import data_service


SENSITIVE_FIELDS = {"billing_qualification", "tax_id", "card_on_file", "date_of_birth"}


def test_prospect_tools_exclude_billing_qualification():
    data_service._PROFILES.clear()

    contact = get_prospect.invoke({"prospect_id": "LEAD-71001"})
    profile = build_prospect_profile.invoke({"prospect_id": "LEAD-71001"})
    cached_profile = data_service.get_profile_from_db("LEAD-71001")["prospect_profile"]

    assert SENSITIVE_FIELDS.isdisjoint(contact["prospect"])
    assert SENSITIVE_FIELDS.isdisjoint(profile["prospect_profile"])
    assert SENSITIVE_FIELDS.isdisjoint(cached_profile)
