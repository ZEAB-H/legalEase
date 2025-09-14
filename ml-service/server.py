from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from transformers import pipeline
import torch

app = FastAPI(title="LegalEase ML Service", version="1.0.0")

# Initialize models
# In a real application, you would load fine-tuned models for legal clause classification
clause_classifier = pipeline("text-classification", model="bert-base-uncased")
# For remediation suggestions, you might use a model like T5 or BART
remediation_generator = pipeline("text2text-generation", model="t5-base")

class ClauseRequest(BaseModel):
    text: str

class ClauseResponse(BaseModel):
    clause_type: str
    confidence: float

class RemediationRequest(BaseModel):
    clause_text: str
    issue: str

class RemediationResponse(BaseModel):
    suggestion: str

@app.get("/")
async def root():
    return {"message": "LegalEase ML Service is running"}

@app.post("/classify", response_model=ClauseResponse)
async def classify_clause(request: ClauseRequest):
    """Classify a clause type."""
    result = clause_classifier(request.text)
    return ClauseResponse(
        clause_type=result[0]["label"],
        confidence=result[0]["score"]
    )

@app.post("/remediate", response_model=RemediationResponse)
async def suggest_remediation(request: RemediationRequest):
    """Suggest remediation for a problematic clause."""
    # In a real application, you would use a more sophisticated prompt
    prompt = f"Improve this legal clause: {request.clause_text}"
    result = remediation_generator(prompt, max_length=100, num_return_sequences=1)
    return RemediationResponse(suggestion=result[0]["generated_text"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
