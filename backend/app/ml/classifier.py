from transformers import pipeline
from typing import List, Dict

class ClauseClassifier:
    """Wrapper for clause classification model."""

    def __init__(self, model_name: str = "bert-base-uncased"):
        """Initialize the classifier with a pre-trained model."""
        # In a real application, you would load a fine-tuned model for clause classification
        self.classifier = pipeline("text-classification", model=model_name)

    def classify_clause(self, text: str) -> Dict:
        """Classify a single clause."""
        # In a real application, you would use a specialized model for legal clause classification
        result = self.classifier(text)
        return {
            "clause_type": result[0]["label"],
            "confidence": result[0]["score"]
        }

    def classify_clauses(self, texts: List[str]) -> List[Dict]:
        """Classify multiple clauses."""
        results = []
        for text in texts:
            results.append(self.classify_clause(text))
        return results

class RiskScorer:
    """Simple risk scoring based on clause classification."""

    def __init__(self):
        """Initialize the risk scorer."""
        # In a real application, you would have more sophisticated risk scoring logic
        self.risk_weights = {
            "indemnity": 0.9,
            "liability": 0.8,
            "confidentiality": 0.6,
            "termination": 0.7,
            "default": 0.5
        }

    def score_risk(self, clause_type: str, confidence: float) -> float:
        """Score the risk of a clause."""
        weight = self.risk_weights.get(clause_type.lower(), self.risk_weights["default"])
        return weight * confidence
