import os
import pytest
from app.services.report_service import ReportService


class TestReportService:

    def setup_method(self):
        self.service = ReportService()
        os.makedirs("./test_uploads/reports", exist_ok=True)
        os.environ["UPLOAD_DIR"] = "./test_uploads"

    def test_generate_report_basic(self):
        analysis_result = {
            "contract_id": 1,
            "status": "analyzed",
            "overall_risk_score": 5.5,
            "risk_level": "medium",
            "summary": "This is a test contract summary for the report.",
            "clauses": [
                {
                    "clause_type": "termination",
                    "title": "Termination",
                    "text": "Either party may terminate upon 30 days notice.",
                    "section_number": "1",
                    "risk_score": 3.0,
                    "risk_level": "medium",
                    "risk_factors": [{"name": "Short notice", "severity": "medium"}],
                    "entities": [],
                },
                {
                    "clause_type": "liability",
                    "title": "Limitation of Liability",
                    "text": "Total liability shall not exceed fees paid in prior 12 months.",
                    "section_number": "2",
                    "risk_score": 5.0,
                    "risk_level": "medium",
                    "risk_factors": [{"name": "Liability cap", "severity": "medium"}],
                    "entities": [],
                },
            ],
            "entities": [
                {"entity_type": "ORGANIZATION", "text": "Acme Corp"},
                {"entity_type": "MONETARY_AMOUNT", "text": "$10,000"},
                {"entity_type": "DATE", "text": "January 1, 2026"},
            ],
            "risk_details": {
                "overall_score": 5.5,
                "risk_level": "medium",
                "clause_scores": [
                    {
                        "clause_type": "termination",
                        "risk_score": 3.0,
                        "risk_level": "medium",
                        "factors": [{"name": "Short notice", "severity": "medium", "explanation": "30 day notice"}],
                    },
                    {
                        "clause_type": "liability",
                        "risk_score": 5.0,
                        "risk_level": "medium",
                        "factors": [{"name": "Liability cap", "severity": "medium", "explanation": "Cap exists"}],
                    },
                ],
                "summary": {"critical": 0, "high": 0, "medium": 2, "low": 0},
            },
            "recommendations": [
                {
                    "clause_type": "liability",
                    "priority": "medium",
                    "issue": "Review liability cap",
                    "explanation": "Ensure cap is adequate",
                    "suggestion": "Negotiate higher cap",
                },
            ],
        }

        file_path = self.service.generate_analysis_report(
            contract_title="Test Service Agreement",
            contract_id=1,
            analysis_result=analysis_result,
        )

        assert os.path.exists(file_path)
        assert file_path.endswith(".pdf")
        assert os.path.getsize(file_path) > 1000

    def test_generate_report_minimal(self):
        analysis_result = {
            "contract_id": 2,
            "status": "analyzed",
            "overall_risk_score": 2.0,
            "risk_level": "low",
            "summary": "Low risk contract.",
            "clauses": [],
            "entities": [],
            "risk_details": {"clause_scores": [], "summary": {"critical": 0, "high": 0, "medium": 0, "low": 0}},
            "recommendations": [],
        }

        file_path = self.service.generate_analysis_report(
            contract_title="Minimal Contract",
            contract_id=2,
            analysis_result=analysis_result,
            include_clauses=False,
            include_entities=False,
        )
        assert os.path.exists(file_path)
        assert file_path.endswith(".pdf")

    def test_generate_report_high_risk(self):
        analysis_result = {
            "contract_id": 3,
            "status": "analyzed",
            "overall_risk_score": 8.5,
            "risk_level": "critical",
            "summary": "Critical risk contract requiring immediate review.",
            "clauses": [
                {
                    "clause_type": "liability",
                    "title": "Unlimited Liability",
                    "text": "Unlimited liability for all damages including consequential.",
                    "section_number": "1",
                    "risk_score": 9.0,
                    "risk_level": "critical",
                    "risk_factors": [{"name": "Unlimited liability", "severity": "critical"}],
                    "entities": [],
                }
            ],
            "entities": [],
            "risk_details": {
                "overall_score": 8.5,
                "risk_level": "critical",
                "clause_scores": [
                    {
                        "clause_type": "liability",
                        "risk_score": 9.0,
                        "risk_level": "critical",
                        "factors": [{"name": "Unlimited liability", "severity": "critical", "explanation": "No cap"}],
                    }
                ],
                "summary": {"critical": 1, "high": 0, "medium": 0, "low": 0},
            },
            "recommendations": [
                {
                    "clause_type": "liability",
                    "priority": "high",
                    "issue": "Unlimited liability",
                    "explanation": "No liability cap found",
                    "suggestion": "Add a liability cap of 1-2x contract value",
                }
            ],
        }

        file_path = self.service.generate_analysis_report(
            contract_title="High Risk Agreement",
            contract_id=3,
            analysis_result=analysis_result,
        )
        assert os.path.exists(file_path)
        assert os.path.getsize(file_path) > 1000

    def test_report_with_special_characters(self):
        analysis_result = {
            "contract_id": 4,
            "status": "analyzed",
            "overall_risk_score": 3.0,
            "risk_level": "medium",
            "summary": "Contract with special chars: <angle> & ampersand 'quotes'",
            "clauses": [
                {
                    "clause_type": "payment",
                    "title": "Payment & Fees",
                    "text": "Payment of $10,000 <net 30> & applicable taxes.",
                    "section_number": "1",
                    "risk_score": 2.0,
                    "risk_level": "low",
                    "risk_factors": [],
                    "entities": [],
                }
            ],
            "entities": [
                {"entity_type": "ORGANIZATION", "text": "Smith & Jones LLP"},
            ],
            "risk_details": {"clause_scores": [], "summary": {"critical": 0, "high": 0, "medium": 0, "low": 1}},
            "recommendations": [],
        }

        file_path = self.service.generate_analysis_report(
            contract_title="Contract with <Special> & Characters",
            contract_id=4,
            analysis_result=analysis_result,
        )
        assert os.path.exists(file_path)

    def teardown_method(self):
        import shutil
        if os.path.exists("./test_uploads/reports"):
            shutil.rmtree("./test_uploads/reports", ignore_errors=True)
