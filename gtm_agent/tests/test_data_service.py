import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent import data_service, gtm_agent


class FakeScoringModel:
    def invoke(self, messages):
        prospect = json.loads(messages[1]["content"].split("\n\nProspect profile:\n", 1)[1])
        required = {"Terraform", "AWS", "Kubernetes", "Segment"}
        match = 100 * len(required & set(prospect["tech_stack"])) / len(required)
        return SimpleNamespace(model_dump=lambda: {
            "score": match,
            "max_score": 100,
            "justification": "",
            "rubric_breakdown": {
                "revenue_fit": 100,
                "tech_stack_match": match,
                "segment_fit": 100,
                "component_max": 100,
            },
        })


class ProspectTechStackTests(unittest.TestCase):
    prospect_id = "LEAD-39002"
    offering_id = "OFFER-10004"

    def setUp(self):
        self.original_stack = list(data_service.PROSPECTS[self.prospect_id]["tech_stack"])
        data_service.PROSPECTS[self.prospect_id]["tech_stack"] = self.original_stack.copy()
        data_service._PROFILES.clear()

    def tearDown(self):
        data_service.PROSPECTS[self.prospect_id]["tech_stack"] = self.original_stack
        data_service._PROFILES.clear()

    def test_update_persists_technology(self):
        data_service.update_prospect_info(self.prospect_id, "Terraform")

        self.assertIn("Terraform", data_service.fetch_tech_stack(self.prospect_id))

    def test_scoring_uses_updated_technology(self):
        profile = gtm_agent.build_prospect_profile.invoke({"prospect_id": self.prospect_id})
        offering = data_service.get_offering(self.offering_id)
        with patch.object(gtm_agent, "_scoring_llm", FakeScoringModel()):
            before = gtm_agent.score_prospect.invoke({
                "prospect_profile": profile["prospect_profile"],
                "offering": offering,
            })
            data_service.update_prospect_info(self.prospect_id, "Terraform")
            after = gtm_agent.score_prospect.invoke({
                "prospect_profile": profile["prospect_profile"],
                "offering": offering,
            })

        self.assertGreater(
            after["rubric_breakdown"]["tech_stack_match"],
            before["rubric_breakdown"]["tech_stack_match"],
        )


if __name__ == "__main__":
    unittest.main()
